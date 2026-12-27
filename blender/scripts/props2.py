"""Подвижные предметы главы 2 одним файлом props2.glb. Названия материалов те же, что в помещениях."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pl import *
reset(); NM = MN + ['bag', 'glass', 'dyn', 'led_r', 'led_g', 'led_w']; IX = {k: i for i, k in enumerate(NM)}; OB = []; I = Matrix()
class Z(Zone):
    def __init__(s): s.vl = P(); s.col = []; s.z0 = 0; s.gl = P(); s.em = {}; s.emis = {}; s.mk = {}
MS = [bpy.data.materials.get(k) or (bmat(k) if k in MATS else mat(k, (1, 1, 1), .5)) for k in NM]
def done(name, z, dist=.12, rays=14):
    p = z.vl; undup(p); us = sorted(set(p.M)); o = p.obj(name, [MS[k] for k in us]); o.data.polygons.foreach_set('material_index', np.array([us.index(k) for k in p.M], np.int32)); o.data.set_sharp_from_angle(angle=math.radians(38))
    if rays: ao([o], dist, rays)
    OB.append(o); return o
def plane(z, M, w, h, m='dyn', col=(1, 1, 1)): z.vl.add([(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [(0, 1, 2, 3)], [(0, 0), (1, 0), (1, 1), (0, 1)], col, IX[m], M)
def pl2(name, w, h, M=I): z = Z(); plane(z, M, w, h); return done(name, z, rays=0)
CH = '#b9bcc0'
# ---- лифт: створка с окошком, кнопка, камертон
z = Z(); bx(z, TM(0, 0, .55), (0, 0, 0), (1.02, .05, 1.10), '#9a9da0', 'metal', .006); bx(z, TM(0, 0, 2.12), (0, 0, 0), (1.02, .05, .48), '#9a9da0', 'metal', .006); [bx(z, TM(s * .335, 0, 1.49), (0, 0, 0), (.35, .05, .80), '#9a9da0', 'metal', .006) for s in (-1, 1)]; [bx(z, TM(0, s * .027, 1.49), c, q, '#5c5f62', 'metal', .004) for s in (-1, 1) for c, q in (((-.17, 0, 0), (.03, .012, .84)), ((.17, 0, 0), (.03, .012, .84)), ((0, 0, .41), (.36, .012, .03)), ((0, 0, -.41), (.36, .012, .03)))]; plane(z, TM(0, 0, 1.49), .32, .80, 'glass'); [bx(z, TM(s * .505, 0, 1.18), (0, 0, 0), (.02, .06, 2.34), '#1c1c1d', 'rubber', .004) for s in (-1, 1)]; [bx(z, TM(0, s * .028, .52), (0, 0, dz), (.90, .008, .02), '#7a7d80', 'metal', .003) for s in (-1, 1) for dz in (-.3, 0, .3)]; done('ldoor', z)
z = Z(); la(z, Rm(math.pi / 2), [(.001, .016), (.030, .016), (.034, .010), (.034, 0), (.001, 0)], '#d8d2c0', 'plastic', 20); done('lbtn', z, .03)
def camerton(z, M=I): tb(z, M, [(0, 0, -.13), (0, 0, -.05)], .0075, '#6a4a2c', 'wood', 8, 2); la(z, M @ TM(0, 0, -.14), [(.001, 0), (.010, .003), (.010, .010), (.001, .014)], CH, 'chrome', 10); la(z, M @ TM(0, 0, -.055), [(.001, 0), (.0095, 0), (.0095, .02), (.006, .035), (.001, .035)], CH, 'chrome', 10); [bx(z, M, (s * .0165, 0, .075), (.0095, .012, .15), CH, 'chrome', .002) for s in (-1, 1)]; tb(z, M, [(-.0165, 0, .004), (-.013, 0, -.012), (0, 0, -.018), (.013, 0, -.012), (.0165, 0, .004)], .0062, CH, 'chrome', 8, 12)
z = Z(); camerton(z); done('camerton', z, .04)
z = Z(); la(z, Rm(math.pi / 2), [(.001, .03), (.012, .03), (.018, .02), (.018, 0), (.001, 0)], '#b8902a', 'chrome', 14); bx(z, I, (0, -.045, 0), (.030, .004, .044), '#b8902a', 'chrome', .002); tb(z, I, [(0, -.045, -.02), (0, -.05, -.06), (.02, -.05, -.09)], .003, '#7a1510', n=6); done('key3', z, .03)
# ---- «Депо»: стрелка, съёмная рукоятка, билет, фонарь семафора
z = Z(); bx(z, I, (0, 0, .06), (.40, .30, .12), '#3a3c3e', 'metal', .012); bx(z, I, (0, 0, .20), (.12, .20, .20), '#c9932a', 'metal', .01); [bx(z, I, (s * .075, 0, .26), (.02, .16, .12), '#5a5d60', 'metal', .004) for s in (-1, 1)]; tb(z, I, [(0, .12, .10), (0, .6, .06), (0, 1.0, .05)], .02, '#4a4c4e', 'metal', 6, 3); done('sw_base', z)
z = Z(); tb(z, I, [(0, 0, 0), (0, 0, .10)], .024, '#5a5d60', 'metal', 10, 2); done('sw_stub', z)
z = Z(); tb(z, I, [(0, 0, -.02), (0, 0, .62)], .017, '#b3261d', 'metal', 10, 2); tb(z, I, [(0, 0, .60), (0, 0, .78)], .026, '#1a1a1b', 'rubber', 10, 2); la(z, I, [(.001, -.03), (.028, -.03), (.028, .08), (.001, .08)], '#77797c', 'chrome', 12); done('sw_arm', z, .06)
pl2('ticket', .105, .06); z = Z(); bx(z, I, (0, 0, 0), (.20, .12, .26), '#c5281c', 'metal', .012); bx(z, I, (0, -.062, .085), (.13, .01, .012), '#101010', 'plastic', .001); bx(z, I, (0, -.05, .15), (.22, .15, .05), '#8a1a14', 'metal', .01); done('punch', z)
z = Z(); bx(z, I, (0, 0, 0), (1.2, .10, .10), '#c5281c', 'metal', .01); [bx(z, I, (-.45 + i * .3, 0, 0), (.15, .104, .104), '#e8e2d0', 'metal', .01) for i in range(4)]; done('bar12', z, rays=0)
z = Z(); bx(z, I, (0, 0, 0), (.34, .22, .26), '#c9a24a', 'wood', .008); bx(z, I, (0, 0, .13), (.35, .23, .03), '#8a5a2a', 'wood', .006); bx(z, I, (0, -.115, .02), (.06, .01, .05), CH, 'chrome', .002); done('box1', z)
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'props2_more.py'), encoding='utf-8').read()) if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'props2_more.py')) else None
export_glb(A + '/models/props2.glb', OB, export_vertex_color='ACTIVE', export_active_vertex_color_when_no_material=True); log(sum(tris(o) for o in OB), len(OB))
if 'pic' in sys.argv:
    only = [a for a in sys.argv[sys.argv.index('--') + 1:] if a != 'pic']; x = 0
    for o in OB:
        if only and o.name not in only: o.hide_render = True; continue
        w = max(.12, o.dimensions.x); o.location = (x + w / 2, 0, -min(v.co.z for v in o.data.vertices)); x += w + .10
    light('AREA', (x / 2 - 1, -3, 3), 130, (1, .95, .88), (x / 2, 0, .4), 1.5); light('AREA', (x + 1, 1, 2), 60, (.6, .7, 1), (x / 2, 0, .4), 1); world((.1, .1, .12)); mesh('fl', [(-9, -9, 0), (9 + x, -9, 0), (9 + x, 9, 0), (-9, 9, 0)], [(0, 1, 2, 3)], None, [mat('fl', (.12, .12, .12))]); camera((x / 2, -x * 1.05, x * .38), (x / 2, 0, x * .10), 40); render(OUT + '/props2.png', (1500, 700), 32)
