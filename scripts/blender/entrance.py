"""Run from the project root in Blender background mode."""
import bpy as b, bmesh, math, random, sys
from mathutils import Vector, Matrix
from pathlib import Path
root=Path.cwd()
sys.path.insert(0,str(root/'scripts/blender'))
import hardware
b.ops.wm.read_factory_settings(use_empty=True)
b.context.preferences.filepaths.save_version=0
scene=b.context.scene
scene.unit_settings.system='METRIC'
rng=random.Random(187)
def material(name,color,rough,metal=0):
    m=b.data.materials.new(name)
    m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(*color,1)
    p.inputs['Metallic'].default_value=metal
    p.inputs['Roughness'].default_value=rough
    m.diffuse_color=(*color,1)
    return m
wood=material('MAT-01_OiledWalnut',(.24,.07,.02),.39)
for i,(file,socket) in enumerate([('walnut','Base Color'),('roughness','Roughness')]):
    nt=wood.node_tree
    n=nt.nodes.new('ShaderNodeTexImage')
    n.image=b.data.images.load(str(root/f'assets-source/textures/MAT-01/{file}.png'))
    if i: n.image.colorspace_settings.name='Non-Color'
    n.image.pack()
    n.location=(-600,300-370*i)
    nt.links.new(n.outputs[0],nt.nodes['Principled BSDF'].inputs[socket])
brass=material('MAT-01_AntiqueBrass',(.79,.398,.108),.245,.92)
dark=material('MAT-01_Patina',(.089,.035,.009),.38,.72)
wall=material('MAT-01_Charcoal',(.003,.0027,.0024),.91)
def obj(name,data=None,parent=None):
    o=b.data.objects.new(name,data)
    scene.collection.objects.link(o)
    o.parent=parent
    return o
leaf=obj('ENT-01_Hinge')
frame=obj('ENT-01_Frame')
entry=obj('ENT-02_Threshold')
def part(parent,name,verts,faces,grain='z',mat=wood):
    mesh=b.data.meshes.new(name)
    mesh.from_pydata(verts,[],faces)
    mesh.materials.append(mat)
    o=obj(name,mesh,parent)
    o['grain']=grain
    return o
def box(g,name,x,X,y,Y,z,Z,grain='z',mat=wood):
    assert X>x and Y>y and Z>z,name
    return part(g,name,[(a,c,d) for d in (z,Z) for a,c in [(x,y),(X,y),(X,Y),(x,Y)]],
        [(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,(i+1)%4+4,i+4) for i in range(4)],grain,mat)

# Mortised frame and panel construction. Each face is a continuous stepped profile.
for x,X in [(-.416,-.301),(-.048,.048),(.301,.416)]:
    box(leaf,'Stile',x,X,-.024,.024,.009,2.155)
for side in [-1,1]:
    x,X=sorted([side*.048,side*.301])
    for z,Z in [(.009,.202),(.913,1.092),(1.766,1.884),(2.053,2.155)]:
        box(leaf,'Rail',x,X,-.024,.024,z,Z,'x')
    for z,Z in [(.202,.913),(1.092,1.766),(1.884,2.053)]:
        profile=[(0,.023),(.004,.023),(.006,.021),(.007,.018),(.010,.017),
                 (.014,.011),(.016,.009),(.019,.009),(.020,.012),(.031,.016),(.033,.0165)]
        v=[]; f=[]
        for sign in [-1,1]:
            for j,(d,h) in enumerate(profile):
                k=len(v)
                v.extend((a,sign*h,c) for a,c in [(x+d,z+d),(X-d,z+d),(X-d,Z-d),(x+d,Z-d)])
                if j:
                    f.extend((k+i-4,k+(i+1)%4-4,k+(i+1)%4,k+i) for i in range(4))
            f.append(tuple(range(k,k+4)))
        l=len(profile)*4
        f.extend((i,(i+1)%4,l+(i+1)%4,l+i) for i in range(4))
        part(leaf,'RaisedPanel',v,f)

def medallion(x,y,z,sign):
    profile=[(.036,0),(.036,.002),(.033,.005),(.031,.005),(.028,.002),
             (.026,.001),(.023,.001),(.019,.004),(.016,.008),(.012,.009),(.008,.008)]
    v=[]; f=[]; n=32
    for j,(r,h) in enumerate(profile):
        k=len(v)
        for i in range(n):
            a=2*math.pi*i/n
            v.append((x+r*math.cos(a),y+sign*h,z+r*math.sin(a)))
            if j: f.append((k+i-n,k+(i+1)%n-n,k+(i+1)%n,k+i))
    f.extend([tuple(range(n)),tuple(range(k,k+n))])
    part(frame,'TurnedRosette',v,f)
for s in [-1,1]:
    def trim(name,x,X,y,Y,z,Z):
        box(frame,name,*sorted((x*s,X*s)),y,Y,z,Z)
    trim('Jamb',.420,.464,-.024,.154,0,2.16)
    trim('Rebate',.405,.420,.027,.046,0,2.143)
    for back in [False,True]:
        def depth(a,c):
            return (.15+a,.15+c) if back else (-c,-a)
        for x,X,h in [(.438,.532,.038),(.439,.45,.045),(.454,.459,.041),
                      (.466,.471,.041),(.482,.487,.041),(.498,.503,.041),(.512,.52,.044),(.522,.532,.048)]:
            trim('FlutedCasing',x,X,*depth(.037 if x!=.438 else .0,h),.159,2.18)
            if s==1:
                box(frame,'Lintel',-.431,.431,*depth(.037 if x!=.438 else .0,h),
                    2.165+x-.438,2.165+X-.438,'x')
        for z,Z,c in [(0,.159,.105),(2.18,2.288,2.234)]:
            trim('CornerBlock',.431,.539,*depth(.0,.051),z,Z)
            trim('RaisedBlock',.435,.535,*depth(.051,.055),z+.004,Z-.004)
            medallion(.485*s,.205 if back else -.055,c,1 if back else -1)
        for z,Z,h in [(0,.104,.025),(.035,.041,.031),(.082,.091,.033),(.099,.11,.029)]:
            box(entry,'Baseboard',*sorted([s*.539,s*5]),*depth(.0 if h==.025 else .023,h),z,Z,'x')
    box(entry,'Surround',*sorted([s*.46,s*5]),0,.15,0,4,'z',wall)
box(frame,'Head',-.464,.464,-.024,.154,2.16,2.205,'x')
box(frame,'HeadStop',-.420,.420,.027,.046,2.143,2.16,'x')
box(entry,'Above',-.46,.46,0,.15,2.205,4,'x',wall)
box(entry,'Sill',-.42,.42,-.055,.205,0,.003,'x')
box(entry,'Subfloor',-5,5,-6,.45,-.06,-.018,'x',wall)
for j in range(52):
    y=.448-j*.124
    x=-5
    while x<4.999:
        X=min(5,x+rng.uniform(.45,1.55) if x==-5 else x+rng.uniform(1.4,2.45))
        if 5-X<.1: X=5
        box(entry,'Floorboard',x,X-.0007,y-.1235,y,-.018,0,'x')
        x=X

def finish(o,bevel):
    mesh=o.data
    bm=bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert all(e.is_manifold for e in bm.edges),o.name
    bm.to_mesh(mesh); bm.free()
    mesh.update()
    uv=mesh.uv_layers.active or mesh.uv_layers.new()
    u,v=rng.random(),rng.random()
    axis='xyz'.index(o.get('grain','z'))
    for p in mesh.polygons:
        normal=max(range(3),key=lambda i:abs(p.normal[i]))
        along=axis if normal!=axis else (axis+1)%3
        across=3-normal-along
        for i in p.loop_indices:
            co=mesh.vertices[mesh.loops[i].vertex_index].co
            uv.data[i].uv=(u+co[across]/.65,v+co[along]/1.6)
    if bevel:
        mod=o.modifiers.new('Eased edges','BEVEL')
        mod.width=bevel
        mod.segments=1 if o.name.startswith(('Fluted','Lintel','Baseboard','CornerBlock','RaisedBlock')) else 2
        mod.harden_normals=True
        mod.limit_method='ANGLE'
        mod.angle_limit=.52
        mod.use_clamp_overlap=True
for o in list(scene.objects):
    if o.type=='MESH':
        finish(o,0 if o.name.startswith(('Turned','RaisedPanel','Surround','Above','Subfloor')) else
               0 if o.name.startswith('Floorboard') else .001)
hardware.build(brass,dark,leaf,frame)
for o in list(scene.objects):
    if o.type=='MESH' and 'grain' not in o:
        finish(o,0)
def select(objects):
    b.ops.object.select_all(action='DESELECT')
    for o in objects: o.select_set(True)
    b.context.view_layer.objects.active=objects[0]
def export(asset,objects):
    select(objects)
    path=root/f'public/models/{asset}.glb'
    assert 'FINISHED' in b.ops.export_scene.gltf(filepath=str(path),use_selection=True,
        export_format='GLB',export_apply=True,export_yup=True,export_image_format='JPEG',export_jpeg_quality=84)
    print(asset,path.stat().st_size,flush=True)
hinge=Vector((.418,-.031,0))
leaf.location=hinge
for o in leaf.children: o.location-=hinge
b.context.view_layer.update()
b.ops.wm.save_as_mainfile(filepath=str(root/'assets-source/blender/Entrance.blend'))
# Collapse static geometry by material and motion group for the runtime copy.
for group in (leaf,frame,entry):
    for mat in (wood,brass,dark,wall):
        objects=[o for o in group.children if o.type=='MESH' and o.data.materials[0]==mat]
        if not objects: continue
        select(objects)
        b.ops.object.convert(target='MESH')
        if len(objects)>1: b.ops.object.join()
        b.context.object.name=group.name+'_'+mat.name.split('_')[1]
export('ENT-01',[leaf,frame,*leaf.children,*frame.children])
export('ENT-02',[entry,*entry.children])
