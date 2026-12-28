"""Unrigged portrait asset. Run in Blender with the local owner archive after --."""
import bpy as b, bmesh, sys, math, tempfile, zipfile, hashlib, random
from math import sin, cos, pi, exp
from mathutils import Vector, Matrix
from pathlib import Path
root=Path.cwd()
archive=Path(sys.argv[sys.argv.index('--')+1])
assert hashlib.sha256(archive.read_bytes()).hexdigest()=='a549bc873602f0f9d0f8ca6f1b6bbd310acf98c7418a1bafec470aeee9aaf6ce'
b.ops.wm.read_factory_settings(use_empty=True)
b.context.preferences.filepaths.save_version=0
s=b.context.scene
s.unit_settings.system='METRIC'
rng=random.Random(87)
def material(name,color,rough=.55,metal=0,spec=.3):
    m=b.data.materials.new('CHAR-01_'+name)
    m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    for k,v in [('Base Color',(*color,1)),('Roughness',rough),('Metallic',metal),('Specular IOR Level',spec)]:
        p.inputs[k].default_value=v
    m.diffuse_color=(*color,1)
    return m
skin=material('Skin',(.545,.248,.154),.61)
portrait=material('Portrait',(.54,.25,.15),.64,0,.16)
hair=material('Ebony',(.004,.0035,.0045),.54,0,.145)
strand=material('Curl',(.011,.009,.012),.52,0,.17)
shell=material('Graphite',(.024,.025,.029),.36,.43)
pad=material('Leather',(.011,.010,.012),.55)
fabric=material('Poplin',(.016,.015,.018),.79,0,.21)
seam=material('Stitch',(.039,.036,.038),.74)
pants=material('Twill',(.041,.045,.052),.85)
shoe=material('Nubuck',(.019,.021,.025),.62)
sole=material('Sole',(.156,.145,.127),.72)
def create(label,verts,faces,m,smooth=True):
    data=b.data.meshes.new(label)
    data.from_pydata([Vector(v)*.001 for v in verts],[],faces)
    bm=bmesh.new()
    bm.from_mesh(data)
    assert all(e.is_manifold for e in bm.edges),label
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(data)
    bm.free()
    data.update()
    data.materials.append(m)
    for p in data.polygons:p.use_smooth=smooth and len(p.vertices)<=4
    o=b.data.objects.new(label,data)
    s.collection.objects.link(o)
    return o
def loft(label,rings,m,smooth=True):
    n=len(rings[0])
    k=n*(len(rings)-1)
    faces=[tuple(range(n)),tuple(range(k,k+n))]
    for j in range(0,k,n):
        faces.extend((j+i,j+(i+1)%n,j+(i+1)%n+n,j+i+n) for i in range(n))
    return create(label,[p for r in rings for p in r],faces,m,smooth)
def power(x,p):return math.copysign(abs(x)**p,x)
def form(name,levels,m,p=.92,n=24,wrinkle=0):
    rows=[]
    for j,(z,x,y,w,d) in enumerate(levels):
        row=[]
        for i in range(n):
            a=2*pi*i/n
            r=wrinkle*(cos(a*8+j*.32)+.47*sin(a*13-j*.35))
            row.append((x+(w+r)*power(sin(a),p),y-(d+r)*power(cos(a),p),z))
        rows.append(row)
    return loft(name,rows,m)
def tube(name,pts,radii,m,n=8,flat=1,up=(0,1,0)):
    pts=list(map(Vector,pts))
    up=Vector(up)
    rows=[]
    for j,pt in enumerate(pts):
        tangent=(pts[min(j+1,len(pts)-1)]-pts[max(0,j-1)]).normalized()
        if abs(up.dot(tangent))>.999:up=tangent.orthogonal()
        side=tangent.cross(up).normalized()
        up=side.cross(tangent).normalized()
        r=radii[j] if isinstance(radii,list) else radii
        rows.append([pt+r*(cos(2*pi*i/n)*side+flat*sin(2*pi*i/n)*up) for i in range(n)])
    return loft(name,rows,m)
def select(obs):
    b.ops.object.select_all(action='DESELECT')
    for o in obs:o.select_set(True)
    b.context.view_layer.objects.active=obs[0]

# Horizontal anatomical cross sections: image row, half width, front and back in mm.
profile=[(712,11,54,-29),(700,29,76,8),(686,40,91,28),(660,51,94,52),
 (625,61,92,70),(590,67,92,81),(550,70,92,90),(510,72,90,97),(460,72,89,101),
 (420,71,88,104),(393,71,87,105),(360,72,90,105),(334,73,94,104),(286,73,93,101),
 (240,71,91,98),(200,67,87,93),(163,62,79,87),(112,51,61,71),(82,37,43,53),(57,12,10,24)]
def interp(t):
    for a,c in zip(profile,profile[1:]):
        if c[0]<=t<=a[0]:
            v=(t-a[0])/(c[0]-a[0])
            j=profile.index(a)
            before=profile[max(0,j-1)]
            after=profile[min(len(profile)-1,j+2)]
            dt=c[0]-a[0]
            return [a[k]+v*v*(3-2*v)*(c[k]-a[k])+
                    v*(1-v)**2*dt*(c[k]-before[k])/(c[0]-before[0])+
                    v*v*(v-1)*dt*(after[k]-a[k])/(after[0]-a[0]) for k in (1,2,3)]
def gauss(x,y,rx,ry):return exp(-((x/rx)**2+(y/ry)**2))
def relief(x,t):
    u=abs(x)
    v=11*gauss(x,t-407,11,79)+15*gauss(x,t-458,14,49)+4*gauss(x,t-465,9,20)
    v+=11*gauss(u-13,t-478,6,26)-4*gauss(u-8,t-482,3,10)
    v+=3*gauss(x,t-491,4,16)-2*gauss(x,t-512,3,16)
    v+=5*gauss(u-38,t-456,24,65)-6*gauss(u-32,t-386,20,39)
    v+=4*gauss(u-32,t-399,12,20)+2*gauss(u-32,t-341,20,24)
    v+=4*gauss(x,t-549,21,19)+5*gauss(x,t-575,18,17)-1.5*gauss(x,t-558,21,5)
    v-=2*gauss(u-22,t-565,5,16)+2*gauss(x,t-608,20,12)
    return v
rows=[];mask=[];source=[]
N=144
ts=list(range(712,56,-4))+[57]
for t in ts:
    w,f,rear=interp(t)
    row=[]
    for j in range(N):
        a=2*pi*(j/N-.5)
        c=cos(a)
        x=w*sin(a)
        y=(rear-f)/2-(rear+f)/2*power(c,.70 if c>0 else 1)
        if c>0:y-=relief(x,t)*min(1,c*3)
        z=1595+(397-t)*.377
        row.append((x,y,z))
        # Slight centreline offset reflects the front reference's pose.
        px=614+max(0,360-t)*.037+x/.377
        source.append((px/1254,1-t/1254))
        fade=min(1,max(0,(c-.465)/.225),max(0,(t-215)/31),max(0,(676-t)/52))
        mask.append(fade*(1-.91*gauss(abs(x)-33,t-644,21,39)))
    rows.append(row)
head=loft('Face',rows,portrait)
data=head.data
atlas=data.uv_layers.new(name='HeadUV')
photo=data.uv_layers.new(name='Projection')
attr=data.color_attributes.new(name='Falloff',type='FLOAT_COLOR',domain='POINT')
for i,value in enumerate(mask):attr.data[i].color=(value,value,value,1)
for p in data.polygons:
    cut=any(i%N==0 for i in p.vertices) and any(i%N==N-1 for i in p.vertices)
    for li in p.loop_indices:
        i=data.loops[li].vertex_index
        j=i%N
        photo.data[li].uv=source[i]
        if len(p.vertices)>4:
            a=2*pi*j/N
            uv=(.25+.017*cos(a),(.022 if i<N else .978)+.016*sin(a))
        else:
            # Allocate most texels to the face.
            u=(1 if cut and j==0 else j/N)-.5
            uv=(.5+(.94*u+.18*sin(2*pi*u)/pi),.045+.91*(i//N)/(len(ts)-1))
        atlas.data[li].uv=uv
data.uv_layers.active_index=0
atlas.active_render=True
select([head])
def bake():
    nt=portrait.node_tree
    nodes=nt.nodes
    def node(t):return nodes.new('ShaderNode'+t)
    def link(a,z):nt.links.new(a,z)
    uv=node('UVMap');uv.uv_map='Projection'
    fade=node('VertexColor');fade.layer_name='Falloff'
    sampler=node('TexImage')
    blend=node('MixRGB')
    blend.inputs[1].default_value=(.545,.248,.154,1)
    link(uv.outputs[0],sampler.inputs[0])
    tint=node('MixRGB')
    tint.blend_type='MULTIPLY'
    tint.inputs[0].default_value=1
    tint.inputs[2].default_value=(.78,.655,.595,1)
    link(sampler.outputs[0],tint.inputs[1])
    link(tint.outputs[0],blend.inputs[2])
    link(fade.outputs[0],blend.inputs[0])
    em=node('Emission')
    link(blend.outputs[0],em.inputs[0])
    out=nodes.get('Material Output')
    link(em.outputs[0],out.inputs[0])
    target=node('TexImage')
    target.image=b.data.images.new('CHAR-01_Face',1536,1024,alpha=False)
    nodes.active=target
    s.render.engine='CYCLES';s.cycles.samples=1
    with tempfile.TemporaryDirectory() as temp:
        path=Path(temp)/'front.jpg'
        with zipfile.ZipFile(archive) as z:path.write_bytes(z.read(z.namelist()[0]))
        sampler.image=b.data.images.load(str(path))
        assert tuple(sampler.image.size)==(1254,1254)
        assert 'FINISHED' in b.ops.object.bake(type='EMIT',margin=4,uv_layer='HeadUV')
        b.data.images.remove(sampler.image)
    for n in [uv,fade,sampler,blend,em,tint]:nodes.remove(n)
    bsdf=nodes.get('Principled BSDF')
    link(bsdf.outputs[0],out.inputs[0])
    link(target.outputs[0],bsdf.inputs['Base Color'])
    target.location=(-460,280)
    target.image.pack()
    data.uv_layers.remove(photo)
    data.color_attributes.remove(attr)
bake()
form('Neck',[(1310,0,-6,62,94),(1341,0,-9,64,93),(1375,0,-6,63,86),
    (1410,0,0,59,70),(1440,0,2,55,56),(1470,0,3,53,55),(1493,0,3,52,56),
    (1518,0,2,50,51),(1540,0,0,45,49)],skin,n=40)

# Scalp follows the temples and drops behind the cups to the nape.
def cap(a,v):
    f=cos(a)
    end=1.76-.65*f-.06*f*f+.024*sin(4*a)
    t=v*end
    return Vector((88*sin(t)*sin(a),9-113*sin(t)*cos(a),1603+117*cos(t)))
scalp=[[cap(2*pi*i/64,j/20) for i in range(64)] for j in range(1,21)]
# Turn the open perimeter inward before closing, keeping the underside within the cranium.
scalp.append([Vector((p.x*.71,p.y*.70,1600+(p.z-1600)*.83)) for p in scalp[-1]])
scalp.append([Vector((p.x*.65,p.y*.65,1600)) for p in scalp[-1]])
loft('Scalp',scalp,hair)
for i in range(67):
    a=2*pi*(i+rng.random()*.58)/67
    phase=rng.uniform(-1.6,1.6)
    span=rng.uniform(.78,1.024)
    width=rng.uniform(7,11)
    pts=[]
    for j in range(14):
        t=j/13
        theta=a+.12*sin(t*8+a*3+phase)+.32*(1-t)
        pt=cap(theta,.04+t*span)
        pt+=Vector((sin(theta),-cos(theta),.6))*(4*sin(11*t+3*a+phase)+1-9*t**6)
        pts.append(pt)
    tube('Waves',pts,[.45+width*abs(sin(pi*j/13))**.55 for j in range(14)],hair,8,.88)
    for k in range(2):
        delta=Vector((sin(a),-cos(a),.53))*(width+rng.uniform(-2,2))
        tube('Flyaway',[p+delta*abs(sin(pi*j/13))**.5 for j,p in enumerate(pts)],
            [.15+.65*abs(sin(pi*j/13)) for j in range(14)],strand if k else hair,4)
for i in range(36):
    a=(i-17.5)/17.5
    phase=.55*sin(10*a)+rng.uniform(-.24,.24)
    arch=57+6*cos(7*a)+rng.uniform(-4,4)
    width=rng.uniform(6,10)
    pts=[]
    for j in range(17):
        t=j/16
        x=74*a+17*sin(6*t+phase)*(1-.51*abs(a))+5*sin(t*4+a)
        y=-69+51*a*a-34*sin(pi*t*1.4)+48*t*t+4*sin(9*t+phase)
        z=1658-26*abs(a)**3+arch*sin(2.62*t)+7*sin(8*t+phase)+4*cos(6*a)
        pts.append(Vector((x,y,z)))
    tube('Forelock',pts,[.5+width*sin(pi*j/16)**.55 for j in range(17)],hair,9,.95)
    for k in range(4):
        offset=Vector((rng.uniform(-9,9),-width+rng.uniform(-3,3),rng.uniform(0,10)))
        tube('Filament',[p+offset*sin(pi*j/16)**.5 for j,p in enumerate(pts)],
             [.12+.62*sin(pi*j/16) for j in range(17)],strand if k%2 else hair,4)

for side in (-1,1):
    # Tapered, inward-turning roots follow the forehead and temples.
    for j in range(40):
        a=side*(.055+j*.037)
        offset=Vector((sin(a),-cos(a),.15))
        pts=[]
        for k in range(10):
            t=k/9
            p=cap(a+side*(.12*t+.061*sin(6*t+a+j*.28)),1.04+.036*sin(j*1.52)-.34*t)
            pts.append(p+offset*(-9+15*sin(pi*t)+.7*sin(9*j)))
        tube('Roots',pts,[.35,1.6,2.6,3.7,4.3,4.5,3.8,2.8,2,.5],hair,6)
    for i in range(25):
        a=.54+.041*i
        start=rng.uniform(.91,1.035)
        lock=[]
        for j in range(12):
            t=j/11
            theta=side*(a+.34*t+.068*sin(8*t+2*a))
            outward=Vector((sin(theta),-cos(theta),.12))
            lock.append(cap(theta,start-.48*t)+outward*(-11+18*sin(pi*t)+2*sin(10*t+i*.3)))
        tube('Temple',lock,[.36+5*sin(pi*j/11)**.72 for j in range(12)],hair if i%5 else strand,6)
# Separate wearable headphones. The approved desktop pair is unchanged.
for side in [-1,1]:
    for start,end,ry,rz,m in [(65,83,39,46,pad),(82,97,39,46,shell),(96,104,37,43,pad),(103,108,35,41,shell)]:
        loft('Ear cup',[[(side*x,1+ry*k*cos(2*pi*i/40),1566+rz*k*sin(2*pi*i/40)) for i in range(40)]
            for x,k in [(start,.87),(start+1,.96),((start+end)/2,1),(end-1,.96),(end,.87)]],m)
    tube('Slider',[(side*101,0,1579),(side*101,0,1605),(side*97,1,1627)],6,shell,12,1.65)
for r,m in [(100,shell),(96,pad)]:
    tube('Headband',[(r*cos(pi*j/40),2,1600+(r+20)*sin(pi*j/40)) for j in range(41)],3.6,m,12,3.4)

# Tailored shirt in relaxed A pose. Split upper neckline exposes the throat.
shirt=[(802,188,129),(815,189,128),(865,184,128),(916,176,117),(978,165,110),
       (993,168,112),(1010,164,107),(1062,160,108),(1130,168,114),(1187,182,118),
       (1245,196,123),(1297,210,118),(1348,217,105),(1378,205,94),(1400,155,84),
       (1423,97,69),(1434,62,58)]
rows=[]
for j,(z,w,d) in enumerate(shirt):
    ring=[]
    for i in range(64):
        a=2*pi*i/64
        r=(1.6*sin(13*a+j*.2)+1.2*sin(21*a-j*.49))*(.35 if j>11 else 1)
        ring.append(((w+r)*power(sin(a),.87),-(d+r)*power(cos(a),.87),
                     z+4*sin(3*a+j*.4)-min(1,max(0,(z-1297)/130))*92*max(0,1-abs(sin(a))*1.7)**1.6*max(0,cos(a))))
    rows.append(ring)
loft('Shirt',rows,fabric)

for side in [-1,1]:
    # Folded collar and lapel with an inset seam.
    inner=[(0,-119,1307),(24,-113,1349),(40,-101,1388),(54,-62,1427),(63,1,1441),(50,48,1440),(0,65,1440)]
    outer=[(18,-118,1304),(54,-111,1340),(74,-112,1370),(103,-108,1376),(114,-27,1404),(77,68,1408),(0,87,1412)]
    collar=[]
    for a,c in zip(inner,outer):
        x,y,z=a;X,Y,Z=c
        collar.append([(side*x,y,z),(side*X,Y,Z),(side*X,Y+2,Z-3),(side*x,y+2,z-3)])
    loft('Collar',collar,fabric)
    loft('Facing',[[(side*x,y,z),(side*(x+14),y+2,z),(side*(x+25),y+34,z),(side*x,y+31,z)]
                   for x,y,z in [(0,-116,1304),(25,-109,1341),(48,-107,1371),(64,-93,1387)]],fabric)
    tube('Topstitch',[(side*x,y-.5,z) for x,y,z in outer],.72,seam,6)
for dx in (-10,10):
    tube('Placket seam',[(dx,-d-2,z) for z,w,d in shirt[:12]],.76,seam,6)
for z,d in [(864,129),(949,116),(1034,110),(1119,114),(1204,121),(1289,119)]:
    tube('Shirt button',[(0,-d+5,z),(0,-d-2,z),(0,-d-4,z)],[4,5,4.7],shell,16,1,(0,0,1))
    for x in (-1.5,1.5):
        tube('Thread',[(x,-d-4,z-1.4),(x,-d-4,z+1.4)],.53,seam,6)
form('Trouser seat',[(779,0,4,157,91),(812,0,9,174,111),(858,0,5,175,110),(902,0,0,163,104)],pants,n=36)
for side in [-1,1]:
    def limb(name,levels,m,p=.91,n=24,wrinkle=0):
        return form(name,[(z,side*x,y,w,d) for z,x,y,w,d in levels],m,p,n,wrinkle)
    limb('Sleeve',[(785,345,-38,39,42),(810,342,-34,43,46),(832,339,-30,50,50),
        (843,337,-27,47,48),(859,334,-24,51,52),(917,320,-13,54,56),(977,302,1,56,59),
        (1010,293,8,56,57),(1030,288,11,58,63),(1050,282,12,54,58),(1072,276,9,61,64),
        (1104,266,6,62,67),(1190,242,0,67,76),(1260,222,0,67,83),(1314,205,0,65,82),
        (1353,197,0,48,63),(1371,190,0,29,42),(1378,186,0,11,16)],fabric,.95,32,2)
    limb('Cuff',[(754,352,-44,37,41),(758,352,-44,38,42),(806,344,-36,43,46),(809,344,-36,43,46)],fabric)
    tube('Cuff button',[(side*388,-42,774),(side*392,-42,774)],5,shell,12)
    limb('Palm',[(665,368,-57,17,34),(678,368,-56,22,43),(710,364,-51,24,46),
         (741,359,-45,25,34),(760,352,-42,29,32),(790,347,-39,30,33)],skin)
    for k,length in enumerate([75,83,78,61]):
        y=-88+21*k
        r=[10.2,10.4,9.8,8.7][k]
        limb('Finger'+str(k),[(678-length*t,368+5*t-13*t*t,y+(k-1.5)*3*t,r*v,r*v)
            for t,v in [(0,.97),(.18,1),(.42,.86),(.5,.92),(.58,.85),(.73,.8),(.8,.81),(.93,.73),(1,.38)]],skin,n=12)
    tube('Thumb',[(side*360,-76,722),(side*355,-94,709),(side*346,-109,691),
         (side*339,-114,670),(side*337,-111,663)],[16,15,13,11,6],skin,14)
    leg=[(90,111,2,62,69),(102,110,0,65,72),(119,111,-2,67,74),(132,110,2,63,65),
         (151,109,3,66,68),(205,108,4,61,65),(292,105,9,66,75),(369,104,7,69,78),
         (418,103,2,65,75),(442,102,-3,68,78),(467,101,-7,70,80),(493,100,-6,69,81),
         (541,98,-4,72,83),(645,94,0,77,91),(747,89,4,85,99),(797,85,5,87,102),(853,82,4,86,104)]
    limb('Trouser leg',leg,pants,.91,32,1.7)
    tube('Outseam',[(side*(x+w+1),y,z) for z,x,y,w,d in leg],1.1,seam,6)
    limb('Outsole',[(0,111,-58,54,130),(4,111,-58,58,134),(21,111,-58,59,134),(27,111,-58,57,131)],sole,.64,32)
    limb('Trainer',[(23,111,-58,57,132),(43,111,-58,56,129),(57,111,-51,55,121),
          (67,111,-34,53,103),(88,111,-14,52,80),(108,111,0,51,66),(121,111,3,48,62)],shoe,.72)
    for j in range(5):
        y=-133+j*14;z=63+j*7
        tube('Lace',[(side*111+x,y,z+5*(1-abs(x)/33)) for x in (-33,0,33)],2.3,seam,6)

# Keep the authoring mesh split into named anatomical and tailoring components.
for o in s.objects:
    if o==head:continue
    mesh=o.data
    uv=mesh.uv_layers.new()
    for p in mesh.polygons:
        u,v=sorted(range(3),key=lambda i:abs(p.normal[i]))[:2]
        for li in p.loop_indices:
            pt=mesh.vertices[mesh.loops[li].vertex_index].co
            uv.data[li].uv=(pt[u],pt[v])
select([head])
assert len(b.data.images)==1, list(b.data.images)
b.ops.wm.save_as_mainfile(filepath=str(root/'assets-source/blender/CHAR-01.blend'))
for m in list(b.data.materials):
    obs=[o for o in s.objects if o.data.materials[0]==m]
    if not obs:continue
    select(obs)
    if len(obs)>1:b.ops.object.join()
    b.context.object.name=m.name
    b.context.object.data.name=m.name
# Split normals at tight bends on the runtime copy only.
for o in list(s.objects):
    if o.data.materials[0] not in (hair,strand):continue
    select([o])
    tri=o.modifiers.new('Curve tessellation','TRIANGULATE')
    b.ops.object.modifier_apply(modifier=tri.name)
    mesh=o.data
    for attempt in range(8):
        normals=[i.vector.copy() for i in mesh.corner_normals]
        split=[p for p in mesh.polygons if any(normals[i].dot(p.normal)<.10 for i in p.loop_indices)]
        if not split:break
        for p in split:p.use_smooth=False
        mesh.update()
path=root/'public/models/CHAR-01.glb'
assert 'FINISHED' in b.ops.export_scene.gltf(filepath=str(path),export_format='GLB',export_image_format='JPEG',export_jpeg_quality=93)
print(path,path.stat().st_size)
