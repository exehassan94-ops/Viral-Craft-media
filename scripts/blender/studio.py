"""Phase 1C. Original editable parts, four independently loadable runtime groups."""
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
        mod.segments=3 if bevel>.006 else 2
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

desk=group=empty('ROOM-02_Desk',(0,0,0))
plan=[(1.25,3.82),(2.47,3.82),(2.55,3.74),(2.55,3.11),(3.115,3.11),(3.115,4.56),(1.25,4.56)]
for z,h,m in [(.706,.012,red),(.718,.022,carbon)]:
    loft('Worktop',[[(x,y,a) for x,y in plan] for a in (z,z+h)],m,.0025)
for x in (1.319,3.04):
    for z in (.025,.686):
        box('Rail',(x,4.19,z),(.048,.64,.04),steel,.004)
    for a in (-1,1):
        box('Pad',(x,4.19+a*.285,.005),(.057,.075,.01),rubber,.003)
        strut('Raked leg',(x+a*.021,4.19+a*.25,.042),(x+a*.021,4.19-a*.28,.67),.04,.036,steel,.003)
        circle('Axle',(x+a*.047,4.19,.34),.019,.014,red,'X')
box('Cable tray',(2.175,4.456,.663),(1.65,.105,.086),steel,.006)
for z in (.024,.687):box('Return rail',(2.829,3.19,z),(.47,.043,.038),steel,.003)
for a in (-1,1):
    box('Pad',(2.83+a*.188,3.19,.005),(.058,.066,.01),rubber,.002)
    strut('Return leg',(2.83+a*.19,3.19,.042),(2.83+a*.142,3.19,.68),.042,.043,steel)
box('Return spine',(3.04,3.55,.68),(.045,.78,.05),steel,.003)

chair=group=empty('ROOM-03_Chair',(2.08,3.5,0))
for z,r,h,m in [(.127,.068,.07,steel),(.203,.043,.119,rubber),(.277,.032,.084,steel),(.33,.023,.08,alu),(.37,.058,.06,steel)]:
    circle('Gas lift',(0,0,z),r,h,m)
for i in range(5):
    a=2*pi*i/5+.32
    x,y=cos(a),sin(a)
    strut('Spoke',(.04*x,.04*y,.141),(.322*x,.322*y,.086),.049,.031,steel,.007)
    circle('Swivel',(.313*x,.313*y,.073),.02,.046,steel)
    for side in (-1,1):
        pos=(.313*x+side*.014*y,.313*y-side*.014*x,.032)
        wheel=circle('Castor',pos,.032,.022,rubber,'X',20,.002)
        wheel.rotation_euler.z=a-pi/2
        hub=circle('Hub',pos,.017,.023,steel,'X',16)
        hub.rotation_euler.z=a-pi/2
box('Seat pan',(0,0,.392),(.443,.408,.045),rubber,.018)
box('Seat pad',(0,.011,.44),(.466,.48,.08),hide,.035)
box('Seat inset',(0,.022,.467),(.366,.445,.035),suede,.017)
profile=[(.41,-.18,.197,.048),(.48,-.204,.238,.052),(.61,-.216,.238,.053),(.8,-.259,.202,.049),
         (.963,-.282,.262,.051),(1.018,-.29,.26,.049),(1.127,-.306,.189,.045),(1.244,-.316,.163,.043),(1.266,-.316,.126,.036)]
oval('Shell',[(z,0,y,w,d) for z,y,w,d in profile],hide,.42,32)
oval('Centre bolster',[(z,0,y+d*.78,w*.69,.035) for z,y,w,d in profile[1:-1]],suede,.46)
box('Lumbar',(0,-.136,.613),(.33,.085,.14),hide,.041,(-.13,0,0))
box('Head cushion',(0,-.235,1.147),(.304,.1,.119),hide,.045,(.08,0,0))
for side in (-1,1):
    oval('Wing',[(z,side*w*.84,y+.037,w*.175,.064) for z,y,w,d in profile[1:-1]],hide,.72)
    pipe('Piping',[(side*w*.84,y+.101,z) for z,y,w,d in profile[1:-1]],.0023,red)
    pipe('Rear seam',[(side*w*.68,y-d-.0002,z) for z,y,w,d in profile[1:-1]],.0022,suede)
    box('Seat bolster',(side*.212,.017,.479),(.064,.418,.078),hide,.03)
    box('Arm base',(side*.224,0,.389),(.137,.123,.028),steel,.009)
    box('Arm post',(side*.278,0,.502),(.042,.07,.221),steel,.009)
    box('Arm slider',(side*.278,0,.61),(.034,.052,.093),carbon,.006)
    box('Arm pad',(side*.278,.04,.667),(.082,.246,.038),rubber,.016)
    box('Arm release',(side*.304,.04,.643),(.02,.049,.015),red,.004)
    circle('Recline',(side*.235,-.161,.465),.036,.032,steel,'X',24,.003)
    circle('Recline cap',(side*.252,-.161,.465),.023,.005,red,'X')
box('Rear support',(0,-.309,.836),(.105,.033,.35),carbon,.012,(.148,0,0))
box('Rear badge',(0,-.335,.97),(.057,.012,.012),red,.003)

laptop=group=empty('ROOM-04_Laptop',(2.08,4.017,.740))
for x in (-.15,.15):
    for y in (-.097,.097):circle('Foot',(x,y,.0008),.008,.0016,rubber,n=12)
box('Machined case',(0,0,.0077),(.356,.248,.0122),alu,.0042)
box('Trackpad rim',(0,-.067,.01385),(.154,.092,.0004),steel,.00015)
box('Trackpad',(0,-.067,.0141),(.1526,.0906,.0003),alu)
box('Keyboard well',(0,.05,.01383),(.282,.128,.0005),rubber)
rows=['1234567890-=','QWERTYUIOP[]','ASDFGHJKL;','ZXCVBNM,./']
def cap(x,y,w,h=.016,label=''):
    box('Key',(x,y,.01484),(w,h,.00155),key,.00062)
    if label:
        curve=b.data.curves.new('Legend','FONT')
        curve.body=label
        curve.align_x=curve.align_y='CENTER'
        curve.size=.0056
        curve.resolution_u=2
        curve.materials.append(ink)
        o=b.data.objects.new('Legend',curve)
        s.collection.objects.link(o)
        o.parent=group
        o.location=(x,y,.01568)
for j,row in enumerate(rows):
    y=.081-j*.019
    start=[-.108,-.101,-.097,-.089][j]
    for i,ch in enumerate(row):
        cap(start+.019*i,y,.016,label=ch)
    end=start+.019*(len(row)-1)
    for side,a in [(-1,-start),(1,end)]:
        w=.137-a-.011
        cap(side*(.137-w/2),y,w,label=(['~','tab','caps','shift'] if side<0 else ['del','\\','enter','shift'])[j])
for i in range(14):cap((i-6.5)*.0196,.100,.017,.012,'esc' if i==0 else ('F'+str(i) if i<13 else 'o'))
cap(-.008,.005,.104)
for i,ch in enumerate(['fn','ctrl','alt','cmd']):cap(-.129+i*.019,.005,.016,label=ch)
for i,ch in enumerate(['cmd','alt','<','','>']):cap(.055+i*.0185,.005,.0155,label=ch)
box('Arrow stem',(.1105,.005,.01568),(.001,.009,.0001),ink)
for side in (-1,1):
    for i in range(7):
        box('Vent',(side*(.147+i*.0031),.05,.01393),(.00135,.117,.00025),steel)
    for y in (.046,.077):
        box('USB',(side*.17795,y,.008),(.0003,.011,.004),rubber)
    circle('Barrel',(side*.13,.119,.0195),.0059,.081,steel,'X',20)
lid=group=empty('ROOM-04_Hinge',(0,.119,.0195),laptop)
lid.rotation_euler.x=-math.radians(14)
box('Display case',(0,0,.114),(.356,.005,.228),alu,.0022)
box('Bezel',(0,-.00255,.114),(.353,.0005,.225),rubber)
circle('Camera',(0,-.00288,.222),.0019,.00025,glass,'Y',12)
group=display=empty('ROOM-04_Panel',(0,0,0),lid)
screen=mesh('Display',[(-.172,-.0029,.013),(.172,-.0029,.013),(.172,-.0029,.215),(-.172,-.0029,.215)],[(0,1,2,3)],glass)

kit=group=empty('ROOM-05_Equipment',(0,0,0))
box('Stand foot',(2.08,4.447,.748),(.278,.175,.016),steel,.007)
box('Stand',(2.08,4.477,.98),(.049,.045,.46),steel,.008)
box('Display shell',(2.08,4.412,1.186),(.616,.036,.361),carbon,.009)
box('Monitor glass',(2.08,4.3935,1.19),(.601,.002,.338),glass,.0006)
box('Power switch',(2.348,4.392,1.014),(.014,.003,.003),alu)
for x in (1.59,2.57):
    box('Isolation foot',(x,4.366,.749),(.155,.17,.018),rubber,.006)
    box('Nearfield',(x,4.366,.89),(.175,.186,.264),carbon,.012)
    for z,r in [(.847,.067),(.961,.033)]:
        for i,(scale,m) in enumerate([(1,steel),(.915,rubber),(.77,bronze if r>.04 else hide),(.38,rubber)]):
            circle('Driver',(x,4.272-i*.002,z),r*scale,.004,m,'Y',40,.0007)
    box('Speaker badge',(x,4.272,.768),(.025,.003,.004),alu)
    sign=1 if x<2 else -1
    pipe('Signal',[(x,4.453,.818),(x,4.5,.803),(x,4.52,.76),(x+.035*sign,4.529,.744),
                   (x+.22*sign,4.537,.744),(x+.24*sign,4.555,.744),(x+.24*sign,4.571,.734),
                   (x+.24*sign,4.572,.674),(x+.24*sign,4.548,.66),(x+.24*sign,4.5,.66)],.003,rubber)
box('Mouse mat',(2.425,4.014,.7415),(.266,.315,.003),rubber,.001)
oval('Mouse',[(.743,2.415,4.01,.032,.054),(.75,2.415,4.01,.042,.062),(.77,2.415,4.01,.038,.059),
    (.783,2.415,3.997,.032,.043),(.793,2.415,3.99,.014,.016)],carbon,.78)
circle('Scroll wheel',(2.415,4.039,.779),.011,.009,alu,'X',20,.001)
box('Mouse split',(2.415,4.055,.773),(.0015,.032,.002),rubber,0,(-.35,0,0))
# A braided lead exits the laptop's left port and follows the back edge.
box('Plug',(1.893,4.094,.748),(.019,.01,.006),steel,.001)
pipe('Lead',[(1.884,4.094,.748),(1.841,4.094,.745),(1.813,4.104,.743),(1.801,4.137,.743),
    (1.801,4.357,.743),(1.818,4.405,.743),(1.877,4.44,.743),(1.932,4.45,.744),(1.961,4.45,.762),(2.066,4.45,.795)],.0023,rubber)

# Headphones hang on a turned stand on the short return.
stand=group=empty('ROOM-05_Headphones',(2.852,3.467,.74),kit)
stand.rotation_euler.z=-.73
circle('Base',(0,0,.006),.09,.012,steel,bevel=.002)
circle('Stem',(0,0,.138),.009,.256,alu)
box('Rest',(0,0,.26),(.065,.066,.013),steel,.005)
for radius,w,m in [(.102,.039,steel),(.094,.043,hide)]:
    rings=[]
    for i in range(29):
        a=pi*i/28
        rings.append([((radius+d)*cos(a),y,.18+(radius+d)*sin(a)) for d,y in [(-.006,-w/2),(.006,-w/2),(.006,w/2),(-.006,w/2)]])
    loft('Band',rings,m,.002)
for side in (-1,1):
    box('Slider',(.1*side,0,.155),(.016,.028,.066),steel,.003)
    for x,r,w,m in [(.075,.047,.004,rubber),(.085,.055,.022,carbon),(.098,.045,.006,alu),(.102,.041,.005,steel),(.106,.019,.005,red)]:
        o=circle('Cup',(side*x,0,.109),r,w,m,'X',32,min(.002,w*.3))
        o.scale.x=1.15
    # Rounded ear seal with an open centre.
    verts=[]; faces=[]
    for j in range(32):
        a=2*pi*j/32
        for k in range(10):
            t=2*pi*k/10
            radius=.041+.012*cos(t)
            verts.append((side*(.060+.015*sin(t)),radius*cos(a),.109+1.15*radius*sin(a)))
            i=j*10+k
            l=j*10+(k+1)%10
            faces.append((i,l,(l+10)%320,(i+10)%320))
    mesh('Ear seal',verts,faces,hide,smooth=True)
    for a in (-1,1):
        strut('Yoke',(.103*side,0,.161),(.103*side,.047*a,.113),.008,.009,steel)

def select(obs):
    b.ops.object.select_all(action='DESELECT')
    for o in obs:o.select_set(True)
    b.context.view_layer.objects.active=obs[0]
b.context.view_layer.update()
select([desk,chair,laptop,kit])
b.ops.wm.save_as_mainfile(filepath=str(root/'assets-source/blender/Studio.blend'))
# Apply fillets before UV projection. Preserve the isolated panel and lid pivot.
parts=[o for o in s.objects if o.type in ('MESH','FONT')]
select(parts)
b.ops.object.convert(target='MESH')
for o in s.objects:
    if o.type!='MESH':continue
    data=o.data
    uv=data.uv_layers.new()
    if o==screen:
        for i,xy in enumerate([(0,0),(1,0),(1,1),(0,1)]):uv.data[i].uv=xy
    else:
        for p in data.polygons:
            u,v=sorted(range(3),key=lambda j:abs(p.normal[j]))[:2]
            for i in p.loop_indices:
                pt=data.vertices[data.loops[i].vertex_index].co
                uv.data[i].uv=(pt[u],pt[v])
for parent in (desk,chair,laptop,lid,display,kit,stand):
    for material in b.data.materials:
        obs=[o for o in parent.children if o.type=='MESH' and o.data.materials[0]==material]
        if not obs:continue
        select(obs)
        if len(obs)>1:b.ops.object.join()
        o=b.context.object
        o.data.transform(o.matrix_local)
        o.matrix_basis=Matrix.Identity(4)
        o.name=parent.name+'_'+material.name.split('_')[-1]
        o.data.name=o.name
        b.context.view_layer.update()
for model in (desk,chair,laptop,kit):
    select([model,*model.children_recursive])
    path=root/'public/models'/(model.name[:7]+'.glb')
    assert 'FINISHED' in b.ops.export_scene.gltf(filepath=str(path),export_format='GLB',use_selection=True,export_yup=True)
    print(path,path.stat().st_size,flush=True)
