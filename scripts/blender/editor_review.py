"""Local-only character review. Reimport the exported GLB with a neutral studio."""
import bpy as b, sys, json, hashlib, struct, math
from mathutils import Vector
from pathlib import Path
root=Path.cwd()
out=root/'review/1D'
out.mkdir(exist_ok=True)
path=root/'public/models/CHAR-01.glb'
raw=path.read_bytes()
magic,version,size,n=struct.unpack_from('<4sIII',raw)
doc=json.loads(raw[20:20+n])
assert (magic,version,size)==(b'glTF',2,len(raw))
assert not any(doc.get(k) for k in ('animations','skins','cameras'))
assert len(doc['images'])==1 and 'bufferView' in doc['images'][0]
assert b'WhatsApp' not in raw and b'front.jpg' not in raw
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
assert 'FINISHED' in b.ops.import_scene.gltf(filepath=str(path))
assert len(b.data.images)==1 and tuple(b.data.images[0].size)==(1536,1024)
stats=dict(bytes=size,sha256=hashlib.sha256(raw).hexdigest(),triangles=0,
    materials=len(doc['materials']),meshes=len(doc['meshes']),maps=['1536x1024 portrait'],rig=False)
points=[]
for o in s.objects:
    m=o.data
    assert all(math.isfinite(c) for row in o.matrix_world for c in row)
    assert all(math.isfinite(c) for v in m.vertices for c in v.co)
    assert all(math.isfinite(c) for t in m.uv_layers.active.data for c in t.uv)
    points.extend(o.matrix_world@v.co for v in m.vertices)
    stats['triangles']+=len(m.polygons)
    bad=sum(p.area<1e-13 for p in m.polygons)
    flip=sum(sum(m.corner_normals[i].vector.dot(p.normal) for i in p.loop_indices)<=0 for p in m.polygons)
    if bad or flip: print(o.name,'degenerate',bad,'normal mismatches',flip,flush=True)
    if 'validate' in sys.argv:assert not bad and not flip,o.name
stats['bounds_m']=[[fn(v[i] for v in points) for i in range(3)] for fn in [min,max]]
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
s.world.color=(.23,.229,.23)
s.view_settings.exposure=-.87
s.render.engine='CYCLES'
s.cycles.samples=4
s.render.use_persistent_data=True
s.cycles.use_denoising=True
s.cycles.max_bounces=3
s.render.resolution_percentage=100
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
views={'front':(0,1.15,1.536,92,920,1040),'angle':(41,1.15,1.536,92,920,1040),
       'profile':(-86,1.15,1.536,92,920,1040),'body':(8,3.85,.865,71,780,1320),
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
