"""Phase 1C reimport, measurements and isolated inspection renders."""
import bpy as b, json, hashlib, struct, math, sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
root=Path.cwd()
out=root/'review/1C/revision'
out.mkdir(exist_ok=True)
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
history=json.loads((root/'review/1B/revision/validation.json').read_text())
hashes={**history['approved_entrance_hashes'],'ROOM-01R':history['sha256']}
stats={}
for name in [*hashes,'ROOM-02','ROOM-03','ROOM-04','ROOM-05','ROOM-06']:
    path=root/f'public/models/{name}.glb'
    if name=='ROOM-01R':path=root/'review/1B/revision/ROOM-01R.glb'
    if name=='ROOM-06':path=out/'ROOM-06.glb'
    raw=path.read_bytes()
    if name in history['workstation_hashes']:assert hashlib.sha256(raw).hexdigest()==history['workstation_hashes'][name]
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
extras=parts('ROOM-06')
assert len(extras)==13
fixed=tree(parts('ROOM-01R'))
kit=tree(parts('ROOM-05')+parts('ROOM-03')+parts('ROOM-04'))
for o in extras:
    geom=tree([o])
    assert not geom.overlap(fixed),('shell',o.name)
    assert not geom.overlap(kit),('equipment',o.name)
    for v in o.data.vertices:
        pt=o.matrix_world@v.co
        assert pt.z>=.73999 or pt.x>3.15,(o.name,pt)
for prefix in ('Controller','TaskLight','Cup','Notes'):
    ob=parts('ROOM-06_'+prefix)
    assert abs(bounds(ob)[0][2]-.74)<.00001
for ob in extras:
    for poly in ob.data.polygons:
        u,v,w=[ob.data.uv_layers.active.data[j].uv.copy() for j in poly.loop_indices]
        assert abs((v-u).cross(w-u))>1e-14,(ob.name,poly.index)
for a,c in history['clear_sightlines']:
    v=Vector(c)-Vector(a)
    assert tree(extras).ray_cast(a,v.normalized(),v.length)[0] is None,(a,c)
stats['ROOM-06']['anchors']={o.name:list(o.matrix_world.translation) for o in s.objects if o.type=='EMPTY' and o.name.startswith('ROOM-06_')}
stats['ROOM-06']['clear_sightlines']=len(history['clear_sightlines'])
stats['ROOM-06']['shell_and_existing_kit_intersections']=0
stats['ROOM-06']['collapsed_uv_triangles']=0
stats['ROOM-06']['source_bytes']=(root/'assets-source/blender/Studio-1C-R.blend').stat().st_size
stats['ROOM-06']['approved_room_hash']=history['sha256']
print('Accessory fit validated',flush=True)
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
stationary=tree([o for o in parts('ROOM-04_Laptop') if not o.name.endswith('Steel')]+parts('ROOM-05')+parts('ROOM-06'))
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
assert not seat.overlap(tree(parts('ROOM-01R_Cement')+parts('ROOM-01R_Graphite')))
assert not desk.overlap(tree(parts('ROOM-01R_Cement')+parts('ROOM-01R_Graphite')))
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
# Numerical reach estimate only. Retained for consistent furniture measurements.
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
obstacles=tree(parts('ROOM-02')+parts('ROOM-03')+parts('ROOM-05')+parts('ROOM-06')+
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
# Temporary inspection lights. No materials or lights are written back to exports.
softbox((1.54,4.284,1.20),(1.62,3.98,.745),4,.155,.135,warm)
softbox((2.27,3.64,1.75),(2.08,4.06,.74),12,.56,.29,cool)
softbox((1.35,2.90,1.55),(2.08,3.33,.72),24,.62,.92,warm)
softbox((2.32,1.39,1.51),(3.34,1.15,1.37),25,.48,1.42,cool)
for z in (.746,1.111,1.488,1.896,2.31):
    softbox((3.202,1.15,z-.057),(3.36,1.15,z-.31),3,.042,.82,warm)
for o in s.objects:
    if o.name=='ENT-01_Hinge':
        o.rotation_mode='XYZ'
        o.rotation_euler.z=math.pi/2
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
 'studio':((.79,2.18,1.53),(2.36,4.06,1.15),24,1280,800),
 'console':((1.62,3.53,1.41),(1.91,4.034,.803),25,1280,800),
 'kit':((1.62,1.40,1.44),(3.33,1.15,1.23),25,910,1100),
 'camera':((2.53,.98,1.58),(3.32,1.15,1.453),29,1152,810),
 'board':((1.38,3.3,1.67),(3.14,3.16,1.512),24,1280,800),
 'return':((2.23,3.13,1.33),(2.804,3.772,.821),39,1100,770),
 'screen':((2.08,3.60,1.072),(2.08,4.15,.862),47,880,600)}
# Static calibration planes for this review only. Never write into the GLBs.
import numpy as np
def check_material(image):
    m=b.data.materials.new('Review only')
    m.use_nodes=True
    nt=m.node_tree
    n=nt.nodes.new('ShaderNodeTexImage')
    n.image=image
    e=nt.nodes.new('ShaderNodeEmission')
    e.inputs[1].default_value=.9
    nt.links.new(n.outputs[0],e.inputs[0])
    nt.links.new(e.outputs[0],nt.nodes['Material Output'].inputs['Surface'])
    return m
still=root/'review/1D/pov/clean/27.jpg'
if still.exists():
    b.ops.mesh.primitive_plane_add(size=1,location=(2.08,4.3923,1.19),rotation=(math.pi/2,0,0))
    monitor=b.context.object
    monitor.scale=(.599,.337,1)
    monitor.data.materials.append(check_material(b.data.images.load(str(still))))
# Registration sample to test readability of the trim and the 172:101 fit.
a=np.ones((404,688,4),np.float32)
a[:,:,:3]=.145
a[150:157,30:650,:3]=.36
for j,col in enumerate([(.25,.62,.58),(.33,.47,.65),(.86,.42,.23)]):
    for k in range(4):
        left=29+153*k
        a[24+j*40:59+j*40,left:left+150,:3]=col
a[20:167,383:387,:3]=(.98,.3,.12)
a[184:381,198:490,:3]=.075
for j,c in enumerate([(.91,.91,.84),(.87,.37,.12),(.12,.58,.56),(.27,.31,.41)]):
    a[184:381,28+j*39:66+j*39,:3]=c
for j,row in enumerate(['0100111','1100101','0100111','0100001','1110111']):
    for k,bit in enumerate(row):
        if bit=='1':a[329-j*30:359-j*30,239+k*30:269+k*30,:3]=(.97,.87,.7)
for i in range(8):a[184:381,504+i*16:519+i*16,:3]=i/8
slate=b.data.images.new('Alignment slate',width=688,height=404)
slate.pixels.foreach_set(a.ravel())
panel.data.materials[0]=check_material(slate)
original=panel.data.materials[0]
args=sys.argv[sys.argv.index('--')+1:]
for name in args:
    if name not in views:continue
    chair.rotation_mode='XYZ'
    chair.rotation_euler.z=0
    chair.location=(2.08,3.5,0)
    panel.data.materials[0]=original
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
