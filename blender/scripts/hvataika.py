"""ХВАТАЙКА — ком игрушек, которых никто не выиграл: тележка, клешня, тело, лицо, хвосты."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
PAL = ['#d692a6', '#86a9c6', '#dcbf72', '#d8d1c2', '#8d6546', '#93bfa6', '#a893c2', '#c96f5a', '#e3b9a0', '#6f7f95']
def toy(kind, c, c2):
    p = P(); dk = L_('#1b1512'); th = L_('#3a2b22')
    if kind == 'duck': c = L_('#dcb84a'); c2 = L_('#c97a35')
    ellip(p, (0, 0, 0), (.085, .072, .10), c, seg=13, ring=8); ellip(p, (0, -.052, -.01), (.055, .028, .07), c2, nz=.02, seg=11, ring=7)
    ellip(p, (0, -.01, .155), (.078, .070, .070), c, seg=14, ring=9); 
    if kind == 'duck':
        ellip(p, (0, -.082, .145), (.036, .036, .013), c2, seg=10, ring=6); ellip(p, (0, -.078, .131), (.030, .028, .009), c2 * .8, seg=10, ring=6)
        for s in (-1, 1): ellip(p, (s * .088, .01, .015), (.018, .05, .045), c * .92, (0, s * .3, 0), 12, 8); ellip(p, (s * .045, -.07, -.095), (.034, .055, .012), c2, (0, 0, -s * .3), 9, 6)
    else:
        ellip(p, (0, -.068, .138), (.036, .030, .027), c2, seg=10, ring=6)
        for s in (-1, 1):
            ellip(p, (s * .098, -.03, .035), (.028, .028, .066), c, (-.5, s * .9, 0), 9, 6); ellip(p, (s * .056, -.068, -.086), (.034, .062, .035), c, (.1, 0, -s * .3), 9, 6); ellip(p, (s * .074, -.125, -.080), (.025, .008, .026), c2, (.1, 0, -s * .3), 8, 4, nz=0)
        ellip(p, (0, -.096, .152), (.012, .009, .009), dk, m=1, seg=8, ring=5, nz=0)
        tub(p, [(-.022, -.094, .124), (0, -.099, .131), (.022, -.094, .124)], .0022, th, 0, 4, 8); tub(p, [(0, -.099, .131), (0, -.098, .146)], .0022, th, 0, 4, 4)
    for s in (-1, 1):
        if kind == 'bear': ellip(p, (s * .060, .0, .212), (.030, .016, .030), c, seg=10, ring=6); ellip(p, (s * .060, -.012, .212), (.019, .010, .019), c2, seg=10, ring=6)
        if kind == 'bunny': f = rng.uniform(.0, .9); ellip(p, (s * (.040 + .03 * f), .005 - .03 * f, .275 - .05 * f), (.024, .013, .085), c, (.25 * f, s * (.15 + f), 0), 9, 7); ellip(p, (s * (.040 + .03 * f), -.006 - .03 * f, .275 - .05 * f), (.014, .008, .066), c2, (.25 * f, s * (.15 + f), 0), 10, 6)
        if kind == 'cat': ellip(p, (s * .050, 0, .218), (.026, .014, .038), c, (0, s * .35, 0), 10, 6)
        if kind == 'elephant': ellip(p, (s * .110, .015, .165), (.062, .013, .062), c, (0, 0, s * .4), 14, 8); ellip(p, (s * .112, .002, .165), (.045, .008, .045), c2, (0, 0, s * .4), 12, 6)
    if kind == 'elephant': tub(p, [(0, -.07, .15), (0, -.125, .12), (0, -.14, .06), (0, -.165, .035)], np.linspace(.026, .015, 12), c, 0, 10, 12)
    if kind in ('cat', 'bear'): tub(p, [(0, .06, -.06), (.02, .13, -.04), (.05, .16, .03)], .012 if kind == 'cat' else .018, c, 0, 8, 10)
    miss = rng.random() < .3
    for s in (-1, 1):
        if miss and s == 1: tub(p, [(.026, -.074, .172), (.036, -.086, .160), (.030, -.088, .135)], .002, th, 0, 4, 8); continue
        button(p, Matrix.Translation((s * .032, -.074, .176)) @ Rm(-.15, 0, -s * .35), .0175, dk)
    tub(p, [(0, -.077, .05), (0, -.080, 0), (0, -.066, -.06)], .0022, c2 * .7, 0, 4, 8)
    return p
def clump():
    p = P(); ellip(p, (0, 0, 0), (.36, .34, .38), L_('#4a3a34'), seg=28, ring=18, nz=.1); n = 27; kinds = ['bear', 'bunny', 'cat', 'elephant', 'duck', 'bear', 'bunny']
    for i in range(n):
        z = 1 - 2 * (i + .5) / n; a = i * 2.39996; d = Vector((math.sqrt(1 - z * z) * math.cos(a), math.sqrt(1 - z * z) * math.sin(a), z))
        if d.dot(Vector((0, -.86, -.5))) > .72: continue                      # место для лица
        c = L_(PAL[rng.integers(len(PAL))]) * rng.uniform(.6, .95); c2 = c * .55 + L_('#e6dcc8') * .4; t = toy(kinds[i % len(kinds)], c, c2); s = rng.uniform(.92, 1.45)
        q = (-d).to_track_quat('Y', 'Z').to_matrix().to_4x4(); M = Matrix.Translation(Vector((d.x * .40, d.y * .38, d.z * .42))) @ q @ Rm(rng.uniform(-.7, .7), rng.uniform(-3.1, 3.1), rng.uniform(-.5, .5)) @ Matrix.Scale(s, 4); p.merge(t, M)
    return p
def face():
    """лоскутная морда с пастью; центр в нуле, смотрит в -Y"""
    N, R = 64, 44; rm = 19; rx, ry, rz = .30, .24, .27; hw = 1.02; V = []; U = []; C = []; pc = rng.normal(size=(15, 3)); pc /= np.linalg.norm(pc, axis=1)[:, None]; cl = [L_(PAL[i % len(PAL)]) * rng.uniform(.65, .95) for i in range(15)]
    lat = np.zeros((R + 1, N + 1))
    def yc(l): t = min(abs(l) / hw, 1); return -.50 + .46 * t * t
    for r in range(R + 1):
        for k in range(N + 1):
            l = -math.pi + 2 * math.pi * k / N; c = yc(l) if abs(l) < hw else -.04 - .1 * min(1, abs(l) - hw); a = -math.pi / 2 + (c + math.pi / 2) * r / rm if r <= rm else c + (math.pi / 2 - c) * (r - rm) / (R - rm); lat[r, k] = a
            d = np.array((math.cos(a) * math.sin(l), -math.cos(a) * math.cos(l), math.sin(a))); w = 1 + .035 * math.sin(3 * l + 2 * a) + .03 * math.sin(5 * a + l); dd = np.sort(np.linalg.norm(pc - d, axis=1)); j = int(np.argmin(np.linalg.norm(pc - d, axis=1))); w -= .035 * float(np.exp(-((dd[1] - dd[0]) / .05) ** 2)); ch = .10 * math.exp(-((abs(l) - .72) ** 2 + (a + .10) ** 2) / .10); w += ch
            V.append(d * (rx, ry, rz) * w); U.append((k / N * 2 * math.pi * rx / .11, a * rz / .11)); C.append(cl[j] * (1 - .5 * float(np.exp(-((dd[1] - dd[0]) / .035) ** 2))))
    w = N + 1; ang = lambda k: -math.pi + 2 * math.pi * k / N; lip = [k for k in range(N + 1) if abs(ang(k)) < hw - .01]; up = {}
    for k in lip: up[k] = len(V); V.append(V[rm * w + k].copy()); U.append(U[rm * w + k]); C.append(C[rm * w + k])
    F = []; M = []
    for r in range(R):
        for k in range(N):
            a, b, c, d = r * w + k, r * w + k + 1, (r + 1) * w + k + 1, (r + 1) * w + k
            if r == rm: a = up.get(k, a); b = up.get(k + 1, b)
            F.append((a, b, c, d)); M.append(0)
    mo = {}
    for r in range(R + 1):
        for k in range(N + 1):
            l = ang(k); q = max(0, 1 - (abs(l) / hw) ** 2.2) if abs(l) < hw else 0; side = -1 if r <= rm else 1; g = math.exp(-abs(lat[r, k] - yc(l)) / (.55 if side < 0 else .42)); mo[r * w + k] = np.array((0, -.05 * q * g, (.085 if side > 0 else -.20) * q * g))
    for k in lip: l = ang(k); q = max(0, 1 - (abs(l) / hw) ** 2.2); mo[up[k]] = np.array((0, -.05 * q, .085 * q))
    loop = [up[k] for k in lip] + [rm * w + k for k in lip][::-1]; m = len(loop); rows = []
    for j in range(8):
        f = j / 7; row = []
        for i, vi in enumerate(loop): v = V[vi]; s = (1 - f) ** .8; row.append(len(V)); mo[len(V)] = mo[vi] * (1 - f) ** .8; V.append(np.array((v[0] * (.12 + .88 * s), v[1] + .004 + .30 * f, -.09 + (v[2] + .09) * s))); U.append((i / m * 8, f * 3)); C.append(L_('#6a1016') * (1 - .85 * f))
        rows.append(row)
    for j in range(7):
        for i in range(m): F.append((rows[j][i], rows[j][(i + 1) % m], rows[j + 1][(i + 1) % m], rows[j + 1][i])); M.append(2)
    p = P(); p.add(V, F, U, np.array(C), 0); p.M = M; D = np.zeros((0, 3)); D = np.array([mo.get(i, np.zeros(3)) for i in range(len(V))]); extra = []
    # зубцы молнии и иглы-клыки, едут вместе с губами
    q = P()
    for side, ids in ((1, [up[k] for k in lip]), (-1, [rm * w + k for k in lip])):
        for a, b in zip(ids[:-1], ids[1:]):
            for t in (.25, .75): c = V[a] * (1 - t) + V[b] * t; n0 = q.n; ellip(q, c + (0, -.004, .006 * side), (.0055, .009, .0055), (.62, .56, .42), seg=6, ring=4, m=3, nz=0); extra += [(D[a] * (1 - t) + D[b] * t)] * (q.n - n0)
        for i in range(2, len(ids) - 2, 2):
            v = V[ids[i]]; ln = rng.uniform(.055, .12) * (1 if side > 0 else .8); tip = v + np.array((rng.uniform(-.012, .012), .035, -side * ln)); n0 = q.n; VV, FF, UU = tube([v + (0, .010, 0), v * .5 + tip * .5 + (0, .012, 0), tip], [.0042, .0032, .0004], 6); q.add(VV, FF, UU, (.8, .8, .82), 3); extra += [D[ids[i]]] * (q.n - n0)
    base = p.n; Mq = q.M; p.add(np.concatenate(q.V), q.F, np.concatenate(q.U), np.concatenate(q.C), 3); D = np.vstack([D, np.array(extra)]); n1 = p.n
    dk = L_('#15100e'); T = BVHTree.FromPolygons([Vector(v) for v in V], F)
    def on(x, z, r):
        h = [T.ray_cast(Vector((x + r * a, -1, z + r * b)), Vector((0, 1, 0))) for a, b in ((0, 0), (.9, 0), (-.9, 0), (0, .9), (0, -.9))]; n = sum((q[1] for q in h), Vector()).normalized(); n = -n if n.y > 0 else n; c = sum((q[0] for q in h), Vector()) / 5; c += n * max((q[0] - c).dot(n) for q in h) * .8
        return Matrix.Translation(c) @ n.to_track_quat('-Y', 'Z').to_matrix().to_4x4()
    button(p, on(-.112, .070, .066), .066, L_('#a11d1d'), (.85, .8, .7), 28); button(p, on(.108, .078, .050), .050, dk, (.8, .75, .65), 28)
    ellip(p, (0, -.262, -.005), (.034, .024, .024), L_('#5a2a33'), seg=14, ring=9, m=0)
    ellip(p, (-.19, .02, .30), (.050, .024, .155), L_('#d692a6') * .75, (.1, -.35, 0), 14, 10); ellip(p, (-.19, -.004, .30), (.030, .014, .125), L_('#e3b9a0') * .7, (.1, -.35, 0), 12, 8); ellip(p, (.215, .02, .215), (.080, .034, .080), L_('#8d6546') * .8, (0, .3, 0), 14, 10); ellip(p, (.215, -.012, .215), (.05, .018, .05), L_('#d8d1c2') * .7, (0, .3, 0), 12, 8)
    for pts in ([(0, -.245, .10), (.02, -.21, .19), (.05, -.11, .262)], [(-.23, -.14, .10), (-.27, -.09, .0), (-.25, -.12, -.10)], [(.20, -.18, .02), (.262, -.11, .02), (.29, 0, .04)]): seam(p, pts, L_('#1c1512'))
    D = np.vstack([D, np.zeros((p.n - n1, 3))]); return p, D
CH, RU, BL = (.75, .75, .77), (.05, .05, .055), (.62, .08, .07)
def hub():
    p = P(); lathe(p, [(.001, .62), (.05, .62), (.055, .60), (.055, .52), (.12, .50), (.135, .48), (.135, .36), (.15, .35), (.15, .33), (.135, .32), (.10, .28), (.001, .28)], CH, 3)
    for k in range(9): th = np.linspace(0, 2 * math.pi, 21); V, F, U = tube(np.stack([.075 * np.cos(th), .075 * np.sin(th), .50 + .012 * k + .012 * th / 6.28], 1), .006, 6, cap=False); p.add(V, F, U, (.55, .55, .58), 3)
    lathe(p, [(.10, .47), (.137, .47), (.139, .455), (.139, .40), (.137, .385), (.10, .385)], BL, 1)
    for k in range(3): M = Rm(0, 0, k * 2 * math.pi / 3 + math.pi / 2); box(p, (.17, 0, .34), (.11, .045, .05), CH, 3, .006, M); lathe(p, [(.001, -.036), (.022, -.036), (.022, .036), (.001, .036)], (.4, .4, .42), 3, 14, M @ Matrix.Translation((.215, 0, .34)) @ Rm(math.pi / 2))
    M = Matrix.Translation((0, -.20, .42)) @ Rm(math.pi * .12); lathe(p, [(.03, .09), (.05, .09), (.055, .06), (.085, -.05), (.090, -.055), (.080, -.055), (.05, .05), (.001, .055)], RU, 3, 24, M); lathe(p, [(.001, .035), (.045, .035), (.03, .02), (.001, .012)], (1, .25, .45), 4, 20, M); box(p, (0, -.13, .47), (.03, .12, .03), CH, 3)
    return p
def prong():
    """зуб клешни: шарнир в нуле, наружу = +X, вниз = -Z"""
    p = P(); C = bez([(0, 0, 0), (.20, 0, .03), (.40, 0, -.16), (.46, 0, -.50), (.33, 0, -.86), (.10, 0, -1.06)], 40); T, N, B = frames(C); n = len(C); V = []; U = []; F = []; s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))])
    for i in range(n):
        t = i / (n - 1); wd = .042 + .012 * math.sin(math.pi * t) + (.026 * smooth(.80, .93, t)) - .045 * smooth(.94, 1, t); th = .026 - .016 * t; y = np.array((0, 1, 0)); o = np.cross(T[i], y)
        for a, b in ((-1, -.5), (-.75, -1), (.75, -1), (1, -.5), (1, .5), (.75, 1), (-.75, 1), (-1, .5), (-1, -.5)): V.append(C[i] + y * a * wd + o * b * th); U.append(((a + b * .3) * .1, s[i] * 3))
    for i in range(n - 1):
        for k in range(8): a = i * 9 + k; F.append((a, a + 1, a + 10, a + 9))
    F += [tuple(range(8))[::-1], tuple(range((n - 1) * 9, (n - 1) * 9 + 8))]; p.add(V, F, U, CH, 3)
    for i in (6, 13, 20): lathe(p, [(.001, -.026), (.010, -.026), (.010, .026), (.001, .026)], (.35, .35, .37), 3, 10, Matrix.Translation(C[i]) @ Matrix(np.stack([T[i], (0, 1, 0), np.cross(T[i], (0, 1, 0))], 1).tolist()).to_4x4())
    return p
def trolley():
    p = P(); box(p, (0, 0, .02), (.78, .46, .10), (.72, .12, .10), 1, .014); box(p, (0, 0, .11), (.40, .30, .10), (.35, .36, .38), 3, .012); lathe(p, [(.001, -.02), (.085, -.02), (.085, -.09), (.06, -.11), (.001, -.11)], CH, 3); box(p, (.24, 0, .13), (.12, .16, .12), (.12, .13, .14), 3, .01)
    for x in (-.30, .30):
        for y in (-.27, .27): lathe(p, [(.001, -.025), (.06, -.025), (.06, -.018), (.05, -.012), (.05, .012), (.06, .018), (.06, .025), (.001, .025)], (.5, .5, .52), 3, 20, Matrix.Translation((x, y, .05)) @ Rm(math.pi / 2))
    for i in range(6): box(p, (-.33 + i * .13, -.232, .02), (.06, .006, .08), (.85, .70, .12), 1, .002)
    for a in (-1, 1): lathe(p, [(.001, .0), (.03, 0), (.03, .03), (.02, .05), (.001, .055)], (1, .2, .15), 4, 14, Matrix.Translation((a * .30, 0, .07)))
    return p
def tail(): p = P(); c = np.array((1, 1, 1)); ellip(p, (0, 0, -.10), (.045, .042, .125), c, seg=14, ring=10); seam(p, [(0, -.043, -.02), (0, -.045, -.10), (0, -.040, -.18)], (.12, .09, .08), .03, .012); return p
def textures():
    h = 512; f = fnoise(h, h, 1.0, 1, lo=18, hi=170); g = fnoise(h, h, 1.9, 2, lo=2); a = .80 + .12 * f + .08 * g; save_img(np.repeat(np.clip(a, 0, 1)[..., None], 3, 2) * (1, .985, .96), A + '/tex/plush_c.webp', 85); save_img(normal_map(f * .0011 + g * .0012, .11 / h * 2), A + '/tex/plush_n.webp', 85)
    r = np.random.default_rng(4); s = blur((r.random((256, 256)) ** 3).astype(np.float32), .7); s = (s - s.min()) / (s.max() - s.min()); save_img(np.repeat(s[..., None], 3, 2), A + '/tex/fur.webp', 92)
    sc = fnoise(h, h, 1.3, 7, aniso=(.06, 1.0)); ru = smooth(.9, 1.9, fnoise(h, h, 1.7, 8)); c = (np.array([.86, .87, .89]) * (1 + .05 * sc[..., None])) * (1 - ru[..., None]) + hexc('#6b3a1c') * (1 + .25 * f[..., None]) * ru[..., None]; save_img(c, A + '/tex/chrome_c.webp', 85); orm = np.stack([np.ones((h, h)), np.clip(.20 + .07 * np.abs(sc) + .6 * ru, 0, 1), 1 - ru], -1); save_img(orm, A + '/tex/chrome_orm.webp', 85)
if __name__ == '__main__':
    what = sys.argv[-1]; reset(); textures(); T = A + '/tex/'; ms = [img_mat('plush', T + 'plush_c.webp', T + 'plush_n.webp', rough=.95), mat('button', rough=.3), mat('velvet', rough=.9), img_mat('chrome', T + 'chrome_c.webp', rough=.25), mat('lamp', (1, .3, .5), .3)]
    for m in ms:
        t = m.node_tree; b = bsdf(m); vc = t.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'Col'; q = NT(t)
        if m.name == 'chrome': b.inputs['Metallic'].default_value = 1
        old = b.inputs[0].links[0].from_socket if b.inputs[0].links else (1, 1, 1); t.links.new(q.mix(1, old, vc.outputs[0], 'MULTIPLY'), b.inputs[0])
    bsdf(ms[4]).inputs['Emission Color'].default_value = (1, .2, .4, 1); bsdf(ms[4]).inputs['Emission Strength'].default_value = 8
    body = clump().obj('hv_body', ms); fp, D = face(); fc = fp.obj('hv_face', ms); fc.shape_key_add(name='Basis'); k = fc.shape_key_add(name='open'); co = np.concatenate(fp.V) + D; k.data.foreach_set('co', co.astype(np.float32).ravel()); k.value = 0
    MF = Matrix.Translation((0, -.40, -.20)) @ Rm(math.radians(24)); fc.matrix_world = MF; hb = hub().obj('hv_hub', ms); hb.location.z = .12; pr = [prong().obj('hv_prong%d' % i, ms) for i in range(3)]
    for i, o in enumerate(pr): o.matrix_world = Rm(0, 0, i * 2 * math.pi / 3 + math.pi / 2 + math.pi / 3 * 0) @ Matrix.Translation((.215, 0, .46))
    tr = trolley().obj('hv_trolley', ms); tr.location.z = 2.2; tl = tail().obj('hv_tail', ms); tl.location = (2, 0, 0); bpy.context.view_layer.update(); ao([body, fc, hb]); ao(pr); ao([tr]); ao([tl]); log('tris', {o.name: tris(o) for o in [body, fc, hb, pr[0], tr, tl]})
    export_glb(A + '/models/hvataika.glb', [body, fc, hb, *pr, tr, tl], export_vertex_color='ACTIVE', export_active_vertex_color_when_no_material=True); save_blend('Хватайка.blend')
    if what == 'preview':
        k.value = .8; tl.hide_render = True
        for i in range(4):
            for j in range(5): o = tl.copy(); link(o); o.hide_render = False; a = i * 1.57 + .8; o.location = (.22 * math.cos(a) + .02 * j, .22 * math.sin(a), -.34 - j * .20); o.rotation_euler = (.1 * j, .05 * j * (i - 1.5), i); o.data = tl.data
        light('SPOT', (-1.3, -3.2, -1.2), 330, (1, .93, .82), (0, 0, 0), .05, 55, .6); light('AREA', (2.5, 1.5, 1.6), 70, (.35, .5, 1), (0, 0, 0), 1.2); light('AREA', (-2.4, 1.6, .5), 60, (1, .15, .45), (0, 0, 0), 1); world((.03, .03, .045)); camera((-.75, -2.9, -.75), (0, 0, .0), 42); render(OUT + '/hv1.png', (760, 860), 48); camera((-.15, -1.3, -.80), (0, -.3, -.15), 34); render(OUT + '/hv2.png', (760, 620), 48)
