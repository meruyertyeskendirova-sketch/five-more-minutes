"""Сборка злодеев-машин из деталей: каждая подвижная часть — отдельный объект со своим центром вращения."""
from pl import *
class Mob:
    def __init__(s, file, extra=()):
        reset(); s.file = file; s.NM = MN + ['bag', 'glass', 'dyn', 'led_r', 'led_g', 'led_w', 'lamp'] + list(extra); s.IX = {k: i for i, k in enumerate(s.NM)}; s.OB = []; s.MS = [bpy.data.materials.get(k) or (bmat(k) if k in MATS else mat(k, (1, 1, 1), .4)) for k in s.NM]
    def z(s):
        class Z(Zone):
            def __init__(q): q.vl = P(); q.col = []; q.z0 = 0; q.gl = P(); q.em = {}; q.emis = {}; q.mk = {}
        return Z()
    def done(s, name, z, loc=(0, 0, 0), ang=38):
        p = z.vl; undup(p); us = sorted(set(p.M)); o = p.obj(name, [s.MS[k] for k in us]); o.data.polygons.foreach_set('material_index', np.array([us.index(k) for k in p.M], np.int32)); o.data.set_sharp_from_angle(angle=math.radians(ang)); o.location = loc; s.OB.append(o); return o
    def m(s, z, a, b): # все грани, добавленные с материалом-заглушкой a, получают материал b
        z.vl.M = [s.IX[b] if k == a else k for k in z.vl.M]
    def ao(s, groups=None, dist=.3, rays=18):
        bpy.context.view_layer.update()
        for g in groups or [s.OB]: ao(g, dist, rays)
    def save(s): export_glb(A + '/models/%s.glb' % s.file, s.OB, export_vertex_color='ACTIVE', export_active_vertex_color_when_no_material=True); log(s.file, sum(tris(o) for o in s.OB), 'треуг.', len(s.OB), 'частей')
    def pic(s, name, cams, size=(900, 700), spp=32, exposure=1.0):
        light('AREA', (-3, -5, 5), 420, (1, .93, .82), (0, 0, 1), 2); light('AREA', (4, 1, 3), 160, (.6, .72, 1), (0, 0, 1), 1.5); light('AREA', (0, 4, 4), 120, (1, .8, .6), (0, 0, 1), 1.5); world((.10, .10, .12)); mesh('fl', [(-29, -29, 0), (29, -29, 0), (29, 29, 0), (-29, 29, 0)], [(0, 1, 2, 3)], None, [mat('fl', (.10, .10, .10))])
        for i, (c, t, l) in enumerate(cams): camera(c, t, l); render(OUT + "/%s_%d.png" % (name, i), size, spp, exposure=exposure)
