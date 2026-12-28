"""CHAR-02/03: separate seated bind, deform weights and 24 fps actions."""
import bpy as b, math, hashlib, json
from pathlib import Path
from mathutils import Vector, Matrix, Quaternion
from math import pi, sin, cos, exp
root=Path.cwd()
source=root/'assets-source/blender/CHAR-01.blend'
assert hashlib.sha256(source.read_bytes()).hexdigest()=='e4f3311cd0f4955fdc5f2741f37088163a5a9380cee87ef95ebaafc5ec8a2dad'
b.ops.wm.open_mainfile(filepath=str(source))
b.context.preferences.filepaths.save_version=0
s=b.context.scene
s.render.fps=24
s.frame_start=0
s.frame_end=96
origin=Vector((2.08,3.50,0))
parts=list(s.objects)
def pos(v):return origin+Vector(v)*.001
def clamp(x):return max(0,min(x,1))
def blend(a,c,t):
    t=clamp(t)
    t=t*t*(3-2*t)
    return {a:1-t,c:t}
def at(t,levels):
    for i in range(1,len(levels)):
        a,c=levels[i-1:i+1]
        if t<=c[0] or i==len(levels)-1:
            f=clamp((t-a[0])/(c[0]-a[0]))
            return [u+(v-u)*f for u,v in zip(a[1:],c[1:])]
def select(obs):
    b.ops.object.select_all(action='DESELECT')
    for o in obs:o.select_set(True)
    b.context.view_layer.objects.active=obs[0]
arm=b.data.armatures.new('CHAR-02_Skeleton')
rig=b.data.objects.new('CHAR-02_Seated',arm)
s.collection.objects.link(rig)
rig.show_in_front=True
arm.display_type='STICK'
select([rig])
b.ops.object.mode_set(mode='EDIT')
def bone(n,a,c,parent=None):
    e=arm.edit_bones.new(n)
    e.head=pos(a);e.tail=pos(c)
    if parent:e.parent=arm.edit_bones[parent]
bone('Seat',(0,47,484),(0,47,580))
bone('Pelvis',(0,47,580),(0,59,678),'Seat')
bone('Spine',(0,59,678),(0,83,834),'Pelvis')
bone('Chest',(0,83,834),(0,117,1055),'Spine')
bone('Neck',(0,117,1055),(0,138,1176),'Spine')
bone('Head',(0,138,1176),(0,176,1390),'Neck')
def suffix(side):return '.R' if side==1 else '.L'
def digit_x(side,k):return (-40-19*k) if side<0 else (17+19*k)
def palm_x(side):return -69 if side<0 else 48
for side in [-1,1]:
    f=suffix(side)
    bone('Thigh'+f,(side*89,47,580),(side*101,423,486),'Pelvis')
    bone('Shin'+f,(side*101,423,486),(side*111,451,100),'Thigh'+f)
    bone('Foot'+f,(side*111,451,100),(side*111,610,34),'Shin'+f)
    bone('Clavicle'+f,(0,111,1020),(side*204,111,1010),'Spine')
    bone('UpperArm'+f,(side*204,111,1010),(side*201,244,814),'Clavicle'+f)
    bone('Forearm'+f,(side*201,244,814),(side*91,425,796),'UpperArm'+f)
    bone('Hand'+f,(side*91,425,796),(palm_x(side),499,806),'Forearm'+f)
    bone('Thumb'+f,(palm_x(side),458,797),(side*15,507,773),'Hand'+f)
    for k in range(4):
        x=digit_x(side,k)
        label='Key'+str(k)+f
        bone(label,(x,496,805),(x,533,806),'Hand'+f)
        bone('Tip'+str(k)+f,(x,533,806),(x,560,770),label)
b.ops.object.mode_set(mode='OBJECT')

# Tailor each ring of the approved lofts to the seated rest shape.
legs=[(0,451,0,0),(369,435,369,0),(418,428,418,.10),(442,426,442,.32),
      (467,421,469,.65),(493,409,492,1.04),(541,367,520,1.31),
      (645,262,553,1.37),(747,157,575,1.43),(797,104,581,1.51),(853,49,584,1.54)]
arms=[(754,91,425,796,1.65),(809,108,389,798,1.65),(859,130,352,800,1.65),
      (917,154,312,804,1.61),(977,181,270,809,1.43),(1010,195,250,815,1.20),
      (1030,201,237,824,1.02),(1050,204,225,837,.84),(1072,206,214,853,.69),
      (1104,208,197,873,.52),(1190,211,154,945,.48),(1260,209,122,1000,.38),
      (1314,203,111,1030,.21),(1353,193,108,1050,.08),(1378,182,109,1062,0)]
arm_centers=[(754,352,-44),(758,352,-44),(785,345,-38),(810,342,-34),(832,339,-30),
 (843,337,-27),(859,334,-24),(917,320,-13),(977,302,1),(1010,293,8),(1030,288,11),
 (1050,282,12),(1072,276,9),(1104,266,6),(1190,242,0),(1260,222,0),(1314,205,0),
 (1353,197,0),(1371,190,0),(1378,186,0)]
tips={}
headrot=Matrix.Rotation(math.radians(-33),3,'X')
headparts={'Face','Scalp','Waves','Flyaway','Forelock','Filament','Temple','Roots','Ear cup','Slider','Headband'}
for o in parts:
    label=o.name.split('.')[0]
    side=1 if o.data.vertices[0].co.x<0 else -1
    f=suffix(side)
    weights={}
    if label=='Face':
        # The pitched head exposes the previously hidden crown below the curls.
        o.data.materials.append(b.data.materials['CHAR-01_Ebony'])
        for poly in o.data.polygons:
            if poly.center.z>1.695:poly.material_index=1
    def weight(i,w):
        for name,value in w.items():
            if value>1e-6:weights.setdefault((name,round(value,6)),[]).append(i)
    for v in o.data.vertices:
        x,y,z=v.co*1000
        if label in headparts:
            p=Vector((0,138,1176))+headrot@Vector((-x,-y,z-1474))
            w={'Head':1}
        elif label in ('Trouser leg','Outseam','Trainer','Outsole','Lace'):
            a,h,r=at(z,legs)
            d=-y*(.94 if z>500 else 1)
            h+=d*sin(r)
            if z>=640:h=max(484.8,h)
            p=(-x,a+d*cos(r),h)
            w=blend('Foot'+f,'Shin'+f,(z-90)/75) if z<300 else blend('Shin'+f,'Thigh'+f,(z-412)/105)
            if z>772:w=blend('Thigh'+f,'Pelvis',(z-772)/120)
        elif label=='Trouser seat':
            p=(-x*.956,49-y*.88,485+(z-779)*1.36)
            w={'Pelvis':1}
        elif label in ('Sleeve','Cuff','Cuff button'):
            a,d,h,r=at(z,arms)
            old,oy=at(z,arm_centers)
            u=-x-side*old
            q=-(y-oy)*(.78+.11*clamp((z-1060)/100))
            twist=side*.43*clamp((1110-z)/180)
            p=(side*a+u*cos(twist)-q*cos(r)*sin(twist),d+u*sin(twist)+q*cos(r)*cos(twist),h+q*sin(r))
            w=blend('Forearm'+f,'UpperArm'+f,(z-975)/110)
            if z>1240:w=blend('UpperArm'+f,'Clavicle'+f,(z-1240)/126)
        elif label=='Palm':
            u,oy=at(z,[(665,368,-57),(678,368,-56),(710,364,-51),(741,359,-45),(760,352,-42),(790,347,-39)])
            t=clamp((760-z)/82)
            px=side*91*(1-t)+palm_x(side)*t
            scale=1-.45*clamp((z-757)/28)
            p=(px+side*(y-oy)*.98*scale,425+(760-z)*.91,796+9*t-side*(x+side*u)*.73*scale)
            w=blend('Hand'+f,'Forearm'+f,(z-730)/45)
        elif label=='Thumb':
            p=(side*(16+(y+114)*.96),467+(722-z)*.75,785-side*(x+side*351)*.84)
            w=blend('Thumb'+f,'Hand'+f,(z-696)/28)
        elif label.startswith('Finger'):
            k=int(label[-1])
            t=clamp((678-z)/[75,83,78,61][k])
            mid=368+5*t-13*t*t
            u=y-(-88+21*k+(k-1.5)*3*t)
            vertical=-side*(x+side*mid)
            angle=.31-1.49*t*t
            # Bury the proximal ring inside the palm through the full key stroke.
            tuck=clamp(1-t/.29)
            fx=digit_x(side,k)
            p=(fx+(palm_x(side)-fx)*.37*tuck+side*u*.84*(1-.38*tuck),
               495+87*t-9*t**3-vertical*sin(angle)-8*(1-t)**5,
               805+20*t-56*t*t+vertical*cos(angle)*(1-.52*tuck)-4*tuck)
            w=blend('Key'+str(k)+f,'Tip'+str(k)+f,(t-.34)/.30)
            if t>.68:tips.setdefault((side,k),[]).append(Vector(p))
        else:
            # Raised shirt hem follows the lap, with extra clearance at the lumbar pad.
            a=clamp((z-955)/260)
            u=clamp((z-810)/166)
            p=Vector((-x,50+.15*(z-870)-y*(.77+.23*u),z-298+116*(1-u)**1.55))
            w=blend('Pelvis','Spine',(z-918)/166) if z<1090 else blend('Spine','Chest',(z-1090)/172)
            if label=='Neck':
                p.y+=12*clamp((z-1320)/50)*clamp((1450-z)/40)
                p=p.lerp(Vector((0,138,1176))+headrot@Vector((-x,-y,z-1474)),clamp((z-1410)/78))
                w=blend('Neck','Head',(z-1410)/75)
            elif z>1340:w=blend('Chest','Neck',(z-1340)/100)
        v.co=pos(p)
        weight(v.index,w)
    for (name,value),indices in weights.items():
        vg=o.vertex_groups.get(name) or o.vertex_groups.new(name=name)
        vg.add(indices,value,'REPLACE')
    o.data.update()

for m in list(b.data.materials):
    group=[o for o in s.objects if o.type=='MESH' and o.data.materials[0]==m]
    if not group:continue
    select(group)
    if len(group)>1:b.ops.object.join()
    o=b.context.object
    o.name=m.name.replace('CHAR-01','CHAR-02')
    o.data.name=o.name
    o.parent=rig
    if m.name.endswith(('Ebony','Curl')):
        tri=o.modifiers.new('Curve normals','TRIANGULATE')
        b.ops.object.modifier_apply(modifier=tri.name)
        for _ in range(8):
            ns=[n.vector.copy() for n in o.data.corner_normals]
            split=[p for p in o.data.polygons if any(ns[i].dot(p.normal)<.1 for i in p.loop_indices)]
            if not split:break
            for p in split:p.use_smooth=False
            o.data.update()
    mod=o.modifiers.new('Seated weights','ARMATURE')
    mod.object=rig

# Solve each fingertip's lowest point against the 15.615 mm key crown.
def strike(vs,wrist):
    lo,hi=0,.32
    for _ in range(22):
        angle=(lo+hi)/2
        z=796+9*cos(wrist)+71*sin(wrist)+min((v.z-805)*cos(wrist-angle)+(v.y-496)*sin(wrist-angle) for v in vs)
        if z>755.75:lo=angle
        else:hi=angle
    return angle
events=[(6,-1,0),(11,1,1),(16,-1,2),(22,1,0),(26,-1,1),(32,1,3),(38,1,0),
        (47,-1,3),(52,1,2),(56,-1,0),(63,1,1),(70,-1,1),(76,1,0),(81,-1,2),(88,1,2)]
select([rig])
rig.animation_data_create()
for name in ('Idle','Typing','HeadTurn'):
    action=b.data.actions.new(name)
    action.use_fake_user=True
    rig.animation_data.action=action
    for i in range(97):
        t=i*2*pi/96
        def turn(n,x=0,y=0,z=0):
            pb=rig.pose.bones[n]
            rest=pb.bone.matrix_local.to_quaternion()
            q=Quaternion((0,0,1),z)@Quaternion((0,1,0),y)@Quaternion((1,0,0),x)
            pb.rotation_mode='QUATERNION'
            pb.rotation_quaternion=rest.inverted()@q@rest
            pb.keyframe_insert('rotation_quaternion',frame=i,group=n)
        breath=sin(t-.4)-sin(-.4)
        turn('Chest',-.025*breath)
        turn('Neck',-.017*breath)
        look=sin(t/2)**4 if name=='HeadTurn' else 0
        turn('Head',.024*sin(t)+.205*look+(.021*sin(t*3) if name=='Typing' else 0),.038*look,-.209*look+.016*sin(2*t))
        for side in (-1,1):
            wrist=0
            if name=='Typing':
                wrist=.014*sin(t/2)**2*(.8+sin(3*t+side))-.011*sum(
                    .5+.5*cos((i-f)*pi/5) for f,a,j in events if a==side and abs(i-f)<=5)
            turn('Hand'+suffix(side),wrist)
            for k in range(4):
                q=sum(.5+.5*cos((i-f)*pi/4) for f,a,j in events if side==a and k==j and abs(i-f)<=4) if name=='Typing' else 0
                lift=sum(.5+.5*cos((i-f)*pi/4) for f,a,j in events if side==a and abs(k-j)==1 and abs(i-f)<=4) if name=='Typing' else 0
                turn('Key'+str(k)+suffix(side),-q*strike(tips[side,k],wrist)+lift*.043)
                turn('Tip'+str(k)+suffix(side),lift*.029)
    print('Action',action.name,action.frame_range,flush=True)
rig.animation_data.action=b.data.actions['Typing']
s.frame_set(0)
out=root/'review/1E'
out.mkdir(exist_ok=True)
(out/'timing.json').write_text(json.dumps(events))
b.ops.wm.save_as_mainfile(filepath=str(root/'assets-source/blender/CHAR-02.blend'))
assert 'FINISHED' in b.ops.export_scene.gltf(filepath=str(root/'public/models/CHAR-02.glb'),
    export_format='GLB',export_animation_mode='ACTIONS',export_force_sampling=True,
    export_skins=True,export_animations=True,export_frame_range=True,
    export_image_format='JPEG',export_jpeg_quality=93)
