"""Inspect exported shell and unmodified approved entrance together, in isolation."""
import bpy as b, json, sys, struct, hashlib, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
root=Path.cwd()
out=root/'review/1B'
out.mkdir(exist_ok=True)
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
hashes={'ENT-01':'C850BCFA92B97989D7A01B6EC2D137F92B5553814D2B01A9755983D8F33192E2',
        'ENT-02':'6C64F4151B85A095F7A3B15014551F5DD4160109AEA44D2AF6F4A060CD5BB1E0'}
for name in ['ENT-01','ENT-02','ROOM-01']:
    path=root/f'public/models/{name}.glb'
    raw=path.read_bytes()
    if name in hashes: assert hashlib.sha256(raw).hexdigest().upper()==hashes[name]
    assert 'FINISHED' in b.ops.import_scene.gltf(filepath=str(path))
magic,version,size,n=struct.unpack_from('<4sIII',raw)
assert (magic,version,size)==(b'glTF',2,len(raw))
doc=json.loads(raw[20:20+n])
assert not doc.get('animations') and not doc.get('cameras')
assert len(doc['images'])==2 and all('bufferView' in im for im in doc['images'])
assert all(tuple(im.size)==(512,512) for im in b.data.images if im.name.startswith(('Basalt','Cement')))
room=[o for o in s.objects if o.name.startswith('ROOM-01')]
assert len(room)==7
triangles=0
for o in room:
    assert all(math.isfinite(c) for row in o.matrix_world for c in row)
    mesh=o.data
    assert all(math.isfinite(c) for v in mesh.vertices for c in v.co)
    assert all(math.isfinite(c) for uv in mesh.uv_layers.active.data for c in uv.uv)
    for p in mesh.polygons:
        assert len(p.vertices)==3 and p.area>1e-12,(o.name,p.area)
        assert sum(mesh.corner_normals[i].vector.dot(p.normal) for i in p.loop_indices)>0,o.name
        triangles+=1
stats=dict(bytes=size,triangles=triangles,meshes=len(doc['meshes']),materials=len(doc['materials']),
    primitives=sum(len(m['primitives']) for m in doc['meshes']),maps=[im['name'] for im in doc['images']],
    sha256=hashlib.sha256(raw).hexdigest(),approved_entrance_hashes=hashes)
def tree(objects):
    v=[];f=[]
    for o in objects:
        k=len(v)
        v.extend(o.matrix_world@p.co for p in o.data.vertices)
        f.extend(tuple(k+i for i in p.vertices) for p in o.data.polygons)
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
for axis,expected in enumerate([(-1.6,3.2),(.15,4.65),(0,2.784)]):
    for sign,value in zip([-1,1],expected):
        pt=hit((1.2,2.1,1.38),Vector(tuple(sign if j==axis else 0 for j in range(3))))
        assert abs(pt[axis]-value)<.004,(axis,pt,value)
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
            for geo in (static,moving):
                clearance=min(clearance,geo.find_nearest(pos)[3])
                if pos.y>=.44:
                    assert geo.ray_cast(pos,(desk-pos).normalized(),(desk-pos).length)[0] is None
assert clearance>.20
stats['min_path_clearance_m']=clearance
print(stats,flush=True)
(out/'validation.json').write_text(json.dumps(stats,indent=2))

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
softbox((-1.31,2.6,2.13),(2.8,3.8,.3),120,1.9,1.08,(1,.93,.89))
softbox((1.64,3.3,2.65),(1.84,3.95,0),67,1.65,.66,(.85,.91,1))
softbox((2.66,1.6,2.29),(1,1.05,.1),50,1.2,.65,(1,.78,.65))
softbox((.05,-1.7,2.25),(0,1.2,.1),150,1.2,1.5,(1,.77,.57))
b.ops.object.camera_add()
cam=s.camera=b.context.object
s.world=b.data.worlds.new('Neutral')
s.world.color=(.035,.031,.03)
s.render.engine='CYCLES'
s.cycles.samples=8
s.cycles.max_bounces=4
s.cycles.use_denoising=True
s.render.resolution_percentage=100
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
s.view_settings.exposure=-.55
views={
 'corner':((-.98,.55,1.32),(3.10,4.24,1.22),21,1320,940,90),
 'entry':((0,.32,1.27),(.94,4.5,1.26),19,1440,900,90),
 'return':((2.73,4.17,1.45),(.28,.16,1.22),22,1280,860,20),
 'threshold':((-.11,-1.27,1.13),(.26,3.3,1.21),26,960,1024,88)}
args=sys.argv[sys.argv.index('--')+1:]
for name in args:
    if name not in views:continue
    pos,target,lens,w,h,a=views[name]
    angle(a)
    aim(cam,pos,target)
    cam.data.lens=lens
    if 'draft' in args:
        w//=2;h//=2;s.cycles.samples=3
    s.render.resolution_x=w
    s.render.resolution_y=h
    s.render.filepath=str(out/(name+('_draft' if 'draft' in args else '')+'.png'))
    b.ops.render.render(write_still=True)
