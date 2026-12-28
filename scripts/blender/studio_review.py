"""Phase 1C reimport, measurements and isolated inspection renders."""
import bpy as b, json, hashlib, struct, math, sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
root=Path.cwd()
out=root/'review/1C'
out.mkdir(exist_ok=True)
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
history=json.loads((root/'review/1B/validation.json').read_text())
hashes={**history['approved_entrance_hashes'],'ROOM-01':history['sha256']}
stats={}
for name in [*hashes,'ROOM-02','ROOM-03','ROOM-04','ROOM-05']:
    path=root/f'public/models/{name}.glb'
    raw=path.read_bytes()
    digest=hashlib.sha256(raw).hexdigest()
    if name in hashes:
        assert digest==hashes[name].lower()
    else:
        magic,version,size,n=struct.unpack_from('<4sIII',raw)
        assert (magic,version,size)==(b'glTF',2,len(raw))
        doc=json.loads(raw[20:20+n])
        assert not any(doc.get(k) for k in ('images','animations','cameras'))
        parts=[p for m in doc['meshes'] for p in m['primitives']]
        assert all({'POSITION','NORMAL','TEXCOORD_0'}<=p['attributes'].keys() for p in parts)
        stats[name]=dict(bytes=size,meshes=len(doc['meshes']),primitives=len(parts),materials=len(doc['materials']),
            triangles=sum(doc['accessors'][p['indices']]['count']//3 for p in parts),sha256=digest)
    assert 'FINISHED' in b.ops.import_scene.gltf(filepath=str(path))
objects=b.data.objects
def parts(prefix):
    return [o for o in s.objects if o.type=='MESH' and o.name.startswith(prefix)]
def tree(obs):
    v=[];f=[]
    for o in obs:
        k=len(v)
        v.extend(o.matrix_world@p.co for p in o.data.vertices)
        f.extend(tuple(k+i for i in p.vertices) for p in o.data.polygons)
    return BVHTree.FromPolygons(v,f,all_triangles=True)
def bounds(obs):
    vs=[o.matrix_world@v.co for o in obs for v in o.data.vertices]
    return [[round(fn(p[i] for p in vs),6) for i in range(3)] for fn in (min,max)]
for name,rec in stats.items():
    obs=parts(name)
    rec['bounds_m']=bounds(obs)
    assert len(obs)==rec['meshes']
    for o in obs:
        assert all(math.isfinite(c) for row in o.matrix_world for c in row)
        m=o.data
        assert all(math.isfinite(c) for v in m.vertices for c in v.co)
        assert all(math.isfinite(c) for uv in m.uv_layers.active.data for c in uv.uv)
        for p in m.polygons:
            assert p.area>1e-12 and sum(m.corner_normals[i].vector.dot(p.normal) for i in p.loop_indices)>0,(o.name,p.index,p.area)
print(stats,flush=True)
hinge=objects['ROOM-04_Hinge']
panel=objects['ROOM-04_Panel_Glass']
assert panel.parent.parent==hinge
uv=panel.data.uv_layers.active
assert len(panel.data.vertices)==4
for i,loop in enumerate(panel.data.loops):
    p=panel.data.vertices[loop.vertex_index].co
    assert (uv.data[i].uv-Vector((int(p.x>0),int(p.z>.114)))).length<1e-6
    assert abs(abs(p.x)-.172)<1e-6 and abs(abs(p.z-.114)-.101)<1e-6
hinge.rotation_mode='XYZ'
stationary=tree([o for o in parts('ROOM-04_Laptop') if not o.name.endswith('Steel')]+parts('ROOM-05'))
def open_lid(deg):
    hinge.rotation_euler.x=math.radians(90-deg)
    b.context.view_layer.update()
    assert abs(hinge.matrix_world[2][2]-math.sin(math.radians(deg)))<.00001
for degree in range(116):
    open_lid(degree)
    assert not tree(parts('ROOM-04_Hinge')+parts('ROOM-04_Panel')).overlap(stationary),degree
open_lid(104)
chair=objects['ROOM-03_Chair']
desk=tree(parts('ROOM-02'))
seat=tree(parts('ROOM-03'))
assert not seat.overlap(desk)
assert not seat.overlap(tree(parts('ROOM-01_Cement')+parts('ROOM-01_Graphite')))
assert not desk.overlap(tree(parts('ROOM-01_Cement')+parts('ROOM-01_Graphite')))
def height(geo,pos,zsign):
    return geo.ray_cast(pos,(0,0,zsign))[0].z
seat_z=height(seat,(2.08,3.50,.92),-1)
underside=height(desk,(2.08,3.97,.58),1)
surface=height(desk,(2.08,3.97,1),-1)
assert .48<seat_z<.49 and underside-seat_z>.21 and abs(surface-.74)<1e-5
for i in range(11):
    for j in range(10):
        assert height(desk,(1.85+i*.046,3.84+j*.046,.6),1)>.70
keyboard=tree(parts('ROOM-04_Laptop_Key'))
target=Vector((2.08,4.06,height(keyboard,(2.08,4.06,.9),-1)))
# Numerical reach estimate only. Recheck hand placement with the approved rig in 1E.
reach=[]
for side in (-1,1):
    shoulder=Vector((2.08+side*.185,3.55,1.015))
    elbow=Vector((2.08+side*.19,3.724,.797))
    wrist=Vector((2.08+side*.092,3.95,.788))
    fingertip=target+Vector((side*.059,0,0))
    lengths=[(a-c).length for a,c in zip([shoulder,elbow,wrist],[elbow,wrist,fingertip])]
    assert all(d<limit for d,limit in zip(lengths,[.32,.28,.16]))
    for a,c in [(shoulder,elbow),(elbow,wrist),(wrist,fingertip)]:
        for geo in [desk,seat]:
            assert geo.ray_cast(a,(c-a).normalized(),(c-a).length)[0] is None
    reach.append(lengths)
obstacles=tree(parts('ROOM-02')+parts('ROOM-03')+parts('ROOM-05')+
    [o for o in parts('ROOM-04') if o!=panel])
eye=Vector((2.08,3.535,1.20))
end=Vector((2.08,3.917,.977))
points=[panel.matrix_world@v.co for v in panel.data.vertices]
for i in range(51):
    pos=eye.lerp(end,i/50)
    for p in points:
        assert obstacles.ray_cast(pos,(p-pos).normalized(),(p-pos).length-.00001)[0] is None,(i,p)
path=[Vector(p) for p in history['waypoints_m']]
clearance=10
for start,finish in zip(path,path[1:]):
    steps=math.ceil((finish-start).length/.01)
    for i in range(steps+1):
        pos=start.lerp(finish,i/steps)
        clearance=min(clearance,obstacles.find_nearest(pos)[3])
assert clearance>.2
stats['checks']=dict(estimated_arm_segments_m=reach,lid_degrees=[0,115,1],screen_mm=[344,202],seat_m=seat_z,
    surface_m=surface,seat_to_underside_m=underside-seat_z,reach_from_seat_center_y_m=target.y-3.50,
    key_height_m=target.z,approach_clearance_to_furniture_m=clearance,eye_m=list(eye),end_m=list(end))
print(stats['checks'],flush=True)
(out/'validation.json').write_text(json.dumps(stats,indent=2))
def aim(o,p,t):
    o.location=p
    o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
def light(p,t,power,w,h,c):
    b.ops.object.light_add(type='AREA')
    o=b.context.object
    aim(o,p,t)
    o.data.energy=power
    o.data.shape='RECTANGLE'
    o.data.size=w
    o.data.size_y=h
    o.data.color=c
light((.25,2.45,2.33),(2.05,4,.6),130,1.8,1.5,(1,.88,.78))
light((2.35,4.45,2.13),(2,3.2,.6),53,1.28,.45,(.8,.88,1))
light((3.02,2.16,1.55),(1.85,3.85,.85),46,1.1,.8,(1,.75,.57))
light((1.51,3.44,2.61),(2.1,4,.1),51,1.5,.95,(1,.98,.95))
b.ops.object.camera_add()
cam=s.camera=b.context.object
cam.data.clip_start=.01
s.world=b.data.worlds.new('Review')
s.world.color=(.055,.05,.05)
s.render.engine='CYCLES'
s.cycles.samples=9
s.cycles.max_bounces=4
s.cycles.use_denoising=True
s.render.resolution_percentage=100
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
s.view_settings.exposure=-.55
views={
 'studio':((.17,1.7,1.29),(2.156,3.95,.69),33,1400,940),
 'chair':((.91,2.0,1.07),(1.96,3.21,.607),37,960,1050),
 'laptop':((1.85,3.52,1.093),(2.08,4.04,.831),38,1320,900),
 'headphones':((2.27,3.06,1.094),(2.855,3.47,.884),61,920,820),
 'screen':((2.08,3.60,1.072),(2.08,4.15,.862),47,1100,750)}
args=sys.argv[sys.argv.index('--')+1:]
for name in args:
    if name not in views:continue
    chair.rotation_mode='XYZ'
    chair.rotation_euler.z=2.93 if name=='chair' else 0
    chair.location=(1.965,3.22,0) if name=='chair' else (2.08,3.5,0)
    if name=='screen':
        # UV inspection only, deliberately excluded from the exported material.
        import numpy as np
        a=np.ones((404,688,4),np.float32)
        a[:,:,:3]=.16
        a[::40,:,:3]=.78
        a[:,::40,:3]=.78
        a[-48:,:48,:3]=[.95,.28,.12]
        a[:48,-48:,:3]=.9
        im=b.data.images.new('UV check',width=688,height=404)
        im.pixels.foreach_set(a.ravel())
        mat=panel.data.materials[0].copy()
        panel.data.materials[0]=mat
        nt=mat.node_tree
        texture=nt.nodes.new('ShaderNodeTexImage')
        texture.image=im
        em=nt.nodes.new('ShaderNodeEmission')
        nt.links.new(texture.outputs[0],em.inputs[0])
        nt.links.new(em.outputs[0],nt.nodes['Material Output'].inputs['Surface'])
    p,t,lens,w,h=views[name]
    cam.data.lens=lens
    aim(cam,p,t)
    if 'draft' in args:w//=2;h//=2;s.cycles.samples=3
    s.render.resolution_x=w
    s.render.resolution_y=h
    s.render.filepath=str(out/(name+('_draft' if 'draft' in args else '')+'.png'))
    b.ops.render.render(write_still=True)
