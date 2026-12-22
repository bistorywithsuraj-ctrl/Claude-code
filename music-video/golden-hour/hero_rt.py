"""Hero in Blender: materials + per-frame posing"""
import pickle
from bl import *; from poser import *; from garment import nrm
PAL = dict(indigo='#2c2a78', cream='#f4e2bd', gold='#f3b32c', orange='#ea6a24', red='#d5402a', char='#1d1826', ink='#120d1a', violet='#5b3a92')
class NT:
    """terse node builder"""
    def __init__(s, name): s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree; s.b = s.t.nodes['Principled BSDF']; s.b.inputs['Roughness'].default_value = .65
    def n(s, ty, **k):
        q = s.t.nodes.new('ShaderNode' + ty)
        for a, v in k.items(): setattr(q, a, v)
        return q
    def l(s, a, b): s.t.links.new(a, b); return s
    def val(s, x): q = s.n('Value'); q.outputs[0].default_value = x; return q
    def math(s, op, a, b=None, c=None):
        q = s.n('Math', operation=op)
        for i, v in enumerate((a, b, c)):
            if v is None: continue
            if isinstance(v, (int, float)): q.inputs[i].default_value = v
            else: s.l(v, q.inputs[i])
        return q.outputs[0]
    def attr(s, name): return s.n('Attribute', attribute_name=name).outputs['Fac']
    def mix(s, f, a, b):
        q = s.n('Mix', data_type='RGBA')
        for sock, v in ((q.inputs['Factor'], f), (q.inputs['A'], a), (q.inputs['B'], b)):
            if isinstance(v, (int, float)): sock.default_value = v
            elif isinstance(v, str): sock.default_value = (*hexc(v), 1)
            elif isinstance(v, tuple): sock.default_value = (*v, 1)
            else: s.l(v, sock)
        return q.outputs['Result']
    def band(s, x, c, w): return s.math('LESS_THAN', s.math('ABSOLUTE', s.math('SUBTRACT', x, c)), w)
    def col(s, v): s.l(v, s.b.inputs['Base Color']); return s
def hero_mats():
    M = {}; h = PAL; S = lambda k, c, r=.6, **q: M.__setitem__(k, mat(k, hexc(c), r, **q))
    k = NT('skin'); k.col(k.mix(k.attr('a'), '#9c5a36', '#7c3b2c')); k.b.inputs['Roughness'].default_value = .48; k.b.inputs['Subsurface Weight'].default_value = 0; M['skin'] = k.m
    S('eyeW', '#efe6dc', .2); S('iris', '#3a1c10', .2); S('pupil', '#050304', .1); S('hair_dark', '#150d1f', .6); S('cap', '#170f22', .85)
    k = NT('hair'); t = k.attr('t'); r = k.n('ValToRGB'); k.l(t, r.inputs[0]); e = r.color_ramp.elements; e[0].position = .0; e[0].color = (*hexc('#150e22'), 1); e[1].position = 1; e[1].color = (*hexc('#ffc53d'), 1); q = e.new(.50); q.color = (*hexc('#2c1a3e'), 1); q = e.new(.72); q.color = (*hexc('#e2701f'), 1); k.col(r.outputs[0]); k.b.inputs['Roughness'].default_value = .42; M['hair'] = k.m
    k = NT('jbody'); uv = k.n('UVMap', uv_map='UVMap'); mp = k.n('Mapping'); k.l(uv.outputs[0], mp.inputs[0]); hs = .185; mp.inputs['Location'].default_value = (.5, .5 - 1.262 / (2 * hs), 0); mp.inputs['Scale'].default_value = (1 / (2 * hs),) * 3
    im = k.n('TexImage', image=bpy.data.images.load(os.path.abspath('emblem.png')), extension='CLIP', interpolation='Cubic'); k.l(mp.outputs[0], im.inputs[0]); f = k.math('MULTIPLY', im.outputs['Alpha'], k.attr('a')); k.col(k.mix(f, h['indigo'], im.outputs['Color'])); k.l(im.outputs['Color'], k.b.inputs['Emission Color']); p = k.val(.6); p.name = 'pulse'; k.l(k.math('MULTIPLY', f, p.outputs[0]), k.b.inputs['Emission Strength']); k.b.inputs['Roughness'].default_value = .8; M['jbody'] = k.m
    k = NT('sleeve'); t = k.attr('t'); c = k.mix(k.band(t, .47, .115), h['cream'], h['indigo']); c = k.mix(k.band(t, .47, .055), c, h['gold']); k.col(c); k.b.inputs['Roughness'].default_value = .5; M['sleeve'] = k.m
    k = NT('rib'); uv = k.n('SeparateXYZ'); k.l(k.n('UVMap', uv_map='UVMap').outputs[0], uv.inputs[0]); y = uv.outputs[1]; c = k.mix(k.band(y, .34, .10), h['indigo'], h['gold']); c = k.mix(k.band(y, .64, .07), c, h['cream']); k.col(c); k.b.inputs['Roughness'].default_value = .85; M['rib'] = k.m
    k = NT('pants'); uv = k.n('SeparateXYZ'); k.l(k.n('UVMap', uv_map='UVMap').outputs[0], uv.inputs[0]); x = uv.outputs[0]; c = k.mix(k.band(x, 0., .20), h['char'], h['gold']); c = k.mix(k.band(x, 0., .055), c, h['orange']); k.col(c); k.b.inputs['Roughness'].default_value = .8; M['pants'] = k.m
    S('rib2', h['gold'], .7); S('pcuff', '#15111d', .9); S('sock', h['cream'], .9); S('zip', '#d9a441', .3, metal=.8)
    S('sh_sole', '#f7ead0', .6); S('sh_upper', h['red'], .55); S('sh_toecap', '#f7ead0', .55); S('sh_heelcap', h['indigo'], .5); S('sh_flash', h['gold'], .4); S('sh_strap', h['indigo'], .5); S('sh_laces', '#fff6e0', .8); S('sh_tongue', '#f7ead0', .7)
    S('hp_shell', '#f6e4bf', .28, coat=.5); S('hp_pad', '#1b1524', .7); S('hp_dark', '#231a33', .35); S('hp_ring', '#ff8a1f', .4, emit=hexc('#ff8a1f'), es=6.); S('frame', '#d99a2b', .22, metal=.9)
    k = NT('lens'); k.b.inputs['Metallic'].default_value = 1; k.b.inputs['Roughness'].default_value = .04; k.b.inputs['Base Color'].default_value = (*hexc('#ff9a3a'), 1); M['lens'] = k.m
    return M
class Hero:
    def __init__(s, path='hero.pkl', base='hero_base.npz'):
        s.rig = Rig(base); s.P = pickle.load(open(path, 'rb')); s.M = hero_mats(); s.o = {}; s.mu = {}; s.hp = s.P.pop('_hair')
        for i, (n, q) in enumerate(s.P.items()):
            ms = q['mat'] if isinstance(q['mat'], list) else [q['mat']]; o = mesh('H_' + n, q['v'], q['F'], [s.M[m] for m in ms], sub=q.get('sub', 0), uv=q.get('uv')); s.o[n] = o; o.pass_index = 10 + i
            if 'mi' in q: o.data.polygons.foreach_set('material_index', np.asarray(q['mi'], 'i'))
            for a, k in (('attr', 'a'), ('attr2', 't')):
                if a in q: o.data.attributes.new(k, 'FLOAT', 'POINT').data.foreach_set('value', np.asarray(q[a], 'f'))
            if 'mush' in q: s.mu[n] = Mush(q['v'], q['F'], q['mush'])
        v, F, t = s.hair(np.zeros(3), 0); s.o['hair'] = o = mesh('H_hair', v, F, s.M['hair'], sub=1); o.pass_index = 60; o.data.attributes.new('t', 'FLOAT', 'POINT').data.foreach_set('value', t.astype('f'))
    def hair(s, wind, time, n=8, m=9):
        h = s.hp; k = len(h['L']); t = np.linspace(0, 1, m)[None, :, None]; ph = h['ph'][:, None, None]; w = np.asarray(wind, float); sp_ = np.linalg.norm(w)
        c = h['dir'][:, None] * t + h['bend'][:, None] * (.62 * t ** 2) + w * t ** 1.8 * .75; flut = np.sin(time * 9 + ph - 3.2 * t) * t ** 1.5; sd = np.cross(h['dir'], h['bend']); sd = nrm(sd)[:, None]
        c = c + sd * flut * (.05 + .13 * sp_) * h['wob'][:, None, None] + h['nrm'][:, None] * np.sin(time * 12 + ph * 1.7 - 4 * t) * t ** 1.5 * .09 * sp_ + sd * np.sin(ph + t * 4.) * t * .10
        L = h['L'][:, None, None]; c = c * L; seg = np.linalg.norm(np.diff(c, axis=1), axis=2).sum(1)[:, None, None]; c = c * (L / seg * 1.12) + h['root'][:, None]
        T = nrm(np.gradient(c, axis=1)); up = h['nrm'][:, None]; S_ = nrm(np.cross(T, up)); U = np.cross(S_, T); tt = np.linspace(0, 1, m); r = h['wd'][:, None] * (.72 + .55 * np.sin(np.pi * np.clip(tt * 1.15, 0, 1)) ** .9) * np.clip((1 - tt) / .55, 0, 1) ** .75 + .0004
        a = np.arange(n) * 2 * np.pi / n; prof = np.stack([np.cos(a), np.sin(a) * .42 + .16 * np.cos(2 * a)], 1); v = c[:, :, None] + r[:, :, None, None] * (S_[:, :, None] * prof[None, None, :, :1] + U[:, :, None] * prof[None, None, :, 1:])
        if not hasattr(s, 'hF'):
            F = []
            for q in range(k):
                for i in range(m - 1):
                    for j in range(n): b = q * m * n; J = (j + 1) % n; F.append((b + i * n + j, b + i * n + J, b + (i + 1) * n + J, b + (i + 1) * n + j))
            s.hF = [f[::-1] for f in F]
        return v.reshape(-1, 3), s.hF, np.tile(np.repeat(tt, n), k)
    def pose(s, P, loc=(0, 0, 0), R=np.eye(3), wind=(0, 0, 0), time=0., pulse=.6, ring=6., scale=1.):
        Rp = s.rig.solve(P); s.Rp = Rp; loc = np.array(loc, float); hi = s.rig.i['head']; fin = lambda v: (v * scale) @ R.T + loc
        for n, q in s.P.items():
            v = s.rig.skin(q['v'], q['w'], Rp)
            if n in s.mu: v = s.mu[n](v)
            setv(s.o[n], fin(v))
        lw = Rp[0][hi].T @ (R.T @ np.asarray(wind, float)); v, _, _ = s.hair(lw, time); setv(s.o['hair'], fin((v - s.rig.h[hi]) @ Rp[0][hi].T + Rp[1][hi]))
        s.M['jbody'].node_tree.nodes['pulse'].outputs[0].default_value = pulse; s.M['hp_ring'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = ring
        s.fin = fin; return Rp
    def joint(s, b, tail=False): k = s.rig.i[b]; R, p = s.Rp; return s.fin((p[k] + (R[k] @ (s.rig.t[k] - s.rig.h[k]) if tail else 0))[None])[0]
