"""ROOM-01R. Fixed architecture only. Build on the original packed shell."""
from pathlib import Path
import bpy as b
from math import sin,cos,pi
from mathutils import Vector
root=Path.cwd()
out=root/'review/1B/revision'
out.mkdir(exist_ok=True,parents=True)
b.ops.wm.open_mainfile(filepath=str(root/'assets-source/blender/ROOM-01.blend'))
s=b.context.scene
b.context.preferences.filepaths.save_version=0
b.ops.object.select_all(action='DESELECT')
rail,void,red,felt=[b.data.materials['ROOM-01_'+n] for n in ['Graphite','Reveal','Oxide','Acoustic']]
def finish(name,rgb,rough=.5,metal=0):
    m=b.data.materials.new('ROOM-01R_'+name)
    m.use_nodes=True
    p=m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value=(*rgb,1)
    p.inputs['Roughness'].default_value=rough
    p.inputs['Metallic'].default_value=metal
    m.diffuse_color=(*rgb,1)
    return m
wood=finish('Walnut',(.2,.09,.03),.43)
node=wood.node_tree.nodes.new('ShaderNodeTexImage')
node.image=b.data.images.load(str(root/'assets-source/textures/MAT-01/walnut.png'))
node.image.pack()
wood.node_tree.links.new(node.outputs[0],wood.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
brass=finish('Champagne',(.47,.25,.105),.39,.68)
bone=finish('Porcelain',(.80,.73,.58),.38,.08)
ink=finish('Anodised',(.018,.019,.021),.34,.52)
cork=finish('Tobacco',(.155,.069,.035),.88)
# u increases to the viewer's right. Depth is measured inward from the shell.
def loc(u,d,z):
    if side=='North':return (u,4.65-d,z)
    if side=='West':return (-1.6+d,u,z)
    return (3.2-d,4.65-u,z)
def obj(name,data,mat):
    o=b.data.objects.new('ROOM-01R_'+side+'_'+name,data)
    s.collection.objects.link(o)
    data.materials.append(mat)
    return o
def panel(name,u,z,w,h,a,d,mat,r=.001):
    assert w>0 and h>0 and d>a
    xyz=[loc(u+i*w/2,k,z+j*h/2) for k in (a,d) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
    me=b.data.meshes.new(name)
    me.from_pydata(xyz,[],[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)])
    me.update()
    uv=me.uv_layers.new()
    for f in me.polygons:
        axes=[k for k in range(3) if abs(f.normal[k])<.5]
        for i in f.loop_indices:
            v=Vector(xyz[me.loops[i].vertex_index])
            uv.data[i].uv=(v[axes[0]]/.83+u*.31,v[axes[1]]/1.91+u*.44)
    o=obj(name,me,mat)
    if r:
        e=o.modifiers.new('Eased edge','BEVEL')
        e.width=min(r,w*.3,h*.3,(d-a)*.3)
        e.segments=1
    return o
font=b.data.fonts.load('C:/Windows/Fonts/arialbd.ttf')
def typeface(name,line,x,z,d,height,mat):
    data=b.data.curves.new(name,'FONT')
    data.body=line
    data.font=font
    data.align_x='CENTER'
    data.align_y='CENTER'
    data.resolution_u=4
    data.size=height
    data.extrude=.003
    o=obj(name,data,mat)
    o.location=loc(x,d+.003,z)
    o.rotation_euler=(pi/2,0,{'North':0,'West':pi/2,'East':-pi/2}[side])
    return o
def flutes(start,end,step,depth):
    panel('Liner',(start+end)/2,1.44,end-start,2.54,.001,.012,void)
    count=round((end-start)/step)
    step=(end-start)/count
    for j in range(count):
        panel('Fin',start+(j+.5)*step,1.44,step*.63,2.534,.012,depth,wood,.002)
def rim(x,z,w,h,a,d,m):
    for sign in [-1,1]:
        panel('Stile',x+sign*(w+.026)/2,z,.026,h,a,d,m,.002)
        panel('Rail',x,z+sign*(h+.026)/2,w+.052,.026,a,d,m,.002)
side='North'
flutes(-1.55,-.99,.043,.055)
flutes(1.22,3.15,.046,.051)
# Recording-room wordmark and a relief derived from a cut on a timeline.
panel('Baffle',.115,1.46,2.154,2.40,.001,.027,ink,.004)
panel('Face',.115,1.46,2.116,2.362,.027,.038,felt,.004)
typeface('Logotype','VIRAL CRAFT',.115,1.855,.045,.328,bone)
typeface('Media','M   E   D   I   A',.115,1.575,.045,.095,bone)
for j in range(99):
    x=-.855+j*.0198
    h=.014+(.07+.32*sin(j*.101)**4)*(.15+.85*abs(sin(j*7.32)*cos(j*2.31)))
    panel('Wave',x,1.209,.009,h,.038,.051,brass if j<59 else red,0)
    if j%2==0:panel('Mark',x,.91,.003,.032 if j%10==0 else .014,.038,.044,bone,0)
panel('Playhead',.304,1.185,.008,.538,.053,.058,red,0)
panel('Tab',.304,1.454,.052,.024,.053,.058,red)
for i in range(4):
    panel('Absorber',.115,.38+.092*i,2.05,.064,.038,.075,ink,.004)
# A three-bay gallery with removable acoustic shutters. No project imagery.
side='West'
flutes(.22,4.58,.05,.05)
for j in range(3):
    x=1.02+j*1.38
    panel('Mount',x,1.43,1.26,1.96,.05,.081,ink,.006)
    rim(x,1.43,1.13,1.82,.081,.121,wood)
    panel('Shutter',x,1.43,1.13,1.82,.081,.092,void)
    for k in range(14):
        panel('FeltPleat',x-.52+.08*k,1.43,.074,1.80,.092,.104,felt,.004)
    typeface('Index','0'+str(j+1),x,1.55,.11,.62,bone)
    panel('IndexBar',x,1.22,.24,.017,.104,.117,red)
    for k in range(13):
        panel('Notch',x+(k-6)*.064,.646,.006,.045 if k%3==0 else .022,.104,.111,brass,0)
panel('PictureRail',2.40,.322,4.14,.064,.05,.147,wood,.003)
# An inset work surface for future process notes, clear of the desk return.
side='East'
flutes(.065,.39,.041,.051)
flutes(2.59,2.925,.041,.051)
panel('Backing',1.49,1.53,2.14,1.71,.001,.035,ink,.004)
rim(1.49,1.53,2.04,1.61,.035,.084,wood)
panel('PinSurface',1.49,1.53,2.04,1.61,.035,.049,cork,.001)
for j in range(3):
    x=.81+.68*j
    panel('ClipRail',x,1.968,.628,.028,.049,.072,brass)
    typeface('Stage',['SELECT','CUT','FINISH'][j],x,2.14,.053,.107,bone)
    for k in range(2):
        panel('PaperGrip',x-.222+.444*k,1.962,.034,.062,.072,.086,ink)
panel('Sill',1.49,.81,2.02,.028,.049,.142,wood,.003)
# Line the existing deep reveal with walnut. Leave its opening unobstructed.
for i in range(21):
    panel('Niche',3.02+.048*i,1.18,.041,2.285,-.295,-.268,wood)
# Overhead acoustic raft and recessed tracks.
side='North'
for j in range(19):
    panel('Cloud',-.39+j*.121,2.675,.062,.116,.58,3.88,wood if j%6==0 else ink,.003)
for x in (-.71,2.108):
    panel('Track',x,2.736,.055,.062,.21,4.15,rail,.003)
    for j in range(4):
        p=.465+j*1.055
        panel('Socket',x,2.635,.11,.14,p,p+.116,ink,.006)
        panel('LensRim',x,2.552,.108,.026,p,p+.116,brass)
        panel('Lens',x,2.537,.079,.004,p+.017,p+.099,bone)
b.ops.object.select_all(action='SELECT')
b.ops.object.convert(target='MESH')
# Reproject lettering only. Solid faces have authored box UVs.
for o in s.objects:
    me=o.data
    if any(tag in o.name for tag in ['_Logotype','_Index.','_Index0','_Media','_Stage']) or o.name.endswith('_Index'):
        while me.uv_layers:me.uv_layers.remove(me.uv_layers[0])
    if not me.uv_layers:
        uv=me.uv_layers.new()
        for f in me.polygons:
            a,c=sorted(range(3),key=lambda k:abs(f.normal[k]))[:2]
            for i in f.loop_indices:
                v=me.vertices[me.loops[i].vertex_index].co
                uv.data[i].uv=(v[a],v[c])
    me.uv_layers.active.name='UVMap'
b.ops.wm.save_as_mainfile(filepath=str(root/'assets-source/blender/ROOM-01R.blend'))
for mat in list({o.data.materials[0] for o in s.objects}):
    b.ops.object.select_all(action='DESELECT')
    group=[o for o in s.objects if o.data.materials[0]==mat]
    for o in group:o.select_set(True)
    b.context.view_layer.objects.active=group[0]
    if len(group)>1:b.ops.object.join()
    ob=b.context.object
    ob.name='ROOM-01R_'+mat.name.split('_')[-1]
    ob.data.name=ob.name
b.ops.export_scene.gltf(filepath=str(out/'ROOM-01R.glb'),export_format='GLB',export_yup=True,
    export_apply=True,export_image_format='JPEG',export_jpeg_quality=88)
