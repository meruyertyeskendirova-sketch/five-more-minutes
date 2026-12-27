"""Общее для лепных злодеев: жёсткие детали на костях, сборка файла, позы и проверочные снимки."""
from faces import *
from mathutils import Quaternion
EGN = ['e', 'chrome', 'glass', 'metal', 'plastic', 'dyn', 'cloth', 'rubber']
def begin(name): reset(); global EG, OB; EG = [mat(n, (.8, .8, .8), .5) for n in EGN]; OB = []; return Sculpt(name)
def ex(p, n, org=(0, 0, 0)):
    """жёсткая деталь: p — кусок из kit, материалы — номера в EGN, org — точка опоры"""
    o = p.obj(n, EG); o.data.transform(Matrix.Translation(-Vector([float(a) for a in org]))); o.location = Vector([float(a) for a in org]); OB.append(o); return o
def biped(S, H=1.0, w=1.0, jaw=True):
    """обычный скелет двуногого, H — рост относительно 1.76 м"""
    k = lambda *a: tuple(q * H for q in a); S.bone('hips', k(0, 0, .95), k(0, 0, 1.06)); S.bone('spine', k(0, 0, 1.08), k(0, 0, 1.22), 'hips'); S.bone('chest', k(0, 0, 1.24), k(0, 0, 1.40), 'spine'); S.bone('neck', k(0, .015, 1.45), k(0, 0, 1.53), 'chest'); S.bone('head', k(0, .008, 1.53), k(0, 0, 1.68), 'neck')
    if jaw: S.bone('jaw', k(0, -.01, 1.572), k(0, -.08, 1.50), 'head')
    for s, n in ((1, 'L'), (-1, 'R')): S.bone('clav' + n, k(s * .05 * w, 0, 1.40), k(s * .15 * w, 0, 1.40), 'chest'); S.bone('arm' + n, k(s * .182 * w, .005, 1.385), k(s * .250 * w, .012, 1.130), 'clav' + n); S.bone('fore' + n, k(s * .250 * w, .012, 1.130), k(s * .272 * w, -.012, .905), 'arm' + n); S.bone('hand' + n, k(s * .272 * w, -.012, .905), k(s * .285 * w, -.022, .82), 'fore' + n); S.bone('thigh' + n, k(s * .095 * w, 0, .93), k(s * .100 * w, -.008, .50), 'hips'); S.bone('shin' + n, k(s * .100 * w, -.008, .50), k(s * .102 * w, .012, .09), 'thigh' + n); S.bone('foot' + n, k(s * .102 * w, .012, .09), k(s * .104 * w, -.12, .03), 'shin' + n)
def fin(S, size=2048, aod=.05):
    if OB: ao(OB, aod, 16)
    o = S.finish(size, OB)
    for m in EG:
        if m.users: vc = m.node_tree.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'Col'; m.node_tree.links.new(vc.outputs[0], bsdf(m).inputs[0])
    b = bsdf(EG[1]); b.inputs['Metallic'].default_value = 1; b.inputs['Roughness'].default_value = .22; bsdf(EG[3]).inputs['Metallic'].default_value = .8
    return o
def pose(S, p):
    """p: {кость: (x, y, z)} — те же углы, что и в игре; жёсткие детали едут за костью по ключу att"""
    for n, r in p.items():
        b = S.arm.pose.bones[n]
        if len(r) == 4: b.rotation_mode = 'QUATERNION'; b.rotation_quaternion = Quaternion(Vector(r[:3]), r[3])   # ось и угол
        else: b.rotation_mode = 'XYZ'; b.rotation_euler = r
    bpy.context.view_layer.update()
def att(S, d):
    """прицепить детали к костям (только для снимков)"""
    bpy.context.view_layer.update()
    for o, b in d.items():
        q = bpy.data.objects[o]; m = q.matrix_world.copy(); q.parent = S.arm; q.parent_type = 'BONE'; q.parent_bone = b; bpy.context.view_layer.update(); q.matrix_world = m
def shots(name, L_, size=(700, 900), spp=32, e=120, rim=80, exposure=1.0, key=None):
    mesh('fl', [(-19, -19, 0), (19, -19, 0), (19, 19, 0), (-19, 19, 0)], [(0, 1, 2, 3)], None, [mat('fl', (.10, .10, .10))])
    for i, (c, t, l) in enumerate(L_): studio(c, t, l, key or (c[0] - 1.4, c[1] * .8 - .6, t[2] + 1.4), e, rim=rim); render(OUT + '/%s_%d.png' % (name, i), size, spp, exposure=exposure)
