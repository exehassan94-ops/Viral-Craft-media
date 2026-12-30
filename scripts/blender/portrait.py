"""CHAR-01R. Independent, unrigged likeness. All lengths below in mm."""
import numpy as np
# Shared construction utilities from the first modeling pass.
import bpy as b, bmesh, sys, math, tempfile, zipfile, hashlib, random
from math import sin, cos, pi, exp
from mathutils import Vector, Matrix
from pathlib import Path
root=Path.cwd()
archive=Path(sys.argv[sys.argv.index('--')+1]).resolve()
if archive.suffix.lower()!='.blend':
    assert hashlib.sha256(archive.read_bytes()).hexdigest()=='a549bc873602f0f9d0f8ca6f1b6bbd310acf98c7418a1bafec470aeee9aaf6ce'
b.ops.wm.read_factory_settings(use_empty=True)
b.context.preferences.filepaths.save_version=0
s=b.context.scene
s.unit_settings.system='METRIC'
rng=random.Random(87)
def material(name,color,rough=.55,metal=0,spec=.3):
    m=b.data.materials.new('CHAR-01R_'+name)
    m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    for k,v in [('Base Color',(*color,1)),('Roughness',rough),('Metallic',metal),('Specular IOR Level',spec)]:
        p.inputs[k].default_value=v
    m.diffuse_color=(*color,1)
    return m
skin=material('Skin',(.49,.226,.142),.61)
portrait=material('Portrait',(.54,.25,.15),.64,0,.16)
hair=material('Ebony',(.004,.0035,.0045),.68,0,.065)
strand=material('Curl',(.011,.009,.012),.57,0,.115)
shell=material('Graphite',(.024,.025,.029),.36,.43)
pad=material('Leather',(.011,.010,.012),.55)
fabric=material('Poplin',(.009,.0085,.010),.79,0,.21)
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
profile=[(710,14,62,-36),(699,30,82,8),(681,42,94,28),(654,53,96,52),
 (624,62,94,70),(590,68,94,81),(550,70,95,90),(510,72,90,97),(460,72,89,101),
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
    # Orbital rim, lids, cheeks, bridge, alae, vermilion and chin
    u=abs(x)
    q=(u-32.6)/15
    e=t-397-3*q+(2 if x>0 else -1)
    lid=exp(-q**4)
    v=8*gauss(x,t-403,10,74)+13*gauss(x,t-451,14,48)+4*gauss(x,t-462,10,26)
    v+=10*gauss(u-13,t-477,6,25)-4*gauss(u-8,t-481,3,9)
    v+=4*gauss(x,t-487,4,15)-1.2*gauss(x,t-514,3,20)
    v+=5.7*gauss(u-39,t-459,22,60)-7*gauss(u-32,t-387,21,43)
    v+=6.5*gauss(u-32,e,13,25)+3.5*gauss(u-32,t-342,21,23)
    v+=lid*(1.2*exp(-((e+11-10*q*q)/5)**2)-.95*exp(-((e+22-11*q*q)/4)**2)+.7*exp(-((e-13+9*q*q)/5)**2))
    lip=t-558-7*(u/23)**2
    v+=3.4*gauss(x,lip+9,21,17)+4.6*gauss(x,lip-16,18,16)-1.45*gauss(x,lip,21,4)
    v-=2*gauss(u-23,t-566,6,15)+2.5*gauss(x,t-607,21,17)
    v+=2.4*gauss(x,t-657,20,34)
    return v

rows=[];mask=[];source=[]
N=208
ts=list(range(710,56,-3))+[57]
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
        fade=min(1,max(0,(c-.40)/.26),max(0,(t-215)/31),max(0,(684-t)/35))
        mask.append(fade*(1-.44*gauss(abs(x)-33,t-644,21,39)))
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
            # Route the jaw under the ear away from the white portrait backdrop.
            uv=(.5+(.94*u+.18*sin(2*pi*u)/pi),.045+.91*(i//N)/(len(ts)-1))
        atlas.data[li].uv=uv
data.uv_layers.active_index=0
atlas.active_render=True
select([head])
def bake():
    nt=portrait.node_tree
    nodes=nt.nodes
    if archive.suffix.lower()=='.blend':
        with b.data.libraries.load(str(archive),link=False) as (src,dst):
            dst.images=['CHAR-01R_Face']
        baked=nodes.new('ShaderNodeTexImage')
        baked.image=dst.images[0]
        assert baked.image.packed_file and tuple(baked.image.size)==(2048,1536)
        nt.links.new(baked.outputs[0],nodes.get('Principled BSDF').inputs['Base Color'])
        data.uv_layers.remove(photo)
        data.color_attributes.remove(attr)
        return
    def node(t):return nodes.new('ShaderNode'+t)
    def link(a,z):nt.links.new(a,z)
    uv=node('UVMap');uv.uv_map='Projection'
    fade=node('VertexColor');fade.layer_name='Falloff'
    sampler=node('TexImage')
    blend=node('MixRGB')
    blend.inputs[1].default_value=(.49,.226,.142,1)
    link(uv.outputs[0],sampler.inputs[0])
    tint=node('MixRGB')
    tint.blend_type='MULTIPLY'
    tint.inputs[0].default_value=1
    tint.inputs[2].default_value=(.723,.616,.575,1)
    link(sampler.outputs[0],tint.inputs[1])
    link(tint.outputs[0],blend.inputs[2])
    link(fade.outputs[0],blend.inputs[0])
    em=node('Emission')
    link(blend.outputs[0],em.inputs[0])
    out=nodes.get('Material Output')
    link(em.outputs[0],out.inputs[0])
    target=node('TexImage')
    target.image=b.data.images.new('CHAR-01R_Face',2048,1536,alpha=False)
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
# Mask projection spill near the silhouette, using atlas coordinates in the
# final surface material. Preserve the mouth, brow, eye and cheek pixels.
def edge_mask():
    im=next(n.image for n in portrait.node_tree.nodes if n.type=='TEX_IMAGE')
    w,h=im.size
    a=np.empty(w*h*4,dtype='f')
    im.pixels.foreach_get(a)
    rgb=a.reshape(h,w,4)[:,:,:3]
    v,u=np.ogrid[:h,:w]
    y=710-653*(v/h-.045)/.91
    x=np.abs(u/w-.5)
    border=.184-.057*np.clip((y-560)/85,0,1)
    edge=np.clip((x-border)/.049,0,1)*np.clip((y-515)/60,0,1)
    # Dark root tone behind the headphone band under the swept hair.
    crown=np.clip((164+217*np.clip((x-.207)/.068,0,1)-y)/20,0,1)
    temple=np.clip((x-.112)/.062,0,1)*np.clip((321-y)/52,0,1)
    fade=np.maximum(np.maximum(edge,crown),temple)[:,:,None]
    # This packed byte image stores sRGB values.
    base=np.where((crown>.01)[:,:,None],np.array([.061,.056,.056]),np.array([.729,.513,.412]))
    rgb[:]=rgb*(1-fade)+base*fade
    im.pixels.foreach_set(a)
    im.update()
    im.pack()
edge_mask()


def dense(levels,n=4):
    arr=np.array(levels,float)
    result=[]
    for i,(a,c) in enumerate(zip(arr,arr[1:])):
        m=(c-arr[max(i-1,0)])*.5
        k=(arr[min(i+2,len(arr)-1)]-a)*.5
        for j in range(n):
            t=j/n
            result.append(a+(c-a)*(3-2*t)*t*t+m*t*(1-t)**2-k*t*t*(1-t))
    return result+[arr[-1]]
form('Throat',dense([(1300,0,-9,66,93),(1340,0,-17,65,94),(1370,0,-16,62,87),
    (1400,0,-12,61,74),(1430,0,2,57,63),(1471,0,7,54,59),
    (1503,0,6,50,54),(1530,0,6,46,51)]),skin,n=64)
# Swept wave field. Each fibre has independent root depth, taper and curl phase.
def crown(a,t,r=0,phase=0):
    front=max(0,cos(a))
    end=(1.015+.72*(1-front)**2+.25*(1-front)**5+.24*gauss(front-.46,0,.24,1) if front else 1.985-.62*cos(a))
    end+=.016*sin(8*a)+.009*sin(17*a)
    q=end*(1-t)
    u=a+(.33*t+.17*sin(8*t+.6*sin(5*a)+phase)*sin(pi*t))*(.5+front)
    swell=sin(pi*t)**.65
    wave=sin(12*t+7*a+phase)*3.1+2.7*cos(16*a+3*t)+1.9*sin(23*a-6*t)
    h=(r+wave)*swell+front**3*15*sin(min(1,t*2)*pi)**.8
    return Vector(((88+h)*sin(q)*sin(u),8-(116+h)*sin(q)*cos(u),
                  1602+(132+h)*cos(q)+front**3*(11*sin(pi*t)+5*sin(11*t)*swell)))
scalp=[[crown(2*pi*i/96,j/36,-7)-Vector((sin(2*pi*i/96),-cos(2*pi*i/96),.25))*12*exp(-j/3) for i in range(96)] for j in range(36)]
scalp.insert(0,[Vector((p.x*.76,p.y*.76,1598)) for p in scalp[0]])
loft('Hair base',scalp,hair)
def fibres(name,lines,m):
    verts=[];faces=[]
    for pts,r in lines:
        idx=len(verts)
        up=Vector((0,0,1))
        for j,p in enumerate(pts):
            d=(pts[min(len(pts)-1,j+1)]-pts[max(0,j-1)]).normalized()
            if abs(d.dot(up))>.996:up=d.orthogonal()
            side=d.cross(up).normalized()
            up=side.cross(d).normalized()
            w=r*(.12+.88*sin(pi*(j+.1)/(len(pts)-.8))**.55)
            k=len(verts)
            verts.extend([p+w*side,p+w*(-.5*side+.76*up),p+w*(-.5*side-.76*up)])
            if j:
                for i in range(3):
                    l=(i+1)%3
                    faces.append((k+i,k+l,k+l-3,k+i-3))
        faces.extend([(idx,idx+1,idx+2),(k,k+1,k+2)])
    create(name,verts,faces,m)
silk=material('Silk',(.026,.020,.018),.52,0,.18)
lines={hair:[],strand:[],silk:[]}
for i in range(238):
    a=(i+.25*rng.random())*2*pi/238-pi
    fg=max(0,cos(a))
    shift=rng.uniform(-.32,.32)
    size=rng.uniform(-1,6)
    for j in range(7+int(12*fg)):
        u=a+rng.gauss(0,.019)
        length=rng.uniform(.52,1)
        stray=j==2
        start=rng.uniform(-.027,.038)
        thick=rng.uniform(.09,.24) if j>0 else .97
        height=size+rng.uniform(-3,3)+(rng.uniform(3,10) if stray else 0)
        phase=shift+rng.gauss(0,.12)
        pts=[]
        for l in range(18):
            v=l/17
            t=max(.0001,min(.999,start+v*length))
            theta=u+.015*sin(12*v+phase*4)+.015*v*sin(15*v+i)
            inward=Vector((sin(theta),-cos(theta),.42))
            p=crown(theta,t,height,phase)
            p-=inward*(13*(1-v)**9+12*v**9)
            p.z-=max(0,-start*180)*(1-v)**6
            pts.append(p)
        m=hair if not j else rng.choices([hair,strand,silk],[.37,.54,.09])[0]
        lines[m].append((pts,thick))
# Front tufts rise from the hairline, roll forward and turn back over the crown.
for i in range(43):
    a=(i-21)/21
    lean=14*sin(4*a+1)+8
    shift=rng.uniform(-.35,.35)
    arch=64+4*sin(14*a)+rng.uniform(-4,4)
    for j in range(37):
        phase=shift+rng.gauss(0,.19)
        dx=rng.uniform(-4,4)
        dz=rng.uniform(-5,6)
        detail=rng.uniform(4,12) if j==1 else rng.uniform(-3,4)
        pts=[]
        for l in range(20):
            t=l/19
            puff=sin(pi*t)**.6
            x=77*a+dx+lean*sin(t*4)*puff+9*sin(t*8+phase)*puff
            y=-82+53*a*a-35*sin(4.15*t)+66*t*t+5*sin(10*t+phase)-detail*puff
            z=1658-31*abs(a)**3+arch*sin(2.8*t)+7*sin(8*t+phase)+dz+detail*puff-16*t**5
            pts.append(Vector((x,y,z)))
        lines[rng.choices([hair,strand,silk],[.44,.48,.08])[0]].append((pts,rng.uniform(.105,.315)))
# Short irregular roots follow the temples into the longer swept waves.
for i in range(970):
    a=rng.uniform(-1.55,1.55)
    phase=rng.uniform(-1,1)
    span=rng.uniform(.13,.37)
    pts=[]
    for k in range(10):
        v=k/9
        u=a+(.055*sin(7*v+4*a+phase)+.09)*v
        t=span*v
        p=crown(u,t,3,phase)
        p+=Vector((sin(u),-cos(u),.24))*(-19*(1-v)**5+4*sin(v*pi)-6*v**5)
        p.z-=rng.uniform(4,9)*(1-v)**3
        pts.append(p)
    lines[rng.choice([strand,hair,hair])].append((pts,rng.uniform(.12,.35)))
for m,ls in lines.items():fibres('Swept '+m.name,ls,m)
# Layered circumaural pads with an inset aluminium face and gathered leather.
edge=material('Anodised',(.055,.054,.061),.36,.75)
for side in (-1,1):
    def cup(label,levels,m,ripple=0):
        rings=[]
        for x,r in levels:
            ring=[]
            for i in range(144):
                a=2*pi*i/144
                radius=r+ripple*(sin(58*a)+.5*cos(39*a))
                ring.append((side*x,2+41*radius*cos(a)+5*sin(a),1560+48*radius*sin(a)))
            rings.append(ring)
        loft(label,rings,m)
    cup('Memory foam',[(64,.76),(67,.91),(71,.99),(76,1),(80,.95),(82,.88)],pad,.012)
    cup('Housing',[(79,.9),(81,.99),(83,1),(84,1),(85,.973),(95,.95),(100,.87),(104,.76)],shell)
    cup('Bezel',[(101,.794),(102,.826),(103,.83),(105,.787)],edge)
    cup('Inset',[(104,.75),(105,.765),(107,.736),(108,.62),(108.5,.28)],pad)
    tube('Yoke',[(side*98,0,1581),(side*98,2,1609),(side*96,4,1626)],5,shell,16,2.15)
    tube('Adjuster',[(side*96,4,1624),(side*96,4,1632)],4,edge,16,2.2)
for r,m in [(97,shell),(93,pad)]:
    tube('Band',[(r*cos(pi*j/60),5,1629+(r+9)*sin(pi*j/60)) for j in range(61)],3,m,16,4.1)


# Cloth panels follow the shoulder slope. Bias folds narrow near the armhole.
shirt=[(810,184,124),(815,185,125),(879,181,122),(949,167,113),(981,170,115),
       (1000,165,112),(1050,163,112),(1140,174,115),(1224,193,123),
       (1300,207,117),(1346,208,104),(1375,167,94),(1408,100,75),(1434,62,59)]
rows=[]
for z,w,d in dense(shirt,5):
    ring=[]
    for i in range(144):
        a=2*pi*i/144
        side=abs(sin(a))
        v=max(0,cos(a))
        q=(z-810)/624
        r=(2.2*sin(13*a+4*q)+1.3*sin(23*a-6*q)+1.2*sin(29*a+3*q))*min(1,side*5)*(1-.63*q)
        r+=4.6*sin(z*.089+9*a)*gauss(side-.77,z-1210,.23,112)
        r+=4*sin(z*.146-8*a)*gauss(side-.48,z-947,.46,64)
        split=max(0,1-side*1.48)**1.28*v
        fall=max(0,(z-1200)/234)**2
        hem=max(0,min(1,(927-z)/67))*max(0,-cos(a))
        ring.append(((w+r+10*hem)*power(sin(a),.92),-(d+r)*power(cos(a),.89)-fall*split*52+23*hem,
                     z-90*fall*split+2.3*sin(3*a+4*q)))
    rows.append(ring)
# Fold the opening inside the neck instead of spanning the V with a flat cap.
for f in (.92,.7,.48):
    rows.append([(x*f,y*f,z-30*(1-f)) for x,y,z in rows[-1]])
loft('Oxford',rows,fabric)
for side in (-1,1):
    guides=dense([(0,-115,1341,14,-115,1333),(21,-105,1364,40,-115,1363),
       (42,-91,1390,62,-109,1395),(51,-65,1414,105,-94,1388),
       (57,-31,1438,104,-62,1394),(59,0,1448,99,-12,1398),
       (48,42,1450,81,54,1405),(21,61,1450,34,82,1410),(0,64,1450,0,85,1411)],5)
    panels=[]
    for x,y,z,X,Y,Z in guides:
        edge1=Vector((side*x,y,z))
        edge2=Vector((side*X,Y,Z))
        off=Vector((side*x*.025,y*.018,1.6))
        line=[edge1.lerp(edge2,j/9)+off*(1.7*sin(pi*j/9)) for j in range(10)]
        panels.append(line+[p-off for p in line[::-1]])
    loft('Turned collar',panels,fabric)
    tube('Piped edge',[r[9] for r in panels],.73,seam,6)
for x in (-11,11):
    tube('Placket',[(x,-d-1,z) for z,w,d in dense(shirt[:10])],.62,seam,6)
for z,d in [(861,124),(950,114),(1039,113),(1128,116),(1217,124),(1306,118)]:
    tube('Button',[(0,-d+4,z),(0,-d-3,z),(0,-d-4,z)],[4,5,4.7],shell,24,1,(0,0,1))
    for x in (-1.5,1.5):tube('Thread',[(x,-d-4,z-1.4),(x,-d-4,z+1.4)],.53,seam,6)


def drape(name,levels,m,p,n,wrinkle,side):
    if not wrinkle:return form(name,[(z,side*x,y,w,d) for z,x,y,w,d in dense(levels,2)],m,p,n)
    rows=[]
    for z,x,y,w,d in dense(levels,6):
        row=[]
        for i in range(52):
            a=2*pi*i/52
            r=1.32*sin(8*a+.006*z)+.84*sin(14*a-.012*z)
            for base,span in ([(1015,94),(850,42),(1220,86)] if m==fabric else [(140,70),(442,75),(740,52)]):
                r+=exp(-((z-base)/span)**2)*(3.5*sin(.134*z+3*sin(2*a)+a)+1.8*cos(.22*z-5*a))
            row.append((side*(x+(w+r)*power(sin(a),p)),y-(d+r)*power(cos(a),p),z))
        rows.append(row)
    return loft(name,rows,m)

form('Trouser seat',[(779,0,4,157,91),(812,0,9,174,111),(858,0,5,175,110),(902,0,0,163,104)],pants,n=36)
for side in [-1,1]:
    def limb(name,levels,m,p=.91,n=24,wrinkle=0):
        return drape(name,levels,m,p,n,wrinkle,side)
    limb('Sleeve',[(785,345,-38,39,42),(810,342,-34,43,46),(832,339,-30,50,50),
        (843,337,-27,47,48),(859,334,-24,51,52),(917,320,-13,54,56),(977,302,1,56,59),
        (1010,293,8,56,57),(1030,288,11,58,63),(1050,282,12,54,58),(1072,276,9,61,64),
        (1104,266,6,62,67),(1190,242,0,67,76),(1260,222,0,67,83),(1314,205,0,65,82),
        (1353,197,0,48,63),(1368,190,0,29,42),(1373,186,0,11,16)],fabric,.95,32,2)
    limb('Cuff',[(754,352,-44,37,41),(758,352,-44,38,42),(806,344,-36,43,46),(809,344,-36,43,46)],fabric)
    tube('Cuff button',[(side*388,-42,774),(side*392,-42,774)],5,shell,12)
    limb('Palm',[(665,368,-57,17,34),(678,368,-56,22,43),(710,364,-51,24,46),
         (741,359,-45,25,34),(760,352,-42,29,32),(790,347,-39,30,33)],skin)
    for k,length in enumerate([75,83,78,61]):
        y=-88+21*k
        r=[10.2,10.4,9.8,8.7][k]
        limb('Finger'+str(k),[(678-length*t,368+3*t-21*t*t,y+(k-1.5)*3*t,r*v,r*v)
            for t,v in [(0,.97),(.18,1),(.42,.86),(.5,.92),(.58,.85),(.73,.8),(.8,.81),(.93,.73),(.977,.54),(1,.23)]],skin,n=16)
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



for o in s.objects:
    if o.data.materials[0] in (fabric,seam) or o.name.startswith('Button'):
        for vert in o.data.vertices:
            vert.co.z+=.022*max(0,min(1,(vert.co.z-1.0)/.36))
# Tileable tangent normals at physical scale for cotton, stippled skin and leather.
gen=np.random.default_rng(490)
def detail(label,mats,h,amount):
    dx=np.roll(h,1,axis=1)-np.roll(h,-1,axis=1)
    dy=np.roll(h,1,axis=0)-np.roll(h,-1,axis=0)
    normals=np.stack([dx*amount,dy*amount,np.ones_like(h)],axis=-1)
    normals/=np.linalg.norm(normals,axis=-1,keepdims=True)
    pixel=np.ones((*h.shape,4),dtype=np.float32)
    pixel[:,:,:3]=.5+.5*normals
    im=b.data.images.new(label,h.shape[1],h.shape[0],alpha=False)
    im.colorspace_settings.name='Non-Color'
    im.pixels.foreach_set(pixel.ravel())
    im.update()
    im.pack()
    for m in mats:
        nt=m.node_tree
        tex=nt.nodes.new('ShaderNodeTexImage')
        tex.image=im
        tex.location=(-680,-250)
        norm=nt.nodes.new('ShaderNodeNormalMap')
        norm.location=(-320,-240)
        nt.links.new(tex.outputs[0],norm.inputs[1])
        nt.links.new(norm.outputs[0],nt.nodes.get('Principled BSDF').inputs['Normal'])
y,x=np.mgrid[:256,:256]*pi/4
detail('Weave',[fabric,pants,seam],np.cos(x)*np.sin(y*.5)+np.cos(y)*np.sin(x*.5)+.21*gen.normal(size=x.shape),.115)
detail('Grain',[skin,pad,shoe],gen.normal(size=x.shape),.064)
detail('Pores',[portrait],gen.normal(size=(1024,1536)),.042)
# Planar grain follows major surfaces.
for o in list(s.objects):
    if o==head:continue
    mesh=o.data
    uv=mesh.uv_layers.new()
    if o.data.materials[0] in lines:
        length=len(mesh.loops)
        uv.data.foreach_set('uv',np.tile(np.array([0.,0.,1.,0.,1.,1.,0.,1.],dtype='f'),length//4+1)[:length*2])
        continue
    for poly in mesh.polygons:
        u,v=sorted(range(3),key=lambda i:abs(poly.normal[i]))[:2]
        for li in poly.loop_indices:
            pt=mesh.vertices[mesh.loops[li].vertex_index].co
            uv.data[li].uv=(pt[u]*35,pt[v]*35)
select([head])
assert len(b.data.images)==4
b.ops.wm.save_as_mainfile(filepath=str(root/'assets-source/blender/CHAR-01R.blend'))
for m in list(b.data.materials):
    obs=[o for o in s.objects if o.data.materials[0]==m]
    if not obs:continue
    select(obs)
    if len(obs)>1:b.ops.object.join()
    obj=b.context.object
    obj.name=m.name
    mesh=obj.data
    mesh.name=m.name
    tri=obj.modifiers.new('Export triangles','TRIANGULATE')
    b.ops.object.modifier_apply(modifier=tri.name)
    mesh=obj.data
    for attempt in range(6):
        normals=np.empty(len(mesh.loops)*3,dtype='f')
        faces=np.empty(len(mesh.polygons)*3,dtype='f')
        mesh.corner_normals.foreach_get('vector',normals)
        mesh.polygons.foreach_get('normal',faces)
        dots=(normals.reshape(-1,3,3)*faces.reshape(-1,1,3)).sum(axis=2)
        split=np.flatnonzero(dots.min(axis=1)<.05)
        if not len(split):break
        for i in split:mesh.polygons[int(i)].use_smooth=False
        mesh.update()
path=root/'public/models/CHAR-01R.glb'
assert 'FINISHED' in b.ops.export_scene.gltf(filepath=str(path),export_format='GLB',export_image_format='AUTO')
print(path,path.stat().st_size)

