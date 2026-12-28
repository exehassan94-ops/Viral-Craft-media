"""Turned brass fittings for ENT-01. Profiles and locations below are in mm."""
from math import cos, sin, pi, tau

import bpy
from mathutils import Vector


def _shell(name, material, parent, rings):
    """Closed loft with planar ends and smooth sides, wound along the axis."""
    n = len(rings[0])
    last = (len(rings)-1)*n
    verts = [p * 0.001 for ring in rings for p in ring]
    faces = [tuple(reversed(range(n))), tuple(range(last, last+n))]
    for k in range(0, last, n):
        for i in range(n):
            a, b = k+i, k+(i+1) % n
            faces.append((a, b, b+n, a+n))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(material)
    for face in mesh.polygons:
        face.use_smooth = face.index >= 2
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.parent = parent


def _turn(name, mat, parent, origin, axis, profile, n):
    origin, axis = Vector(origin), Vector(axis)
    u = Vector((0, 1, 0)) if axis.x else Vector((1, 0, 0))
    v = axis.cross(u)
    rim = [cos(tau*i/n)*u + sin(tau*i/n)*v for i in range(n)]
    _shell(name, mat, parent, [[origin + d*axis + r*p for p in rim]
                               for d, r in profile])


def _plate(name, mat, parent, origin, sign, width, height, radius, depth):
    # Edge hardware faces outward along signed X.
    rings = []
    bevel = min(depth*0.35, radius*0.35)
    for d, inset in ((-0.08, 0), (depth-bevel, 0), (depth, bevel)):
        ring = []
        for k, (u, v) in enumerate(((1,1), (-1,1), (-1,-1), (1,-1))):
            for i in range(5):
                angle = (k+i/4)*pi/2
                y = u*(width/2-radius) + cos(angle)*(radius-inset)
                z = v*(height/2-radius) + sin(angle)*(radius-inset)
                ring.append(Vector(origin)+Vector((sign*d, sign*y, z)))
        rings.append(ring)
    _shell(name, mat, parent, rings)


def _lever(brass, parent, side):
    # Oval grip sweeps up into a curled, downturned return.
    profile = [
        (-8,0,2), (-7,0,5), (-4,0,7), (0,0,8.5), (5,0,8.2),
        (10,-0.5,6.6), (14,-1,5.3), (16,-1.4,5.3), (17,-1.6,6.6),
        (19,-2,6.8), (20,-2.2,5.4), (24,-3.1,5.1), (31,-5,5.6),
        (40,-6.4,6.3), (48,-6.4,6.9), (56,-5.1,7), (66,-1.8,7.2),
        (77,2.7,7.4), (87,5.8,7.6), (95,6.7,7.8), (101,6.2,8),
        (106,4.3,7.8), (110,1,7.1), (112,-3,5.9), (112,-7,4.7),
        (110,-10,3.3), (107,-11,2.1), (105,-10.6,1)]
    centers = [Vector((-357+x, side*(77-0.00065*x*x), 1020+z))
               for x, z, _ in profile]
    rings = []
    for i, (_, _, r) in enumerate(profile):
        tangent = (centers[min(i+1,len(centers)-1)]-centers[max(i-1,0)]).normalized()
        v = tangent.cross(Vector((0,1,0))).normalized()
        u = v.cross(tangent)
        rings.append([centers[i]+r*(cos(tau*k/16)*u + 0.84*sin(tau*k/16)*v)
                      for k in range(16)])
    _shell("ENT-01_Lever", brass, parent, rings)


def build(brass, dark, leaf, frame):
    """Attach moving hardware to leaf and stationary hardware to frame."""
    for side in (-1, 1):
        base = (-357, side*24, 1020)
        axis = (0, side, 0)
        _turn("ENT-01_Rose", brass, leaf, base, axis, [
            (-0.2,33), (0.6,34.5), (2,35), (3.5,34.6), (4.5,33.6),
            (5,32), (5.2,30.5), (4.6,29.8), (4.8,29), (6,28.4),
            (7,27), (7.7,25), (8.4,20), (9.5,17), (11,15),
            (12,14), (12.3,12)], 40)
        _turn("ENT-01_Spindle", brass, leaf, base, axis, [
            (11.8,11), (12.5,13.5), (14,14.5), (16,14), (17,12),
            (18,11), (21,10), (26,8), (31,7), (35,7), (38,8),
            (39,9.6), (41,10), (42,9), (43,7), (50,6.5)], 24)
        _lever(brass, leaf, side)

    for parent, x, sign in ((leaf,-416,-1), (frame,-420,1)):
        _plate("ENT-01_Faceplate", brass, parent, (x,0,1020), sign, 24,74,6,0.85)
        _plate("ENT-01_Recess", dark, parent, (x+0.84*sign,0,1020), sign, 15,27,2,0.2)
        if parent == leaf:
            _plate("ENT-01_Latch", brass, parent, (x+sign,0,1020), sign, 12,23,2,0.32)
        for z in (994,1046):
            _turn("ENT-01_Screw", brass, parent, (x,0,z), (sign,0,0),
                  [(0.8,3.2),(1.15,3),(1.32,2.4)], 12)
            _plate("ENT-01_Slot", dark, parent, (x+1.31*sign,0,z), sign, 4,0.68,0.27,0.12)

    for z in (340,1080,1860):
        for parent, x, sign in ((leaf,416,1), (frame,420,-1)):
            _plate("ENT-01_HingePlate", brass, parent, (x,-3,z), sign, 43,99,2,1)
            for dz in (-31,0,31):
                _turn("ENT-01_Fixing", brass, parent, (x,1,z+dz), (sign,0,0),
                      [(0.9,3.8),(1.3,3.5),(1.45,2.8)], 12)
        for i in range(5):
            _turn("ENT-01_Knuckle", brass, frame, (418,-31,z-50+i*20), (0,0,1),
                  [(0,5.8),(0.6,6.5),(19.4,6.5),(19.94,5.8)], 18)
        for side in (-1,1):
            _turn("ENT-01_Pin", brass, frame, (418,-31,z+50.04*side), (0,0,side),
                  [(0,5.5),(0.5,6.5),(2.5,6.5),(3.5,5.6),(4.2,3.5)], 18)
