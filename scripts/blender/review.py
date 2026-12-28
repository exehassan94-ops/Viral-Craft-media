"""Reopen runtime models in isolation. Arguments after -- are shot names."""
import bpy as b, sys, math, json, struct
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
root=Path.cwd()
out=root/'review/1A'
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
stats={}
for name in ['ENT-01','ENT-02']:
    path=root/f'public/models/{name}.glb'
    raw=path.read_bytes()
    magic,version,size,length=struct.unpack_from('<4sIII',raw)
    assert magic==b'glTF' and version==2 and size==len(raw)
    doc=json.loads(raw[20:20+length])
    assert all('bufferView' in im for im in doc['images'])
    prim=[p for m in doc['meshes'] for p in m['primitives']]
    assert all({'NORMAL','TEXCOORD_0'}<=p['attributes'].keys() for p in prim)
    stats[name]=dict(bytes=size,meshes=len(doc['meshes']),materials=len(doc['materials']),
        triangles=sum(doc['accessors'][p['indices']]['count']//3 for p in prim),
        primitives=len(prim),clips=doc.get('animations',[]))
    print(stats,flush=True)
    b.ops.import_scene.gltf(filepath=str(path))
for im in b.data.images:
    assert tuple(im.size)==(768,1536),im.name
leaf=b.data.objects['ENT-01_Hinge']
assert (leaf.location-Vector((.418,-.031,0))).length<.00001
for o in s.objects:
    assert all(math.isfinite(v) for row in o.matrix_world for v in row)
    if o.type=='MESH':
        assert all(math.isfinite(c) for v in o.data.vertices for c in v.co)
        assert all(math.isfinite(c) for uv in o.data.uv_layers.active.data for c in uv.uv)
        assert all(p.area>1e-12 for p in o.data.polygons),o.name
def tree(obs):
    verts=[]; faces=[]
    for o in obs:
        k=len(verts)
        verts.extend(o.matrix_world@v.co for v in o.data.vertices)
        faces.extend(tuple(k+i for i in p.vertices) for p in o.data.polygons)
    return BVHTree.FromPolygons(verts,faces,all_triangles=True)
def angle(a):
    leaf.rotation_mode='XYZ'
    leaf.rotation_euler.z=math.radians(a)
    b.context.view_layer.update()
    assert abs(leaf.matrix_world[1][0]-math.sin(math.radians(a)))<1e-5
if 'validate' in sys.argv:
    static=tree([o for o in s.objects if o.type=='MESH' and o.parent!=leaf])
    clearance=1
    for a in range(91):
        angle(a)
        moving=tree(leaf.children)
        hits=moving.overlap(static)
        if hits:
            for o in leaf.children:
                for q in s.objects:
                    if q.type=='MESH' and q.parent!=leaf:
                        pairs=tree([o]).overlap(tree([q]))
                        if pairs:
                            print(o.name,q.name,len(pairs),o.matrix_world@o.data.polygons[pairs[0][0]].center,flush=True)
            raise ValueError(('Collision',a))
        if a>=85:
            for i in range(161):
                pt=(0,-1.2+i*.01,1.1)
                clearance=min(clearance,moving.find_nearest(pt)[3],static.find_nearest(pt)[3])
    assert clearance>.2,clearance
    stats['passage_angles']=[85,90]
    stats['sweep_degrees']=[0,90,1]
    stats['minimum_centerline_distance_m']=clearance
    print(stats,flush=True)
    (out/'validation.json').write_text(json.dumps(stats,indent=2))

def aim(o,pos,target):
    o.location=pos
    o.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
def light(pos,target,power,size,color):
    b.ops.object.light_add(type='AREA')
    o=b.context.object
    aim(o,pos,target)
    o.data.energy=power
    o.data.shape='DISK'
    o.data.size=size
    o.data.color=color
b.ops.object.camera_add()
cam=s.camera=b.context.object
s.world=b.data.worlds.new('Studio')
s.world.color=(.012,.011,.01)
s.render.engine='CYCLES'
s.cycles.samples=12
s.cycles.max_bounces=4
s.cycles.use_denoising=True
s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
shots={
    'front':(54,(0,-5.8,1.085),(0,0,1.085),37,1600,900),
    'closed':(0,(0,-4.3,1.12),(0,0,1.12),57,800,1100),
    'reverse':(32,(1.35,4.1,1.36),(0,0,1.12),54,800,1100),
    'detail':(25,(-.70,-1.25,1.18),(-.214,-.365,1.025),69,1100,750),
    'ajar':(21,(0,-5.8,1.085),(0,0,1.085),37,1600,900)}
for name in sys.argv[sys.argv.index('--')+1:]:
    if name not in shots: continue
    for o in list(s.objects):
        if o.type=='LIGHT' or o.name.startswith('StudioCard'): b.data.objects.remove(o,do_unlink=True)
    a,pos,target,lens,w,h=shots[name]
    angle(a)
    aim(cam,pos,target)
    cam.data.lens=lens
    if 'draft' in sys.argv:
        w//=2; h//=2; s.cycles.samples=3
    s.render.resolution_x=w; s.render.resolution_y=h
    back=name=='reverse'
    d=-1 if back else 1
    cinematic=name in ('front','ajar')
    s.view_settings.exposure=-1.25 if cinematic else -1.55
    light((-.45,-1.45*d,2.22),(0,0,1.25),55 if cinematic else 130,.52,(1,.83,.67))
    if cinematic:
        b.ops.object.light_add(type='SPOT')
        spot=b.context.object
        aim(spot,(1.1,-1.48,1.96),(.14,-.35,1.28))
        spot.data.energy=82
        spot.data.color=(1,.76,.5)
        spot.data.spot_size=.97
        spot.data.spot_blend=1
        spot.data.shadow_soft_size=.12
    light((1.7,-1.35*d,1.5),(0,0,1.05),13 if cinematic else 52,1.5,(1,.89,.76))
    light((-.55,-2.1*d,.65),(0,0,1.1),6 if cinematic else 16,.6,(1,.68,.42))
    # Temporary studio softbox through the opening. Never exported.
    b.ops.mesh.primitive_plane_add(size=2,location=(0,.59*d,1.15),rotation=(math.pi/2,0,0))
    card=b.context.object
    card.name='StudioCard'
    card.scale=(1.4,1.3,1)
    mat=b.data.materials.new('StudioWhite')
    mat.use_nodes=True
    nt=mat.node_tree
    em=nt.nodes.new('ShaderNodeEmission')
    em.inputs[0].default_value=(1,.82,.63,1)
    em.inputs[1].default_value=.55
    if cinematic:
        power=nt.nodes.new('ShaderNodeMath')
        power.operation='MULTIPLY_ADD'
        power.inputs[1].default_value=31
        power.inputs[2].default_value=7
        nt.links.new(nt.nodes.new('ShaderNodeLightPath').outputs['Is Camera Ray'],power.inputs[0])
        nt.links.new(power.outputs[0],em.inputs[1])
    nt.links.new(em.outputs[0],nt.nodes['Material Output'].inputs['Surface'])
    card.data.materials.append(mat)
    s.render.filepath=str(out/(name+('-draft' if 'draft' in sys.argv else '')+'.png'))
    b.ops.render.render(write_still=True)
