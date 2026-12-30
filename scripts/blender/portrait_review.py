"""Local-only character review. Reimport the exported GLB with a neutral studio."""
import bpy as b, sys, json, hashlib, struct, math
from mathutils import Vector
from pathlib import Path
root=Path.cwd()
out=root/'review/1D/revision'
out.mkdir(exist_ok=True)
path=root/'public/models/CHAR-01R.glb'
raw=path.read_bytes()
magic,version,size,n=struct.unpack_from('<4sIII',raw)
doc=json.loads(raw[20:20+n])
assert (magic,version,size)==(b'glTF',2,len(raw))
assert not any(doc.get(k) for k in ('animations','skins','cameras'))
assert len(doc['images'])==4 and all('bufferView' in im for im in doc['images'])
assert b'WhatsApp' not in raw and b'front.jpg' not in raw
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
assert 'FINISHED' in b.ops.import_scene.gltf(filepath=str(path))
assert sorted(tuple(im.size) for im in b.data.images)==[(256,256),(256,256),(1536,1024),(2048,1536)]
stats=dict(bytes=size,sha256=hashlib.sha256(raw).hexdigest(),triangles=0,
    materials=len(doc['materials']),meshes=len(doc['meshes']),maps={im.name:list(im.size) for im in b.data.images},rig=False)
import numpy as np
points=[]
for o in s.objects:
    m=o.data
    assert all(math.isfinite(c) for row in o.matrix_world for c in row)
    def read(seq,field,width):
        a=np.empty(len(seq)*width,dtype=np.float32)
        seq.foreach_get(field,a)
        assert np.isfinite(a).all()
        return a.reshape(-1,width)
    co=read(m.vertices,'co',3)
    read(m.uv_layers.active.data,'uv',2)
    matrix=np.array(o.matrix_world)
    world=co@matrix[:3,:3].T+matrix[:3,3]
    points.extend([world.min(axis=0),world.max(axis=0)])
    stats['triangles']+=len(m.polygons)
    bad=(read(m.polygons,'area',1)<1e-13).sum()
    face=read(m.polygons,'normal',3)
    corner=read(m.corner_normals,'vector',3).reshape(-1,3,3)
    flip=((corner.mean(axis=1)*face).sum(axis=1)<=0).sum()
    if bad or flip: print(o.name,'degenerate',bad,'normal mismatches',flip,flush=True)
    if 'validate' in sys.argv:assert not bad and not flip,o.name
stats['bounds_m']=[[float(fn(v[i] for v in points)) for i in range(3)] for fn in [min,max]]
if 'validate' in sys.argv:
    stats.update(degenerate_faces=0,opposed_normals=0,finite_uvs=True,finite_positions=True)
print(stats,flush=True)
if 'validate' in sys.argv:
    assert abs(stats['bounds_m'][0][2])<.0001 and 1.70<stats['bounds_m'][1][2]<1.78
    (out/'validation.json').write_text(json.dumps(stats,indent=2))
def aim(o,p,t):
    o.location=p
    o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
def light(p,t,w,width,color):
    b.ops.object.light_add(type='AREA')
    o=b.context.object
    aim(o,p,t)
    o.data.shape='DISK'
    o.data.energy=w
    o.data.size=width
    o.data.color=color
light((-.95,-1.23,2.25),(0,0,1.52),55,1.36,(1,.94,.87))
light((1.15,-1.1,1.64),(0,0,1.55),34,1.24,(.87,.94,1))
light((.56,.66,2.19),(0,0,1.54),52,.84,(.83,.91,1))
light((-.99,-.44,.88),(0,0,.66),23,.92,(1,.94,.85))
b.ops.object.camera_add()
cam=s.camera=b.context.object
cam.data.clip_start=.01
s.world=b.data.worlds.new('Studio')
s.world.color=(.062,.062,.066)
s.view_settings.exposure=-.68
s.render.engine='CYCLES'
s.cycles.samples=5
s.render.use_persistent_data=True
s.cycles.use_denoising=True
s.cycles.max_bounces=3
s.render.resolution_percentage=100
s.view_settings.view_transform='AgX'
s.view_settings.look='None'
views={'front':(0,1.15,1.54,84,828,936),'angle':(35,1.15,1.54,84,828,936),
       'profile':(-86,1.15,1.54,84,828,936),'body':(8,3.85,.865,71,780,1320),
       'back':(159,3.85,.865,71,780,1320)}
args=sys.argv[sys.argv.index('--')+1:]
for name in args:
    if name not in views:continue
    deg,d,h,lens,w,H=views[name]
    a=math.radians(deg)
    aim(cam,(d*math.sin(a),-d*math.cos(a),h+.013),(0,0,h))
    cam.data.lens=lens
    if 'draft' in args:w//=2;H//=2;s.cycles.samples=3
    s.render.resolution_x=w
    s.render.resolution_y=H
    s.render.filepath=str(out/(name+('_draft' if 'draft' in args else '')+'.png'))
    b.ops.render.render(write_still=True)

