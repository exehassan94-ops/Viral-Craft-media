"""Reopen exported motion in an isolated seating and keyboard test."""
import bpy as b, sys, math, json, hashlib
from pathlib import Path
from mathutils import Vector
root=Path.cwd()
out=root/'review/1E'
args=sys.argv[sys.argv.index('--')+1:]
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
s.render.fps=24
refs=json.loads((root/'review/1C/validation.json').read_text())
refs['ROOM-01']=json.loads((root/'review/1B/validation.json').read_text())
for name in ['ROOM-01','ROOM-02','ROOM-03','ROOM-04','ROOM-05','CHAR-02']:
    path=root/f'public/models/{name}.glb'
    if name in refs:assert hashlib.sha256(path.read_bytes()).hexdigest()==refs[name]['sha256']
    b.ops.import_scene.gltf(filepath=str(path))
rig=next(o for o in s.objects if o.type=='ARMATURE')
for o in s.objects:
    if o.name.startswith('ROOM-05_Headphones'):o.hide_render=True
an=rig.animation_data
if an:
    an.action=None
    for tr in an.nla_tracks:tr.mute=True
actions={a.name.split('_')[0]:a for a in b.data.actions}
print('Imported actions',[(a.name,list(a.frame_range)) for a in b.data.actions],flush=True)
def play(clip,i):
    a=actions[clip]
    an.action=a
    an.action_slot=a.slots[0]
    s.frame_set(int(a.frame_range[0])+i)
if 'validate' in args:
    import numpy as np, struct
    from mathutils.bvhtree import BVHTree
    raw=path.read_bytes()
    magic,version,size,n=struct.unpack_from('<4sIII',raw)
    assert (magic,version,size)==(b'glTF',2,len(raw))
    doc=json.loads(raw[20:20+n])
    assert set(actions)=={'Idle','Typing','HeadTurn'}
    assert len(doc['skins'])==1 and len(doc['images'])==1
    parts=[p for m in doc['meshes'] for p in m['primitives']]
    assert all({'TEXCOORD_0','JOINTS_0','WEIGHTS_0','NORMAL'}<=p['attributes'].keys() for p in parts)
    result=dict(bytes=size,sha256=hashlib.sha256(raw).hexdigest(),joints=len(rig.data.bones),
        meshes=len(doc['meshes']),materials=len(doc['materials']),primitives=len(parts),
        triangles=sum(doc['accessors'][p['indices']]['count']//3 for p in parts),clips={})
    obs=[o for o in s.objects if o.type=='MESH' and o.name.startswith('CHAR-02')]
    for o in obs:
        assert o.find_armature()==rig
        assert all(0<len(v.groups)<=4 and abs(sum(g.weight for g in v.groups)-1)<1e-4 for v in o.data.vertices)
        assert all(math.isfinite(c) for t in o.data.uv_layers.active.data for c in t.uv)
        assert all(p.area>1e-13 for p in o.data.polygons)
    def tree(objects):
        verts=[];faces=[]
        for o in objects:
            k=len(verts)
            verts.extend(o.matrix_world@v.co for v in o.data.vertices)
            faces.extend(tuple(k+i for i in p.vertices) for p in o.data.polygons)
        return BVHTree.FromPolygons(verts,faces,all_triangles=True)
    def fixed(prefix):return tree([o for o in s.objects if o.type=='MESH' and o.name.startswith(prefix)])
    keyboard=fixed('ROOM-04_Laptop_Key')
    seat=fixed('ROOM-03')
    desk=fixed('ROOM-02')
    laptop=fixed('ROOM-04')
    skin=next(o for o in obs if o.name.endswith('Skin'))
    foot=next(o for o in obs if o.name.endswith('Sole'))
    cloth=next(o for o in obs if o.name.endswith('Poplin'))
    trousers=next(o for o in obs if o.name.endswith('Twill'))
    def coords(o):
        m=o.data
        a=np.empty(len(m.vertices)*3,dtype=np.float32)
        m.vertices.foreach_get('co',a)
        mat=np.array(o.matrix_world)
        return a.reshape(-1,3)@mat[:3,:3].T+mat[:3,3]
    events=json.loads((out/'timing.json').read_text())
    groups={}
    for k in range(4):
        for side in (-1,1):
            vg=skin.vertex_groups['Tip'+str(k)+('.R' if side>0 else '.L')].index
            groups[side,k]=[v.index for v in skin.data.vertices if any(g.group==vg and g.weight>.99 for g in v.groups)]
    contacts=[];intersections={}
    play('Idle',0)
    dg=b.context.evaluated_depsgraph_get()
    seated=tree([trousers.evaluated_get(dg)])
    for o in s.objects:
        if o.type=='MESH' and o.name.startswith('ROOM-03'):
            collisions=seated.overlap(tree([o]))
            if collisions:
                centers=np.array([o.matrix_world@o.data.polygons[i].center for _,i in collisions])
                print(o.name,len(collisions),centers.min(0),centers.max(0),flush=True)
                intersections[o.name]=len(collisions)
    for clip in ('Idle','Typing','HeadTurn'):
        assert list(actions[clip].frame_range)==[0,96]
        poses=[]
        for i in range(97):
            play(clip,i)
            poses.append(np.array([p.matrix for p in rig.pose.bones]))
            co=coords(skin.evaluated_get(dg))
            assert np.isfinite(co).all()
            if clip=='Typing':
                for frame,side,k in events:
                    if frame!=i:continue
                    points=co[groups[side,k]]
                    p=points[points[:,2].argmin()]
                    h=keyboard.ray_cast(Vector(p)+Vector((0,0,.02)),(0,0,-1),.04)[0]
                    assert h is not None,(i,p)
                    contacts.append([i,side,k,*map(float,p),float((p[2]-h.z)*1000)])
            if i%24==0 or clip=='Typing':
                hand=tree([skin.evaluated_get(dg)])
                for test,static in [('keys',laptop),('desk',desk)]:
                    count=len(hand.overlap(static))
                    if count:intersections[test]=max(intersections.get(test,0),count)
            if i%24==0:
                arm=tree([cloth.evaluated_get(dg)])
                for test,static in [('shirt_chair',seat),('shirt_desk',desk),('shirt_laptop',laptop)]:
                    count=len(arm.overlap(static))
                    if count:intersections[test]=max(intersections.get(test,0),count)
                for o in obs:
                    v=coords(o.evaluated_get(dg))
                    assert np.isfinite(v).all()
                    if o==foot:assert abs(v[:,2].min())<.0001
        poses=np.array(poses)
        assert np.isfinite(poses).all()
        error=float(np.max(np.abs(poses[0]-poses[-1])))
        assert error<1e-5
        diffs=np.abs(np.diff(poses,axis=0))
        assert diffs.max()>.0001
        result['clips'][clip]=dict(seconds=4,frames_checked=97,loop_matrix_error=error,
             max_matrix_step=float(diffs.max()),seam_step_delta=float(abs((poses[-1]-poses[-2])-(poses[1]-poses[0])).max()))
    print('intersections',intersections,'taps',[(c[0],round(c[-1],3)) for c in contacts],flush=True)
    print('seat contacts',len(tree([trousers.evaluated_get(dg)]).overlap(seat)),flush=True)
    print(result,flush=True)
    assert not intersections
    assert len(contacts)==15 and all(0<=c[-1]<.35 for c in contacts)
    result['contacts_frame_side_digit_xyz_m_gap_mm']=contacts
    (out/'validation.json').write_text(json.dumps(result,indent=2))
def aim(o,p,t):
    o.location=p
    o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
def light(p,t,power,size,c):
    b.ops.object.light_add(type='AREA')
    o=b.context.object
    aim(o,p,t)
    o.data.energy=power
    o.data.shape='DISK'
    o.data.size=size
    o.data.color=c
light((1.37,4.28,1.82),(2.08,3.6,1),32,.84,(1,.91,.8))
light((2.95,3.9,1.92),(2.08,3.6,1.1),26,.92,(.76,.88,1))
light((1.49,2.39,2.4),(2.2,3.7,.7),66,1.1,(1,.91,.78))
light((.48,3.52,1.1),(2.08,3.7,.48),30,1.12,(.83,.9,1))
b.ops.object.camera_add()
cam=s.camera=b.context.object
cam.data.clip_start=.008
s.world=b.data.worlds.new('Inspection')
s.world.color=(.08,.08,.08)
s.render.engine='CYCLES'
s.cycles.samples=5
s.cycles.max_bounces=3
s.cycles.use_denoising=True
s.render.use_persistent_data=True
s.render.resolution_percentage=100
s.view_settings.view_transform='AgX'
s.view_settings.look='AgX - Medium High Contrast'
s.view_settings.exposure=-.7
views={
 'seat':((.16,3.85,.96),(2.08,3.76,.717),35,1024,860),
 'face':((1.31,4.264,1.30),(2.08,3.708,1.171),42,1080,840),
 'keys':((1.91,3.788,1.16),(2.08,4.018,.791),47,1120,710),
 'shoulder':((1.446,2.85,1.57),(2.08,3.855,1.079),33,1104,768)}
def camera(view,scale=1):
    p,t,lens,w,h=views[view]
    aim(cam,p,t)
    cam.data.lens=lens
    s.render.resolution_x=int(w*scale)
    s.render.resolution_y=int(h*scale)
def render(path):
    s.render.filepath=str(path)
    b.ops.render.render(write_still=True)
if 'bench' in args or 'motion' in args:
    s.render.engine='BLENDER_WORKBENCH'
    shading=s.display.shading
    shading.light='STUDIO'
    shading.color_type='TEXTURE'
    shading.show_cavity=True
    shading.show_specular_highlight=False
    shading.cavity_type='SCREEN'
    shading.curvature_ridge_factor=.42
    shading.curvature_valley_factor=.65
    s.display.render_aa='5'
    for o in s.objects:
        if o.type=='MESH':
            for m in o.data.materials:
                if m and m.node_tree:
                    for n in m.node_tree.nodes:
                        if n.type=='TEX_IMAGE':m.node_tree.nodes.active=n
    s.view_settings.exposure=.52
if 'motion' in args:
    import subprocess, tempfile
    with tempfile.TemporaryDirectory() as td:
        for clip,view in [('Idle','seat'),('Typing','keys'),('HeadTurn','face')]:
            camera(view)
            s.render.resolution_x=864
            s.render.resolution_y=640
            if clip=='Idle':
                aim(cam,(.79,3.98,1.18),(2.08,3.764,1.012))
                cam.data.lens=39
            if clip=='Typing':
                aim(cam,(1.956,3.818,1.145),(2.072,4.010,.779))
                cam.data.lens=42
            for frame in range(96):
                play(clip,frame)
                render(Path(td)/('%03d.png'%frame))
            subprocess.run(['ffmpeg','-loglevel','error','-y','-framerate','24','-i',str(Path(td)/'%03d.png'),
               '-c:v','libx264','-pix_fmt','yuv420p','-crf','16','-movflags','+faststart',str(out/(clip+'.mp4'))],check=True)
for view in views:
    if view in args:
        play('Typing',6)
        if 'draft' in args:s.cycles.samples=2
        camera(view,.55 if 'draft' in args else 1)
        render(out/(view+('_draft' if 'draft' in args else '')+'.png'))
