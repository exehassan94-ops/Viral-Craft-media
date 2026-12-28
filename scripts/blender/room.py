"""Phase 1B. Build the independent shell in the entrance's metre coordinate system."""
import bpy as b, bmesh, numpy as np
from mathutils import Vector
from pathlib import Path
from math import sin,cos,pi
root=Path.cwd()
b.ops.wm.read_factory_settings(use_empty=True)
b.context.preferences.filepaths.save_version=0
s=b.context.scene
s.unit_settings.system='METRIC'
tex=root/'assets-source/textures/ROOM-01'
tex.mkdir(exist_ok=True)
random=np.random.default_rng(117)

def finish(name,rgb,rough,metal=0,grain=0):
    m=b.data.materials.new('ROOM-01_'+name)
    m.use_nodes=True
    tree=m.node_tree
    p=tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(*rgb,1)
    p.inputs['Roughness'].default_value=rough
    p.inputs['Metallic'].default_value=metal
    m.diffuse_color=(*rgb,1)
    if grain:
        # Periodic fine aggregate plus low frequency mineral variation.
        n=512
        k=np.fft.fftfreq(n)*n
        rad=k[:,None]**2+k[None,:]**2
        def field(cut):
            a=np.fft.ifft2(np.fft.fft2(random.normal(size=(n,n)))/(rad+cut**2)).real
            return a/a.std()
        pattern=(.48*field(3)+.31*field(22)+.36*field(101)+.45*random.normal(size=(n,n)))
        data=np.ones((n,n,4),np.float32)
        data[:,:,:3]=np.clip((1+pattern[:,:,None]*grain)*np.array(rgb),0,1)**(1/2.2)
        im=b.data.images.new(name,width=n,height=n,alpha=False)
        im.pixels.foreach_set(data.ravel())
        im.filepath_raw=str(tex/(name+'.png'))
        im.file_format='PNG'
        im.save()
        im.pack()
        node=tree.nodes.new('ShaderNodeTexImage')
        node.image=im
        node.location=(-500,260)
        tree.links.new(node.outputs[0],p.inputs['Base Color'])
    return m

plaster=finish('Cement',(.134,.132,.131),.72,grain=.064)
stone=finish('Basalt',(.032,.032,.034),.255,grain=.15)
rail=finish('Graphite',(.032,.031,.032),.44,.36)
black=finish('Reveal',(.009,.0085,.009),.76)
oxide=finish('Oxide',(.405,.026,.014),.45,.15)
felt=finish('Acoustic',(.071,.068,.067),.91)
lining=finish('Garnet',(.128,.013,.009),.59)
def solid(label,points,offset,mat,ease=0):
    n=len(points)
    vertices=points+[tuple(Vector(v)+Vector(offset)) for v in points]
    faces=[tuple(range(n)),tuple(range(n,2*n))]
    faces.extend((i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n))
    mesh=b.data.meshes.new(label)
    mesh.from_pydata(vertices,[],faces)
    bm=bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert bm.calc_volume(signed=True)>0 and all(e.is_manifold for e in bm.edges)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    uv=mesh.uv_layers.new()
    start=random.random(2)
    for face in mesh.polygons:
        a,c=sorted(range(3),key=lambda i:abs(face.normal[i]))[:2]
        for i in face.loop_indices:
            v=mesh.vertices[mesh.loops[i].vertex_index].co
            uv.data[i].uv=(v[a]/1.35+start[0],v[c]/1.35+start[1])
    ob=b.data.objects.new('ROOM-01_'+label,mesh)
    s.collection.objects.link(ob)
    mesh.materials.append(mat)
    if ease:
        mod=ob.modifiers.new('Edge radius','BEVEL')
        mod.width=ease
        mod.segments=1
        mod.harden_normals=True
def box(label,x,X,y,Y,z,Z,mat,ease=0):
    assert X>x and Y>y and Z>z
    solid(label,[(x,y,z),(X,y,z),(X,Y,z),(x,Y,z)],(0,0,Z-z),mat,ease)

# Preserve the walnut landing. A flush transition covers the subfloor return.
L,R,F,B=-1.6,3.2,.15,4.65
box('Transition',L,R,.448,.470,-.016,0,rail,.0006)
box('Grout',L,R,.47,B,-.068,-.002,black)
for i in range(6):
    for j in range(6):
        x=L+i*.8
        y=.47+j*.8
        box('Tile',x+.001,x+.799,y+.001,min(B,y+.8)-.001,-.018,0,stone,.0008)
box('Canopy',L,R,F,B,2.80,2.89,black)
for i in range(6):
    for j in range(5):
        x=L+i*.8
        y=F+j*.9
        box('Ceiling',x+.012,x+.788,y+.012,y+.888,2.784,2.8,felt,.002)
    if i: box('Spine',x-.009,x+.009,F,B,2.771,2.80,rail,.002)
for j in range(1,5):
    y=F+j*.9
    for i in range(6):
        x=L+i*.8
        box('Grid',x+.009,x+.791,y-.009,y+.009,2.771,2.8,rail,.002)

# Each wall uses horizontal u, vertical z and depth d pointing out of room.
def wall(side,length,breaks):
    def point(u,z,d):
        if side=='North': return (L+u,B+d,z)
        if side=='East': return (R+d,B-u,z)
        return (L-d,F+u,z)
    def piece(name,poly,d,D,mat,ease=.001):
        solid(side+'_'+name,[point(u,z,d) for u,z in poly],
              Vector(point(0,0,D))-Vector(point(0,0,d)),mat,ease)
    def rect(name,u,v,z,Z,d,D,mat,e=.001):
        piece(name,[(u,z),(v,z),(v,Z),(u,Z)],d,D,mat,e)
    end=2.96 if side=='East' else length
    spans=[(0,end),(4.04,length)] if side=='East' else [(0,end)]
    for a,c in spans:
        rect('Backer',a,c,0,2.80,.022,.12,black,0)
    if side=='East':
        # Empty architectural recess, no shelves or contents.
        rect('Soffit',2.96,4.04,2.36,2.80,.022,.12,black,0)
        rect('SoffitFace',2.96,4.04,2.36,2.72,0,.022,plaster)
        rect('Inset',2.96,4.04,0,2.36,.296,.334,lining)
        for h in (2.96,4.012):
            rect('Return',h,h+.028,0,2.36,-.008,.296,rail)
        for z in (0,2.332):
            rect('Return',2.988,4.012,z,z+.028,-.008,.296,rail)
        rect('Pier',4.04,length,.16,2.72,0,.022,plaster)
    for a,c in spans:
        rect('Plinth',a+(.014 if side=='North' else 0),c-(.014 if side=='North' else 0),0,.125,-.014,.022,rail,.002)
        rect('LowerInset',a,c,.125,.16,.009,.022,black)
        rect('LowerBand',a,c,.134,.154,.002,.009,oxide)
    rect('UpperInset',0,length,2.72,2.8,.012,.022,black)
    rect('UpperBand',0,length,2.725,2.761,.001,.012,oxide)
    cut=.065 if side=='North' else 0
    rect('Cornice',cut,length-cut,2.761,2.77,-.065,.012,rail)
    # Offset the panel edges to leave real narrow shadow joints.
    def panel(poly):
        pts=list(map(Vector,poly))
        inset=[]
        for i,p in enumerate(pts):
            a=(p-pts[i-1]).normalized()
            c=(pts[(i+1)%len(pts)]-p).normalized()
            n=Vector((-a.y-c.y,a.x+c.x))
            inset.append(p+n*.002/(1+a.dot(c)))
        piece('CastPanel',inset,0,.022,plaster,.0013)
    for i,(u,v) in enumerate(zip(breaks,breaks[1:])):
        mid=(u+v)/2
        if i%2:
            panel([(u,.16),(v,.16),(v,2.72),(u,2.72)])
        else:
            panel([(u,.16),(v,.16),(v,.76),(v-.17,.76),(mid,1.24),(u+.17,.76),(u,.76)])
            panel([(u,.76),(u+.17,.76),(mid,1.24),(mid,1.64),(u+.17,2.12),(u,2.12)])
            panel([(mid,1.24),(v-.17,.76),(v,.76),(v,2.12),(v-.17,2.12),(mid,1.64)])
            panel([(u,2.12),(u+.17,2.12),(mid,1.64),(v-.17,2.12),(v,2.12),(v,2.72),(u,2.72)])
wall('North',4.8,[0,1.46,2.26,3.76,4.8])
wall('West',4.5,[0,1.5,2.4,3.7,4.5])
wall('East',4.5,[0,1.34,2.96])
b.ops.wm.save_as_mainfile(filepath=str(root/'assets-source/blender/ROOM-01.blend'))
for mat in (plaster,stone,rail,black,oxide,felt,lining):
    b.ops.object.select_all(action='DESELECT')
    group=[o for o in s.objects if o.data.materials[0]==mat]
    for o in group: o.select_set(True)
    b.context.view_layer.objects.active=group[0]
    b.ops.object.convert(target='MESH')
    if len(group)>1:b.ops.object.join()
    b.context.object.name=mat.name
    b.context.object.data.name=mat.name
b.ops.export_scene.gltf(filepath=str(root/'public/models/ROOM-01.glb'),export_format='GLB',
    export_yup=True,export_apply=True,export_image_format='JPEG',export_jpeg_quality=88)
