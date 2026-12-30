from pathlib import Path
import sys,io,json,struct,hashlib,zipfile,subprocess
from math import *
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'pov/lib'))
import moderngl as gl,numpy as np
from PIL import Image, ImageFont, ImageDraw
from scipy.spatial.transform import Rotation
from scipy.interpolate import PchipInterpolator
ctx=gl.create_standalone_context()
W,H=(768,432) if 'draft' in sys.argv else (1280,720)
F=24
dur=20
preview='draft' in sys.argv
n=1
sz=(W,H) if preview else (1728,972)
def smooth(a,b,t):
    u=max(0,min(1,(t-a)/(b-a)))
    return u*u*(3-2*u)
def matrix(p,t,f,aspect=16/9):
    p=np.array(p)
    fwd=np.array(t)-p; fwd/=np.linalg.norm(fwd)
    right=np.cross(fwd,(0,1,0));right/=np.linalg.norm(right)
    v=np.eye(4);v[:3,:3]=np.stack([right,np.cross(right,fwd),-fwd])
    v[:3,3]=-v[:3,:3]@p
    k=1/tan(radians(f*.5))
    return np.array([[k,0,0,0],[0,k*aspect,0,0],[0,0,-1.0015,-.03002],[0,0,-1,0]])@v
def upload(prog,name,a):
    prog[name].write(np.array(a.T,dtype='f').tobytes())
def texture(im):
    tx=ctx.texture(im.size,3,im.convert('RGB').tobytes(),alignment=1)
    tx.build_mipmaps();tx.anisotropy=4
    return tx
def uniform(p,key,v):p[key].value=v
vs="""#version 330
uniform mat4 vp, model;
in vec3 pos,nor; in vec2 uv;
out vec3 P,N;out vec2 U;
void main(){P=(model*vec4(pos,1)).xyz;N=mat3(model)*nor;U=uv;gl_Position=vp*vec4(P,1);}
"""
fs="""#version 330
in vec3 P,N;in vec2 U;
uniform vec3 eye,base;
uniform float metal,rough;
uniform int mode;
uniform sampler2D albedo;
uniform sampler2DShadow depth0,depth1,depth2;
uniform mat4 shadow0,shadow1,shadow2;
uniform vec3 light0,light1,light2;
out vec4 frag;
vec3 light(vec3 L, vec3 tint,mat4 S,sampler2DShadow T,vec3 n,vec3 V,vec3 c){
 vec3 l=normalize(L-P);
 vec4 q=S*vec4(P+n*.002,1);
 vec3 a=.5+.5*q.xyz/q.w;
 float radius=length(a.xy-.5);
 if(q.w<0.||radius>.5)return vec3(0);
 float sh=0.;
 for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++)sh+=texture(T,a+vec3(vec2(i,j)*.0008,-.00004))/9.;
 float g=pow(max(0.,dot(n,normalize(l+V))),mix(110.,9.,rough));
 vec3 reflectivity=mix(vec3(.055),c,metal);
 return tint*(1.-smoothstep(.08,.5,radius))*sh*max(dot(n,l),0.)*(c*(1.-.6*metal)+reflectivity*g*(2.5-rough))/(.44+dot(L-P,L-P));
}
void main(){
 vec3 n=normalize(N),V=normalize(eye-P);
 vec3 c=base;
 if(mode==1)c*=pow(texture(albedo,U).rgb,vec3(2.2));
 vec3 col=c*vec3(.098,.105,.129)*(.82+.18*n.y);
 col+=light(light0,vec3(6.,3.9,2.45),shadow0,depth0,n,V,c);
 col+=light(light1,vec3(3.6,4.5,5.6),shadow1,depth1,n,V,c);
 col+=light(light2,vec3(3.,1.8,1.05),shadow2,depth2,n,V,c);
 vec3 l=vec3(2.08,.935,-4.03)-P;
 col+=vec3(.056,.068,.085)*max(dot(n,normalize(l)),0.)*c/(.045+dot(l,l));
 if(mode==2){col=pow(texture(albedo,U).rgb,vec3(2.2))*.94+vec3(.002);}
 if(P.z<-.15){
  float a=clamp(1.-abs(P.x+.1)*.64,0.,1.);
  float w=exp(-2.5*abs(P.z+4.56));
  float west=exp(-2.5*abs(P.x+1.49));
  float east=exp(-3.*abs(P.x-3.13));
  float pool=exp(-2.2*pow(abs(P.y-1.92),2.));
  vec3 gold=vec3(1.,.62,.32),ice=vec3(.55,.71,1.);
  col+=c*(.16+.84*max(n.z,0.))*w*pool*(a*ice*1.38+(1.-a)*gold*1.05);
  col+=c*(.15+.85*max(n.x,0.))*west*(gold*pool*(.95+.54*cos((P.z+1.02)*4.55))+.13*ice);
  col+=c*(.12+.88*max(-n.x,0.))*east*(.28*ice+pool*gold*.68);
  if(P.x>3.1&&P.z> -1.68)col+=c*(.22+.78*max(-n.x,0.))*(gold*.48+ice*.42)*(.75+.3*sin(P.y*16.));
  vec3 k=vec3(1.54,1.193,-4.284)-P;
  col+=c*gold*.18*max(0.,dot(n,normalize(k)))/(.06+dot(k,k));
  col+=c*.3*ice*exp(-2.*distance(vec3(2.07,1.2,-3.5),P));
  if(P.y<.01)col*=.55+.45*smoothstep(.0,.65,min(min(3.18-P.x,P.x+1.55),P.z+4.61));
}
if(mode==3 && n.z>.7 && P.y>1.018 && P.y<1.36){
 vec2 uv=vec2((P.x-1.7795)/.601,(1.359-P.y)/.338);
 col=pow(texture(albedo,clamp(uv,.001,.999)).rgb,vec3(2.2))*.87+.005;
}
 // Night review lighting, preserve screens and exterior.
 if(mode!=2 && !(mode==3 && n.z>.7 && P.y>1.018 && P.y<1.36)){
    float room=smoothstep(.0,.6,-P.z);
    float desk=distance(P,vec3(1.56,1.09,-4.27));
    float pool=exp(-6.*desk*desk);
    float wall=exp(-3.*abs(P.z+4.56));
    float bays=exp(-4.*abs(P.x+1.49))*pow(max(0.,cos((P.z+1.02)*4.55)),2.);
    float led=exp(-8.*abs(P.y-2.56));
    vec3 tint=vec3(.112,.139,.193)+wall*vec3(.10,.135,.18)+bays*.17+led*vec3(.24,.088,.03);
    col*=mix(vec3(.69,.72,.78),tint,room);
    col+=c*pool*vec3(.74,.32,.105);
    col+=c*vec3(.024,.048,.095)*max(dot(n,normalize(l)),0.)/(.07+dot(l,l));
    // Three brass downlights on the bays, one on Finish and a tight laptop key.
    float y=max(0.,2.38-P.y);
    float dz=mod(P.z+1.02+.69,1.38)-.69;
    float key=0.;
    if(P.x< -1.32 && P.z<-.38 && P.z> -4.43){
      float r=length(vec2(dz,.36*(P.y-1.58)));
      key=1.65*(1.-smoothstep(.045,.20+.31*y,r))*max(n.x,0.);
    }
    if(P.x>3.0 && P.z< -1.9){
      float r=length(vec2(P.z+2.48,.42*(P.y-1.67)));
      key=.94*(1.-smoothstep(.055,.18+.29*y,r))*max(-n.x,0.);
    }
    float deskKey=length(vec2(P.x-2.08,P.z+4.15));
    key+=1.35*(1.-smoothstep(.065,.37,deskKey))*max(n.y,.22)*exp(-9.*abs(P.y-.81));
    col+=c*vec3(1.,.56,.135)*key;
    col+=room*vec3(.0008,.0015,.003);
 }
 col=(col*(2.51*col+.03))/(col*(2.43*col+.59)+.14);
 frag=vec4(pow(max(col,vec3(.0)),vec3(.4545)),1);
}
"""
pr=ctx.program(vertex_shader=vs,fragment_shader=fs)
dp=ctx.program(vertex_shader=vs,fragment_shader='#version 330\nvoid main(){}')
geom=[]
white=texture(Image.new('RGB',(4,4),'white'))
room=json.loads(Path('review/1B/revision/validation.json').read_text())
extras=json.loads(Path('review/1C/revision/validation.json').read_text())['ROOM-06']
hashes={**room['approved_entrance_hashes'],**room['workstation_hashes'],'ROOM-01R':room['sha256'],'ROOM-06':extras['sha256']}
for name,digest in hashes.items():
    folder={'ROOM-01R':'review/1B/revision','ROOM-06':'review/1C/revision'}.get(name,'public/models')
    f=Path(folder)/(name+'.glb')
    assert hashlib.sha256(f.read_bytes()).hexdigest()==digest.lower()
    if not f.stem.startswith(('ROOM-','ENT-')):continue
    raw=f.read_bytes()
    length=struct.unpack_from('<I',raw,12)[0]
    doc=json.loads(raw[20:20+length])
    def buf(k):
        v=doc['bufferViews'][k];a=28+length+v.get('byteOffset',0)
        return raw[a:a+v['byteLength']]
    def acc(k):
        a=doc['accessors'][k]
        return np.frombuffer(buf(a['bufferView']),{5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']],offset=a.get('byteOffset',0)).reshape(a['count'],-1)
    tex=[texture(Image.open(io.BytesIO(buf(doc['images'][t['source']]['bufferView'])))) for t in doc.get('textures',[])]
    def load(i,world,hinge=False):
        o=doc['nodes'][i];mat=np.eye(4)
        mat[:3,3]=o.get('translation',[0,0,0])
        mat[:3,:3]=Rotation.from_quat(o.get('rotation',[0,0,0,1])).as_matrix()
        world=world@mat;hinge=hinge or o['name']=='ENT-01_Hinge'
        for j in o.get('children',[]):load(j,world,hinge)
        if 'mesh' not in o:return
        for p in doc['meshes'][o['mesh']]['primitives']:
            attr=p['attributes']
            xyz=acc(attr['POSITION'])@world[:3,:3].T+world[:3,3]
            nor=acc(attr['NORMAL'])@world[:3,:3].T
            uv=acc(attr['TEXCOORD_0'])
            ib=ctx.buffer(acc(p['indices']).astype('u4').tobytes())
            vb=ctx.buffer(np.hstack([xyz,nor,uv]).astype('f').tobytes())
            vao=ctx.vertex_array(pr,[(vb,'3f 3f 2f','pos','nor','uv')],ib)
            shadow=ctx.vertex_array(dp,[(vb,'3f 20x','pos')],ib)
            m=doc['materials'][p['material']]['pbrMetallicRoughness']
            base=tuple(m.get('baseColorFactor',[1,1,1])[:3])
            tx=tex[m['baseColorTexture']['index']] if 'baseColorTexture' in m else white
            mode=int(tx!=white)
            if o['name']=='ROOM-04_Panel_Glass':
                mode=2
            if o['name']=='ROOM-05_Equipment_Glass':mode=3
            geom.append((hinge,vao,shadow,base,m.get('metallicFactor',1),m.get('roughnessFactor',1),mode,tx))
    for idx in doc['scenes'][0]['nodes']:load(idx,np.eye(4))
ctx.enable(gl.DEPTH_TEST)
shadows=[]
for i,(p,t,fov) in enumerate([((-.8,2.35,1.86),(0,1.19,0),85),((.83,2.51,-2.99),(2.12,.82,-4.03),106),((3.17,1.99,-4.36),(1.73,.97,-3.48),117)]):
    mat=matrix(p,t,fov,1)
    dt=ctx.depth_texture((1536,1536));dt.repeat_x=dt.repeat_y=False
    shadows.append((ctx.framebuffer(depth_attachment=dt),mat))
    dt.use(i+1)
    pr['depth'+str(i)].value=i+1;pr['light'+str(i)].value=p;upload(pr,'shadow'+str(i),mat)
fbo=ctx.simple_framebuffer(sz)
def render(p,t,f,ang,screen):
    door=np.eye(4);door[:3,:3]=Rotation.from_euler('y',ang,degrees=True).as_matrix()
    pivot=np.array([.418,0,.031]);door[:3,3]=pivot-door[:3,:3]@pivot
    mats=[np.eye(4),door]
    for index,(shadow,mat) in enumerate(shadows):
        if index>0 and render.initialized:continue
        if index==0 and render.last==ang:continue
        shadow.use();shadow.clear(depth=1)
        upload(dp,'vp',mat)
        for hinge,vao,d,*_ in geom:
            upload(dp,'model',mats[hinge]);d.render()
    render.initialized=True;render.last=ang
    fbo.use();fbo.clear(.01,.01,.01,depth=1)
    pr['eye'].value=tuple(p);upload(pr,'vp',matrix(p,t,f))
    for hinge,vao,d,c,m,r,mode,tex in geom:
        upload(pr,'model',mats[hinge])
        pr['base'].value=c;pr['metal'].value=m;pr['rough'].value=r;pr['mode'].value=mode
        (screen if mode==2 else monitorTex if mode==3 else tex).use(0);vao.render()
    im=Image.frombytes('RGB',sz,fbo.read(components=3,alignment=1)).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    return im if preview else im.resize((W,H),Image.Resampling.LANCZOS)
render.initialized=False;render.last=None
from functools import lru_cache
@lru_cache(None)
def font(size,bold=True):
    return ImageFont.truetype('C:/Windows/Fonts/'+('ARIALNB.TTF' if bold else 'consola.ttf'),size)
ivory='#f4efe6'; red='#f65d3d'; black='#101112'
def text(im,xy,s,z,c=ivory,bold=True,anchor='lt'):
    ImageDraw.Draw(im).text(xy,s,fill=c,font=font(z,bold),anchor=anchor)
def label(im,x,y,s,c=ivory):text(im,(x,y),s,16,c,False)
def rect(im,x,y,w,h,c):
    ImageDraw.Draw(im).rectangle((int(x),int(y),int(x+w-1),int(y+h-1)),fill=c)
def tc(t):
    return '00:00:%02d:%02d'%(round(t*F)//F,round(t*F)%F)

def title(t):
    pic=Image.new('RGB',(544,306),black)
    if t<9.46:
        for k,line in enumerate(['WHERE SHOULD','THIS SHOT END?']):
            u=smooth(7.38+.14*k,7.98+.14*k,t)
            text(pic,(round(28-510*(1-u)),66+79*k),line,70)
        rect(pic,32,234,round(460*smooth(7.5,9.4,t))+1,5,red)
    else:
        u=smooth(9.46,10.26,t)
        text(pic,(26,48),str(round(19*u)).zfill(2),236,red)
        text(pic,(256,90),'FRAMES',66)
        text(pic,(256,157),'EARLIER.',66)
    return pic
def timeline(t):
    im=Image.new('RGB',(1032,606),'#111418')
    draw=ImageDraw.Draw(im)
    # Slip the outgoing studio shot into a longer title sequence with a rolling edit.
    dragging=15.17<=t<16.22
    paused=14.64<=t<16.55
    roll=smooth(15.17,16.01,t)
    cut=round(4.15*24-19*roll)/24
    clock=((t-6)%6 if t<12 else max(0,min(t-12,2.64))+max(0,t-16.55))
    if dragging:clock=cut
    clock=round(clock*24)/24
    cuts=[0,1.625,cut,5.125,7.25]
    clips=['DOOR','STUDIO','TYPE','TITLE']
    def source(j,q):
        return reel[min(287,max(0,round(24*[1.23+q*1.65,4.02+(q-1.625)*1.02,(8.15+(q-3.375)*.70 if t>=12 else 7.96+(q-3.375)*.8),9.46+(q-5.125)*1.1][j])))]
    index=max(j for j,a in enumerate(cuts[:-1]) if clock>=a)
    def X(q):return 78+round(q*124)
    panel='#20242a'; muted='#afb7c1'; gold='#ffbe52'
    rect(im,0,0,1032,31,panel)
    text(im,(17,8),'VIRAL CRAFT MEDIA',17)
    text(im,(516,9),'BEYOND THE DOOR   /   MASTER 01',14,ivory,False,'mt')
    text(im,(1016,9),'24 FPS',14,muted,False,'rt')
    rect(im,10,39,220,306,panel)
    text(im,(21,51),'MEDIA POOL',15)
    for j,name in enumerate(clips):
        y=79+j*65
        thumb=source(j,cuts[j]+.65)
        im.paste(thumb.resize((96,54)),(21,y))
        if index==j:draw.rectangle((20,y-1,117,y+54),outline=gold,width=2)
        text(im,(127,y+9),name,15)
        text(im,(127,y+31),tc(cuts[j+1]-cuts[j])[3:],12,muted,False)
    if dragging:
        for j in [1,2]:
            xx=244+(j-1)*272
            im.paste(source(j,cut-(j==1)/24).resize((270,152)),(xx,109))
            text(im,(xx+135,79),['OUT','IN'][j-1],16,gold,False,'mt')
        text(im,(516,283),'ROLL   -%02d FRAMES'%round(19*roll),19,gold,False,'mt')
    else:im.paste(source(index,clock),(244,39))
    rect(im,802,39,220,306,panel)
    text(im,(817,51),'VIDEO SCOPES',15)
    # Luma waveform measured from each shot.
    data=np.asarray(source(index,clock).resize((185,104)).convert('L'))
    for k in range(5):rect(im,817,85+32*k,186,1,'#42474f')
    hist=np.zeros((129,185),int)
    np.add.at(hist,(128-data.astype(int)*128//255,np.arange(185)),1)
    im.paste(Image.fromarray(np.clip(np.sqrt(hist[:,:,None])*[32,99,79]+np.array([19,23,27]),0,255).astype('uint8')),(817,85))
    for j,(name,val) in enumerate([('Lift',-.04),('Gamma',1.04),('Gain',1.16)]):
        yy=231+j*37
        text(im,(817,yy),name,14,muted,False)
        text(im,(1002,yy),'%.02f'%val,14,ivory,False,'rt')
        rect(im,817,yy+21,185,2,'#515760');rect(im,906+int((val-round(val))*155),yy+17,5,10,ivory)
    text(im,(17,359),tc(clock),20,red,False)
    text(im,(1010,361),'ROLL EDIT' if dragging else 'PAUSED' if paused else 'PLAYBACK',15,gold if paused else muted,False,'rt')
    for xx,d in [(454,-1),(578,1)]:
        draw.polygon([(xx+d*8,366),(xx-d*6,359),(xx-d*6,373)],fill=muted)
        rect(im,xx+d*10,359,2,15,muted)
    if paused:draw.polygon([(509,356),(509,376),(526,366)],fill=ivory)
    else:
        for x in [509,519]:rect(im,x,357,5,18,ivory)
    rect(im,0,389,1032,217,panel)
    for j in range(30):
        x=X(j/4);rect(im,x,410,1,7 if j%4==0 else 4,muted)
        if j%4==0:text(im,(x,394),'%02ds'%(j//4),12,muted,False)
    for j,y in enumerate([434,484,552]):text(im,(24,y),['V2','V1','A1'][j],15,muted,False)
    for start,end,name in [(0,1.625,'OPENING'),(cut,5.125,'QUESTION'),(5.125,7.25,'19 FRAMES')]:
        rect(im,X(start),422,X(end)-X(start)-2,34,'#98482f')
        text(im,(X(start)+9,432),name,14)
    for j,name in enumerate(clips):
        x=X(cuts[j]);w=X(cuts[j+1])-x-2
        rect(im,x,460,w,65,'#395e80' if j!=index else '#507ca0')
        text(im,(x+6,464),name+'   0'+str(j+1),13)
        for k in range(3):
            a=x+2+k*(w-4)//3;b=x+2+(k+1)*(w-4)//3
            im.paste(source(j,cuts[j]+(k+.5)*(cuts[j+1]-cuts[j])/3).resize((b-a-1,40)),(a,482))
        if index==j:draw.rectangle((x,460,x+w-1,524),outline=ivory,width=2)
    rect(im,78,530,899,62,'#255b50')
    for x in range(80,975,2):
        amp=round(3+abs(sin(x*73)*cos(x*.04))*25)
        rect(im,x,561-amp,1,2*amp,'#82cfb8')
    at=X(clock)
    rect(im,at-6,402,13,10,red);rect(im,at-1,410,3,187,red)
    if 14.62<t<16.62:
        x=round(X(cut)+130*(1-smooth(14.62,15.17,t))+85*smooth(16.22,16.62,t))
        y=round(488+71*(1-smooth(14.62,15.17,t))+63*smooth(16.22,16.62,t))
        if dragging:
            rect(im,x-3,456,6,72,gold)
            for d in [-1,1]:
                draw.polygon([(x+d*22,y),(x+d*8,y-11),(x+d*8,y+11)],fill=gold,outline=black)
        else:draw.polygon([(x,y),(x+3,y+28),(x+9,y+21),(x+16,y+32),(x+21,y+29),(x+14,y+17),(x+24,y+16)],fill='white',outline='black',width=2)
    return im


reel=[Image.open(D.parent/'pov/clean'/f'{min(168,i)}.jpg').resize((544,306)) if i<178 else title(i/F) for i in range(288)]
# Position, target, horizontal lens. Y is height. Fixed stops use eased arcs.
keys=[
(0,0,1.10,4.88,0,1.10,0,54),
(30,-.045,1.20,3.12,0,1.20,-.6,60),
(56,-.095,1.36,.22,.08,1.32,-3.1,74),
(86,.27,1.43,-.87,.63,1.37,-4.50,81),
(107,.57,1.45,-1.25,-1.08,1.41,-3.42,87),
(134,1.10,1.44,-2.34,-1.48,1.44,-2.40,91),
(166,.67,1.5,-1.48,.14,1.39,-4.4,84),
(185,.60,1.47,-1.03,2.88,1.33,-2.89,85),
(211,1.18,1.37,-1.09,3.28,1.38,-1.38,77),
(242,1.39,1.50,-2.31,3.15,1.53,-2.91,80),
(267,1.42,1.62,-3.14,3.14,1.525,-3.16,80),
(297,.77,1.54,-2.25,2.45,1.11,-4.06,73),
(324,1.34,1.38,-2.81,2.05,1.02,-4.11,71),
(352,1.61,1.38,-3.49,1.96,.89,-4.075,68),
(390,2.06,1.022,-3.711,2.08,.86,-4.16,49),
(440,2.08,.983,-3.726,2.08,.871,-4.16,48),
(482,2.08,.983,-3.726,2.08,.871,-4.16,48),
(516,2.08,.98,-3.733,2.08,.899,-4.16,38)]
arr=np.array(keys)
route=PchipInterpolator(arr[:,0],arr[:,1:])
def getview(i):
    pos=route(i)
    return pos[:3],pos[3:6],pos[6],27+63*smooth(2,49,i)
def draw(i):
    global monitorTex
    p,t,f,ang=getview(i)
    v=12+(i-324)/24 if i>=324 else 6+(i/24)%6
    screen=texture(timeline(v))
    monitorTex=texture(reel[(i+43)%168])
    im=render(p,t,f,ang,screen)
    screen.release();monitorTex.release()
    return im
folder=D/('tests' if preview else 'frames')
folder.mkdir(exist_ok=True)
indices=[0,48,86,107,134,166,185,211,242,267,297,324,352,390,415,516] if preview else range(517)
for i in indices:
    file=folder/f'{i}.jpg'
    if not preview and file.exists() and 'refresh' not in sys.argv and not ('trim' in sys.argv and i>=324):continue
    draw(i).save(file,quality=91,optimize=False)
    if i%40==0:print(i,flush=True)
(D/'poses.json').write_text(json.dumps([matrix(*getview(i)[:3]).round(7).tolist() for i in range(517)]))
