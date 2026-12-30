"""Phase 1C revision. Independently posed accessory groups."""
import bpy as b, bmesh, math
from math import pi,cos,sin
from mathutils import Vector, Matrix
from pathlib import Path
root=Path.cwd()
b.ops.wm.read_factory_settings(use_empty=True)
b.context.preferences.filepaths.save_version=0
s=b.context.scene
s.unit_settings.system='METRIC'
def mat(name,color,r=.45,m=0):
    a=b.data.materials.new('Studio_'+name)
    a.use_nodes=True
    p=a.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(*color,1)
    p.inputs['Metallic'].default_value=m
    p.inputs['Roughness'].default_value=r
    a.diffuse_color=(*color,1)
    return a
steel=mat('Steel',(.033,.036,.041),.32,.66)
carbon=mat('Laminate',(.034,.035,.038),.42)
red=mat('Oxide',(.47,.032,.018),.36,.28)
rubber=mat('Rubber',(.009,.009,.011),.63)
hide=mat('Leather',(.023,.023,.027),.4)
suede=mat('Suede',(.049,.046,.047),.79)
alu=mat('Aluminium',(.32,.33,.35),.29,.81)
glass=mat('Glass',(.012,.017,.023),.18,.26)
key=mat('Key',(.017,.018,.021),.51)
ink=mat('Legends',(.67,.68,.65))
bronze=mat('Copper',(.42,.155,.054),.3,.68)
def empty(name,pos,parent=None):
    o=b.data.objects.new(name,None)
    s.collection.objects.link(o)
    o.location=pos
    o.parent=parent
    o.empty_display_size=.04
    return o
def mesh(name,points,faces,material,bevel=0,smooth=False):
    data=b.data.meshes.new(name)
    data.from_pydata(points,[],faces)
    if name!='Display':
        bm=bmesh.new()
        bm.from_mesh(data)
        assert all(e.is_manifold for e in bm.edges),name
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        bm.to_mesh(data)
        bm.free()
    data.update()
    data.materials.append(material)
    o=b.data.objects.new(name,data)
    s.collection.objects.link(o)
    o.parent=group
    if smooth:data.polygons.foreach_set('use_smooth',[True]*len(data.polygons))
    if bevel:
        mod=o.modifiers.new('Fillet','BEVEL')
        mod.width=bevel
        mod.segments=2 if bevel>.006 else 1
        mod.harden_normals=True
    return o
def loft(name,rings,material,bevel=0,smooth=False):
    n=len(rings[0])
    k=n*(len(rings)-1)
    faces=[tuple(range(n)),tuple(range(k,k+n))]
    for j in range(0,k,n):
        faces.extend((j+i,j+(i+1)%n,j+(i+1)%n+n,j+i+n) for i in range(n))
    return mesh(name,[v for ring in rings for v in ring],faces,material,bevel,smooth)
def box(name,p,d,material,bevel=0,rot=(0,0,0)):
    x,y,z=[a/2 for a in d]
    o=loft(name,[[(-x,-y,h),(x,-y,h),(x,y,h),(-x,y,h)] for h in (-z,z)],material,bevel)
    o.location=p
    o.rotation_euler=rot
    return o
def strut(name,a,c,w,h,material,r=.002):
    vec=Vector(c)-Vector(a)
    return box(name,(Vector(a)+Vector(c))/2,(w,h,vec.length),material,r,vec.to_track_quat('Z','Y').to_euler())
def circle(name,p,r,length,material,axis='Z',n=24,bevel=0):
    o=loft(name,[[(r*cos(2*pi*i/n),r*sin(2*pi*i/n),z) for i in range(n)] for z in (-length/2,length/2)],material,bevel)
    o.location=p
    o.rotation_euler={'Z':(0,0,0),'X':(0,pi/2,0),'Y':(pi/2,0,0)}[axis]
    for f in o.data.polygons:
        f.use_smooth=len(f.vertices)==4
    return o
def pipe(name,points,r,material,n=8):
    rings=[]
    up=Vector((0,0,1))
    pts=list(map(Vector,points))
    for i,p in enumerate(pts):
        t=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
        if abs(t.dot(up))>.999:up=t.orthogonal().normalized()
        side=t.cross(up).normalized()
        up=side.cross(t).normalized()
        rings.append([p+r*(cos(2*pi*j/n)*side+sin(2*pi*j/n)*up) for j in range(n)])
    o=loft(name,rings,material,smooth=True)
    for p in o.data.polygons:
        if len(p.vertices)>4:p.use_smooth=False
    return o
def oval(name,levels,material,power=.65,n=24):
    def f(t):return math.copysign(abs(t)**power,t)
    rings=[[(x+w*f(cos(2*pi*i/n)),y+d*f(sin(2*pi*i/n)),z) for i in range(n)] for z,x,y,w,d in levels]
    return loft(name,rings,material,smooth=True)

out=root/'review/1C/revision'
out.mkdir(exist_ok=True)
paper=mat('Paper',(.84,.759,.595),.76)
amber=mat('Amber',(.85,.239,.045),.58)
teal=mat('Teal',(.047,.225,.252),.54)
oak=mat('Walnut',(.155,.055,.019),.51)
base=empty('ROOM-06_Studio',(0,0,0))
def anchor(name,p,angle=0):
    g=empty('ROOM-06_'+name,p,base)
    g.rotation_euler.z=angle
    return g
font=b.data.fonts.load('C:/Windows/Fonts/arialbd.ttf')
def label(word,p,size,m=paper,flat=False):
    c=b.data.curves.new(word,'FONT')
    c.font=font;c.body=word;c.size=size;c.align_x='CENTER';c.align_y='CENTER';c.resolution_u=3
    o=b.data.objects.new(word,c)
    s.collection.objects.link(o)
    o.location=p;o.parent=group
    if not flat:o.rotation_euler.x=pi/2
    c.materials.append(m)
# Dense edit console with a jog wheel, raised transport keys and faders.
group=anchor('Controller',(1.635,3.989,.740),-.075)
box('Side cheeks',(0,0,.017),(.336,.204,.034),oak,.006)
box('Chassis',(0,0,.019),(.319,.206,.038),steel,.005)
box('Top',(0,0,.039),(.313,.198,.002),carbon,.0009)
for r,z,h,m in [(.063,.041,.002,rubber),(.056,.047,.010,alu),(.052,.053,.002,steel),(.042,.0545,.001,carbon)]:
    circle('Jog',( .081,.016,z),r,h,m,n=48,bevel=.00045)
for i in range(32):
    a=i*pi/16
    box('Mark',(.081+.058*cos(a),.016+.058*sin(a),.0422),(.005,.001,.0003),red if i%8==0 else ink,0,(0,0,a))
circle('Dimple',(.109,.02,.0553),.009,.0005,rubber,n=24)
for j in range(4):
    x=-.13+j*.038
    box('Slot',(x,.045,.0403),(.005,.066,.0005),rubber)
    box('Slider',(x,.028+.011*(j*3%4),.045),(.028,.012,.009),alu,.001)
    circle('Dial',(x,-.012,.047),.012,.014,steel,bevel=.001)
    box('Index',(x,-.005,.0541),(.0015,.007,.0002),paper)
for j in range(8):
    x=-.13+j*.037
    box('Transport',(x,-.062,.044),(.030,.030,.008),[rubber,rubber,red,steel,steel,teal,paper,amber][j],.002)
    label(['IN','OUT','CUT','<','>','LOOP','II','PLAY'][j],(x,-.062,.0482),.007,steel if j>=6 else paper,True)
# Counterbalanced task light, bolted to its own circular base.
group=anchor('TaskLight',(1.356,4.388,.740))
circle('Foot',(0,0,.012),.091,.024,steel,bevel=.003)
for a,c in [((0,0,.033),(-.138,.006,.354)),((-.138,.006,.354),(.182,-.104,.63))]:
    for q in [-.011,.011]:
        strut('Arm',Vector(a)+Vector((0,q,0)),Vector(c)+Vector((0,q,0)),.013,.009,steel,.002)
    for p in ((a,c) if a[0]==0 else (c,)):
        circle('Joint',p,.023,.036,steel,'Y',20,.001)
        circle('Pivot',(p[0],p[1]-.02,p[2]),.012,.006,bronze,'Y')
circle('Neck',(.182,-.104,.594),.012,.076,bronze)
loft('Shade',[[ (.182+r*cos(i*pi/18),-.104+r*sin(i*pi/18),z) for i in range(36)] for r,z in [(.097,.473),(.097,.49),(.036,.57),(.028,.573)]],steel,.002)
circle('Diffuser',(.182,-.104,.472),.091,.002,paper,n=40)
# Notebook and china on the return beside the headphones.
group=anchor('Notes',(2.804,3.824,.740),-1.39)
box('Binding',(0,0,.009),(.211,.27,.018),teal,.004)
box('Block',(0,0,.019),(.206,.262,.009),paper,.003)
label('CUT NOTES',(-.011,.091,.0237),.029,steel,True)
for i in range(7):box('Rule',(-.011,.053-.022*i,.0237),(.15,.00065,.0002),bronze)
box('Band',(.081,0,.0245),(.011,.27,.002),red)
strut('Pencil',(-.072,-.081,.029),(.039,.048,.029),.007,.007,amber,.001)
group=anchor('Cup',(2.725,4.139,.740),-.23)
circle('Coaster',(0,0,.003),.066,.006,oak)
loft('Stoneware',[[(r*cos(i*pi/18),r*sin(i*pi/18),z) for i in range(36)] for r,z in [(.033,.006),(.045,.095),(.044,.1),(.040,.1),(.039,.094),(.034,.02)]],paper,smooth=True)
circle('Coffee',(0,0,.087),.0385,.001,oak,n=36)
pipe('Handle',[(.039+.033*sin(i*pi/12),0,.056+.03*cos(i*pi/12)) for i in range(13)],.006,paper)
# Fixed shelf uprights and trays within the deep architectural niche.
group=anchor('Rack',(3.222,1.15,0),-pi/2)
for z in [.325,.746,1.111,1.488,1.896]:
    box('Deck',(0,.108,z-.016),(.991,.27,.032),oak,.003)
    box('Lip',(0,-.029,z-.016),(.985,.004,.028),steel)
    box('Brass line',(0,-.0315,z-.01),(.96,.001,.002),bronze)
for x in [-.466,.466]:box('Upright',(x,.235,1.116),(.025,.02,2.172),steel,.003)
# Focal marks are generic, unbranded design details.
def lens(x,h):
    for z,r,w,m in [(.009,.052,.018,rubber),(.023,.054,.01,alu),(.033,.051,.01,steel),(h*.5,.055,h-.076,carbon),(h-.032,.057,.012,red),(h-.013,.059,.026,steel),(h+.001,.050,.002,glass)]:
        circle('Barrel',(x,0,z),r,w,m,n=32,bevel=.0007)
    for i in range(5):circle('Focus grip',(x,0,.047+.006*i),.057,.003,rubber,n=32)
    for i in range(13):
        a=(i-6)*.11
        box('Engraving',(x+.0551*sin(a),-.0551*cos(a),.087),(.001,.0005,.008 if i%3 else .014),paper,0,(0,0,a))
group=anchor('Optics',(3.314,1.15,1.111),-pi/2)
for i,h in enumerate([.187,.155,.205,.16,.215]):
    x=(i-2)*.18
    lens(x,h)
    label(['24','35','50','85','135'][i],(x,-.056,.112),.022)
group=anchor('Camera',(3.363,1.15,1.488),-pi/2)
box('Body',(0,0,.097),(.247,.125,.194),steel,.012)
box('Grip',(.104,-.056,.082),(.068,.066,.164),rubber,.014)
for i in range(7):box('Cooling',(-.099,-.063,.06+.011*i),(.028,.003,.003),rubber)
for sign in [-1,1]:
    box('Post',(sign*.073,0,.219),(.018,.028,.05),steel,.002)
    circle('Cage rail',(sign*.091,-.081,.018),.009,.202,alu,'Y')
box('Carry',(0,0,.25),(.204,.04,.023),rubber,.004)
for y,r,w,m in [(-.068,.077,.011,bronze),(-.093,.067,.04,carbon),(-.121,.069,.016,red),(-.146,.077,.034,steel),(-.164,.068,.003,rubber),(-.166,.054,.002,glass),(-.168,.038,.002,teal),(-.17,.033,.002,glass)]:
    circle('Prime',(-.014,y,.101),r,w,m,'Y',40,.0008)
# Tactile knurling, focus ticks and a matte-box rim.
for k in range(40):
    a=k*pi/20
    box('Gear',(-.014+.078*cos(a),-.146,.101+.078*sin(a)),(.003,.028,.005),rubber,0,(0,-a,0))
    if k%2==0:box('Tick',(-.014+.071*cos(a),-.1636,.101+.071*sin(a)),(.004,.0006,.0015),ink,0,(0,-a,0))
for x in [-.089,.079]:
    circle('Knob',(x,-.013,.201),.016,.014,alu,n=16)
    circle('Control',(x,-.013,.209),.013,.003,rubber,n=16)
for j in range(4):box('Grip ridge',(.104,-.089,.05+.021*j),(.048,.004,.005),carbon,.001)
label('REC',(.103,-.092,.14),.011,paper)
circle('Record',(.103,-.091,.124),.006,.003,red,'Y',16)
for x in [-.31,.31]:
    box('Battery',(x,.007,.074),(.128,.089,.148),carbon,.007)
    for j in range(5):box('Rib',(x,-.04,.031+j*.021),(.107,.006,.008),steel)
    box('Tag',(x,-.044,.126),(.072,.002,.011),amber)
for i,z in enumerate([.325,.746,1.896]):
    group=anchor('Transport'+str(i),(3.33,1.15,z),-pi/2)
    for x in [-.231,.231]:
        box('Case',(x,0,.101),(.403,.212,.202),carbon,.014)
        for a in (-.163,-.117,.117,.163):
            box('Reinforcement',(x+a,0,.104),(.018,.221,.208),steel,.004)
        box('Seam',(x,0,.126),(.409,.217,.008),rubber)
        for a in (-.134,.134):box('Catch',(x+a,-.114,.126),(.034,.009,.042),alu,.003)
        box('Handle',(x,-.123,.147),(.121,.028,.015),rubber,.004)
        label(['POWER','AUDIO','LIGHT'][i],(x,-.107,.081),.029,paper)
        box('Tape',(x,-.107,.049),(.066,.001,.008),red)
# Original dimensional diagrams of the editor's workflow on the approved rails.
for i in range(3):
    group=anchor('Study'+str(i),(3.131,3.84-.68*i,1.946),-pi/2)
    box('Spring',(0,-.003,.002),(.225,.012,.005),steel)
    box('Stock',(0,0,-.328),(.549,.004,.656),paper if i!=1 else carbon)
    color=steel if i!=1 else paper
    label(['01   /   CHOOSE TAKES','02   /   TRIM  19 FRAMES','03   /   COLOR PASS'][i],(0,-.003,-.065),.039,color)
    def block(x,z,w,h,m,d=0):
        box('Ink',(x,-.003-d*.001,z),(w,.0008,h),m)
    block(0,-.115,.464,.004,color)
    if i==0:
        for j in range(6):
            x=(j%2-.5)*.239;z=-.222-(j//2)*.139
            block(x,z,.217,.121,[teal,steel,amber,steel,teal,red][j])
            block(x,z-.033,.217,.055,carbon,1)
            block(x-.039+.011*j,z,.042,.092,paper,2)
            block(x-.024+.011*j,z-.002,.014,.088,oak,3)
    elif i==1:
        for j in range(5):
            z=-.197-j*.068
            block(0,z,.47,.002,ink)
            block(-.15+j*.062,z,.132,.049,[amber,teal,red,teal,bronze][j])
        block(.024,-.342,.006,.362,paper,1)
        block(.024,-.162,.03,.023,paper,1)
    else:
        for j,m in enumerate([red,amber,bronze,oak,teal,steel]):
            block(-.19+j*.076,-.30,.075,.278,m)
        for j,m in enumerate([rubber,steel,suede,alu,ink]):block(-.184+j*.092,-.508,.09,.071,m)
    label(['A   /   B   /   C','IN                 OUT','DARK          LIGHT'][i],(0,-.003,-.600),.024,color)
def select(obs):
    b.ops.object.select_all(action='DESELECT')
    for o in obs:o.select_set(True)
    b.context.view_layer.objects.active=obs[0]
b.context.view_layer.update()
select([o for o in s.objects if o.type=='FONT'])
b.ops.object.convert(target='MESH')
b.ops.wm.save_as_mainfile(filepath=str(root/'assets-source/blender/Studio-1C-R.blend'))
select([o for o in s.objects if o.type=='MESH'])
b.ops.object.convert(target='MESH')
for o in s.objects:
    if o.type!='MESH':continue
    me=o.data
    while me.uv_layers:me.uv_layers.remove(me.uv_layers[0])
    uv=me.uv_layers.new()
    for f in me.polygons:
        a,c=sorted(range(3),key=lambda j:abs(f.normal[j]))[:2]
        for j in f.loop_indices:
            v=me.vertices[me.loops[j].vertex_index].co
            uv.data[j].uv=(v[a],v[c])
for g in list(base.children):
    obs=list(g.children)
    select(obs)
    b.ops.object.join()
    o=b.context.object
    o.data.transform(o.matrix_local)
    o.matrix_basis=Matrix.Identity(4)
    o.name=g.name+'_Body'
    o.data.name=o.name
    b.context.view_layer.update()
select([base,*base.children_recursive])
assert 'FINISHED' in b.ops.export_scene.gltf(filepath=str(out/'ROOM-06.glb'),export_format='GLB',use_selection=True,export_yup=True)

