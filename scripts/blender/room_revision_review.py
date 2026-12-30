"""Inspect exported shell and unmodified approved entrance together, in isolation."""
import bpy as b, json, sys, struct, hashlib, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
root=Path.cwd()
out=root/'review/1B/revision'
out.mkdir(exist_ok=True)
# Reopen the editable candidate independently. It must contain only architecture.
source=root/'assets-source/blender/ROOM-01R.blend'
b.ops.wm.open_mainfile(filepath=str(source))
assert all(o.type=='MESH' and o.name.startswith('ROOM-01') for o in b.context.scene.objects)
packed=[im for im in b.data.images if im.packed_file]
assert sorted(tuple(im.size) for im in packed)==[(512,512),(512,512),(768,1536)]
source_info=dict(bytes=source.stat().st_size,sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
    objects=len(b.context.scene.objects),packed_images={im.name:list(im.size) for im in packed})
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
hashes={'ENT-01':'C850BCFA92B97989D7A01B6EC2D137F92B5553814D2B01A9755983D8F33192E2',
        'ENT-02':'6C64F4151B85A095F7A3B15014551F5DD4160109AEA44D2AF6F4A060CD5BB1E0'}
for name in ['ENT-01','ENT-02','ROOM-01']:
    path=root/f'public/models/{name}.glb'
    if name=='ROOM-01':
        assert hashlib.sha256(path.read_bytes()).hexdigest()==json.loads((out.parent/'validation.json').read_text())['sha256']
        path=out/'ROOM-01R.glb'
    raw=path.read_bytes()
    if name in hashes: assert hashlib.sha256(raw).hexdigest().upper()==hashes[name]
    assert 'FINISHED' in b.ops.import_scene.gltf(filepath=str(path))
magic,version,size,n=struct.unpack_from('<4sIII',raw)
assert (magic,version,size)==(b'glTF',2,len(raw))
doc=json.loads(raw[20:20+n])
assert not any(doc.get(key) for key in ('animations','cameras','skins'))
assert not any('uri' in item for item in doc['buffers']+doc['images'])
assert not any(m.get('emissiveFactor',[0,0,0])!=[0,0,0] for m in doc['materials'])
assert len(doc['images'])==3 and all('bufferView' in im for im in doc['images'])
assert all(tuple(im.size)==(512,512) for im in b.data.images if im.name.startswith(('Basalt','Cement')))
room=[o for o in s.objects if o.name.startswith('ROOM-01')]
assert len(room)==12
triangles=0
for o in room:
    assert all(math.isfinite(c) for row in o.matrix_world for c in row)
    mesh=o.data
    assert all(math.isfinite(c) for v in mesh.vertices for c in v.co)
    assert all(math.isfinite(c) for uv in mesh.uv_layers.active.data for c in uv.uv)
    for p in mesh.polygons:
        assert len(p.vertices)==3 and p.area>1e-12,(o.name,p.area)
        assert sum(mesh.corner_normals[i].vector.dot(p.normal) for i in p.loop_indices)>0,o.name
        uv=mesh.uv_layers.active.data
        a,j,k=[uv[idx].uv.copy() for idx in p.loop_indices]
        assert abs((j-a).cross(k-a))>1e-13,(o.name,p.index)
        triangles+=1
stats=dict(source=source_info,collapsed_uv_triangles=0,bytes=size,triangles=triangles,meshes=len(doc['meshes']),materials=len(doc['materials']),
    primitives=sum(len(m['primitives']) for m in doc['meshes']),maps=[im['name'] for im in doc['images']],
    sha256=hashlib.sha256(raw).hexdigest(),approved_entrance_hashes=hashes)
def tree(objects,above_floor=False):
    v=[];f=[]
    for o in objects:
        k=len(v)
        v.extend(o.matrix_world@p.co for p in o.data.vertices)
        f.extend(tuple(k+i for i in p.vertices) for p in o.data.polygons if not above_floor or max(v[k+i].z for i in p.vertices)>.002)
    return BVHTree.FromPolygons(v,f,all_triangles=True)
leaf=b.data.objects['ENT-01_Hinge']
leaf.rotation_mode='XYZ'
def angle(a):
    leaf.rotation_euler.z=math.radians(a)
    b.context.view_layer.update()
    assert abs(leaf.matrix_world[1][0]-math.sin(math.radians(a)))<1e-5
shell=tree(room)
static=tree([o for o in s.objects if o.type=='MESH' and o.parent!=leaf])
def hit(pt,dir):
    return static.ray_cast(pt,dir)[0]
for a in range(91):
    angle(a)
    assert not tree(leaf.children).overlap(shell),a
stats['door_shell_sweep_degrees']=[0,90,1]
baseline=json.loads((root/'review/1C/validation.json').read_text())
stats['workstation_hashes']={}
for i in range(2,6):
    name=f'ROOM-0{i}'
    path=root/f'public/models/{name}.glb'
    h=hashlib.sha256(path.read_bytes()).hexdigest()
    assert h==baseline[name]['sha256']
    stats['workstation_hashes'][name]=h
    b.ops.import_scene.gltf(filepath=str(path))
furniture=[o for o in s.objects if o.type=='MESH' and o.name.startswith(('ROOM-02','ROOM-03','ROOM-04','ROOM-05'))]
assert len(furniture)>10
fit=tree(furniture)
# Contact with the floor is intentional. Check every wall and overhead surface.
above=tree(room,above_floor=True)
stats['new_surfaces_furniture_intersections']=len(above.overlap(fit))
assert stats['new_surfaces_furniture_intersections']==0
for axis,expected in enumerate([(-1.6,3.2),(.15,4.65),(0,2.784)]):
    for sign,value in zip([-1,1],expected):
        pt=hit((1.2,2.1,1.38),Vector(tuple(sign if j==axis else 0 for j in range(3))))
        assert abs(pt[axis]-value)<.17,(axis,pt,value)
        stats.setdefault('interior_cross_section_m',[]).append(pt[axis])
assert all(abs(a-b)<.001 for a,b in zip(stats['interior_cross_section_m'],[-1.496,3.165,.15,4.65,0,2.617]))
seam=[]
for x in (-.32,-.02,.02,.32):
    for y in (.447,.4485,.46,.469,.475):
        seam.append(hit((x,y,.35),(0,0,-1)).z)
assert max(map(abs,seam))<.001,seam
stats['central_grout_depth_m']=-hit((0,.475,.35),(0,0,-1)).z
assert abs(stats['central_grout_depth_m']-.002)<.0001
stats['max_landing_step_m']=max(map(abs,seam))
stats['waypoints_m']=[[0,-1.2,1.1],[0,.44,1.1],[.24,1.25,1.32],[.87,2.24,1.45],[1.28,3.05,1.35]]
desk=Vector((2.41,4.14,1.08))
stats['sightline_target_m']=list(desk)
clearance=10
for a in (85,90):
    angle(a)
    moving=tree(leaf.children)
    pts=list(map(Vector,stats['waypoints_m']))
    for start,end in zip(pts,pts[1:]):
        steps=math.ceil((end-start).length/.01)
        for i in range(steps+1):
            pos=start.lerp(end,i/steps)
            for geo in (static,moving,fit):
                clearance=min(clearance,geo.find_nearest(pos)[3])
                if pos.y>=.44 and geo!=fit:
                    assert geo.ray_cast(pos,(desk-pos).normalized(),(desk-pos).length)[0] is None
assert clearance>.20
stats['min_path_clearance_m']=clearance
# Three visitor positions, including lateral sightlines to all bays and the pinboard.
for cam,targets in [((.24,1.25,1.32),[(-1.47,y,1.55) for y in (1.02,2.4,3.78)]),((.87,2.24,1.45),[(3.05,3.16,1.67),(.115,4.56,1.84)]),((1.28,3.05,1.35),[(2.08,4.0,1.10)])]:
    for target in targets:
        v=Vector(target)-Vector(cam)
        for geo in [static,fit,moving]:
            assert geo.ray_cast(cam,v.normalized(),v.length)[0] is None,(cam,target)
        stats.setdefault('clear_sightlines',[]).append([cam,target])
print('Validated',triangles,'triangles. Minimum sampled clearance',clearance,flush=True)
# Verify the static inspection cameras separately from the proposed walkthrough.

def aim(ob,pos,target):
    ob.location=pos
    ob.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
def softbox(pos,target,power,width,height,color):
    b.ops.object.light_add(type='AREA')
    o=b.context.object
    aim(o,pos,target)
    o.data.shape='RECTANGLE'
    o.data.size=width
    o.data.size_y=height
    o.data.energy=power
    o.data.color=color
def spot(pos,target,energy,spread,tint):
    b.ops.object.light_add(type='SPOT')
    o=b.context.object
    aim(o,pos,target)
    o.data.energy=energy
    o.data.color=tint
    o.data.spot_size=math.radians(spread)
    o.data.spot_blend=.79
    o.data.shadow_soft_size=.055
warm=(1,.68,.43)
cool=(.55,.73,1)
softbox((.17,1.48,2.38),(.5,3.55,.65),48,2.05,1.1,cool)
softbox((.11,3.86,2.52),(.11,4.62,1.45),16,1.45,.24,cool)
softbox((2.25,4.18,2.53),(2.15,4.61,1.00),13,1.38,.2,warm)
softbox((1.52,3.27,2.34),(2.12,4.11,.58),60,1.10,.52,cool)
for y in (1.02,2.4,3.78):
    softbox((-.95,y,2.54),(-1.55,y,1.30),7,.22,.71,warm)
softbox((2.54,3.17,2.48),(3.18,3.2,1.5),16,.42,1.42,cool)
softbox((2.93,1.16,2.26),(3.47,1.14,.99),12,.34,.48,warm)
softbox((.05,-1.7,2.25),(0,1.2,.1),150,1.2,1.5,(1,.77,.57))
for y in (1.02,2.4,3.78):
    spot((-.72,y,2.52),(-1.51,y,1.52),55,55,warm)
spot((.04,3.54,2.59),(.13,4.62,1.64),76,80,warm)
spot((2.13,4.1,2.53),(2.2,4.6,.99),28,62,warm)
for y in (2.48,3.84):
    spot((2.25,y,2.56),(3.14,y,1.60),46,66,warm)
b.ops.object.camera_add()
cam=s.camera=b.context.object
s.world=b.data.worlds.new('Neutral')
s.world.color=(.035,.031,.03)
s.render.engine='CYCLES'
s.cycles.samples=7
s.cycles.max_bounces=4
s.cycles.use_denoising=True
s.render.resolution_percentage=100
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
s.view_settings.exposure=-.65
views={
 'arrival':((-.11,.46,1.39),(.65,4.4,1.36),17,1280,800,90),
 'gallery':((1.53,1.62,1.46),(-1.51,2.30,1.43),20,1280,800,90),
 'process':((.20,1.44,1.52),(3.15,2.95,1.38),21,1280,800,90),
 'fit':((-.36,1.61,1.42),(1.33,4.43,1.36),20,1280,800,90),
 'threshold':((-.11,-1.19,1.22),(.16,4.2,1.31),27,1024,1024,87)}
for key,(pos,target,lens,w,h,a) in views.items():
    angle(a)
    near=min(geo.find_nearest(Vector(pos))[3] for geo in (static,tree(leaf.children),fit))
    assert near>.10,(key,near)
    stats.setdefault('review_camera_clearance_m',{})[key]=near
(out/'validation.json').write_text(json.dumps(stats,indent=2))
args=sys.argv[sys.argv.index('--')+1:]
for name in args:
    if name not in views:continue
    pos,target,lens,w,h,a=views[name]
    angle(a)
    for o in furniture:o.hide_render=name!="fit"
    aim(cam,pos,target)
    cam.data.lens=lens
    if 'draft' in args:
        w//=2;h//=2;s.cycles.samples=3
    s.render.resolution_x=w
    s.render.resolution_y=h
    s.render.filepath=str(out/(name+('_draft' if 'draft' in args else '')+'.png'))
    b.ops.render.render(write_still=True)
