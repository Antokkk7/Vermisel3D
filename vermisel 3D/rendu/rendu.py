"""Rendus du jeu a partir de "salle de classe.blend" (jamais modifie).
blender -b --disable-autoexec "../Classe/salle de classe.blend" -P rendu.py -- SORTIE [vue,vue...] [brouillon]"""
import bpy, bmesh, sys, os, json, math, random, colorsys, numpy as np
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view as w2c
ARG = sys.argv[sys.argv.index('--') + 1:]; OUT = ARG[0]; QUI = [v for v in (ARG[1].split(',') if len(ARG) > 1 else []) if v and v != 'tout']; BR = 'brouillon' in ARG
ICI = os.path.dirname(os.path.abspath(__file__)); TEX = ICI + '/textures/'; V3D = os.path.dirname(ICI)
D = bpy.data; sc = bpy.context.scene; O = D.objects; random.seed(3)

# ---------------------------------------------------------------- matieres
def mat(nom, c1, c2=None, ech=1.0, rug=.6, met=0, relief=0, detail=6, etire=(1, 1, 1), emi=0, coat=0, split=None, bas=None):
    m = D.materials.new('R_' + nom); m.use_nodes = True; t = m.node_tree; N = t.nodes; L = t.links; b = N['Principled BSDF']
    b.inputs['Roughness'].default_value = rug; b.inputs['Metallic'].default_value = met; b.inputs['Coat Weight'].default_value = coat
    col = lambda c: (*c, 1)
    if c2 is None: b.inputs['Base Color'].default_value = col(c1); src = None
    else:
        g = N.new('ShaderNodeNewGeometry'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = etire; L.new(g.outputs['Position'], mp.inputs[0])
        n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = ech; n.inputs['Detail'].default_value = detail; n.inputs['Roughness'].default_value = .62; L.new(mp.outputs[0], n.inputs['Vector'])
        r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .32; r.color_ramp.elements[1].position = .7; r.color_ramp.elements[0].color = col(c1); r.color_ramp.elements[1].color = col(c2)
        L.new(n.outputs[0], r.inputs[0]); src = r.outputs[0]
        if split is not None:
            s = N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'], s.inputs[0]); k = N.new('ShaderNodeMath'); k.operation = 'LESS_THAN'; k.inputs[1].default_value = split; L.new(s.outputs[2], k.inputs[0])
            x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; x.inputs[6].default_value = (1, 1, 1, 1); L.new(src, x.inputs[6])
            y = N.new('ShaderNodeMix'); y.data_type = 'RGBA'; L.new(k.outputs[0], y.inputs[0]); y.inputs[6].default_value = (1, 1, 1, 1); y.inputs[7].default_value = col(bas); L.new(y.outputs[2], x.inputs[7]); src = x.outputs[2]
        L.new(src, b.inputs['Base Color'])
        if relief:
            u = N.new('ShaderNodeBump'); u.inputs['Strength'].default_value = relief; u.inputs['Distance'].default_value = .1 / ech; L.new(n.outputs[0], u.inputs['Height']); L.new(u.outputs[0], b.inputs['Normal'])
    if emi: b.inputs['Emission Color'].default_value = col(c1); b.inputs['Emission Strength'].default_value = emi
    return m
def carrelage(nom, c1, c2, joint, taille, rug=.25):
    m = mat(nom, c1, c2, .6 / taille, rug); t = m.node_tree; N = t.nodes; L = t.links; b = N['Principled BSDF']; src = b.inputs['Base Color'].links[0].from_socket
    g = N.new('ShaderNodeNewGeometry'); k = N.new('ShaderNodeTexBrick'); k.offset = 0; k.inputs['Scale'].default_value = 1 / taille; k.inputs['Mortar Size'].default_value = .012; k.inputs['Brick Width'].default_value = 1; k.inputs['Row Height'].default_value = 1
    k.inputs['Color1'].default_value = (1, 1, 1, 1); k.inputs['Color2'].default_value = (.8, .8, .8, 1); k.inputs['Mortar'].default_value = (*joint, 1); L.new(g.outputs['Position'], k.inputs[0])
    x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; L.new(src, x.inputs[6]); L.new(k.outputs[0], x.inputs[7]); L.new(x.outputs[2], b.inputs['Base Color'])
    return m
def image(nom, f, emi=0, rug=.6):
    m = D.materials.new('I_' + nom); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; i = t.nodes.new('ShaderNodeTexImage'); i.image = D.images.load(f if ':' in f else TEX + f + '.png', check_existing=True); i.extension = 'EXTEND'
    t.links.new(i.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rug
    if emi: t.links.new(i.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = emi
    return m
def grillage(nom, maille=.55, ep=.09):
    m = mat(nom, (.35, .37, .38), rug=.4, met=.8); t = m.node_tree; N = t.nodes; L = t.links; b = N['Principled BSDF']; g = N.new('ShaderNodeNewGeometry'); s = N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'], s.inputs[0])
    M = lambda op, a, c: (lambda n: (setattr(n, 'operation', op), [L.new(v, n.inputs[i]) if hasattr(v, 'links') else setattr(n.inputs[i], 'default_value', v) for i, v in enumerate((a, c))], n.outputs[0])[-1])(N.new('ShaderNodeMath'))
    h = M('ADD', s.outputs[0], s.outputs[1]); f = [M('LESS_THAN', M('PINGPONG', M('DIVIDE', M(op, h, s.outputs[2]), maille), .5), ep) for op in ('ADD', 'SUBTRACT')]
    a = M('MAXIMUM', f[0], f[1]); L.new(a, b.inputs['Alpha']); return m
W = lambda *a, **k: mat(*a, **k)
bois = W('bois', (.30, .16, .07), (.50, .30, .15), 1.2, .42, relief=.15, etire=(1, 7, 7)); boisf = W('boisfonce', (.10, .05, .025), (.19, .10, .05), 1.0, .4, relief=.15, etire=(1, 6, 6))
boisv = W('boisvieux', (.06, .045, .03), (.17, .12, .08), 1.1, .85, relief=.8, etire=(1, 1, 7)); strat = W('stratifie', (.55, .50, .42), (.64, .59, .50), .9, .3, etire=(1, 5, 5))
rouge = W('tuberouge', (.42, .03, .025), rug=.3, coat=.4); acier = W('acier', (.55, .56, .58), rug=.28, met=1); noirp = W('plastiquenoir', (.018, .018, .02), rug=.35); gris = W('gris', (.22, .23, .25), rug=.5); blancp = W('plastiqueblanc', (.72, .71, .68), rug=.35)
laiton = W('laiton', (.80, .55, .18), rug=.22, met=1); beton = W('beton', (.16, .16, .165), (.27, .27, .265), .5, .9, relief=.4)
mclasse = W('murclasse', (.60, .56, .47), (.70, .66, .56), .8, .85, relief=.12, split=2.3, bas=(.35, .58, .62)); mcoul = W('murcouloir', (.50, .52, .50), (.62, .63, .60), .12, .85, relief=.1, split=11, bas=(.30, .46, .55)); mprof = W('murprof', (.58, .50, .38), (.68, .60, .47), .12, .85, relief=.1, split=9, bas=(.62, .42, .30))
plafond = W('plafond', (.55, .55, .53), rug=.95); solc = carrelage('solclasse', (.36, .33, .27), (.50, .46, .38), (.25, .25, .25), 1.6); solg = carrelage('solcouloir', (.30, .33, .34), (.45, .47, .47), (.2, .2, .2), 9, .16); solp = carrelage('solprof', (.34, .20, .12), (.46, .29, .18), (.3, .3, .3), 7, .3)
bitume = W('bitume', (.030, .032, .036), (.075, .077, .082), 1.4, .75, relief=.6); herbe = W('terrain', (.055, .030, .026), (.12, .060, .050), .8, .8, relief=.4); terre = W('terre', (.035, .022, .014), (.09, .06, .04), 2.5, 1, relief=1); ecorce = W('ecorce', (.035, .028, .024), (.11, .09, .075), 1.6, .95, relief=1, etire=(3, 3, .5))
cuir = W('cuir', (.13, .050, .020), (.24, .10, .045), 9, .45, relief=.25); cuirc = W('cuirclair', (.30, .15, .065), (.40, .21, .10), 9, .5, relief=.2); verre = W('vitre', (.02, .03, .05), rug=.06); neon = W('neon', (1, .86, .64), emi=14); neonoff = W('neoneteint', (.5, .5, .5), rug=.3); grl = grillage('grillage'); grc = W('clim', (.05, .05, .055), rug=.4, met=.7)
fleurs = W('tissu', (.02, .035, .16), (.045, .07, .27), 14, .9, relief=.4)

# ---------------------------------------------------------------- outils
def lie(o, m=None):
    sc.collection.objects.link(o)
    if m: o.data.materials.append(m)
    return o
def boite(n, a, b, m, bi=0, rot=None):
    me = D.meshes.new(n); B = bmesh.new(); bmesh.ops.create_cube(B, size=1); c = [(a[i] + b[i]) / 2 for i in range(3)]; s = [max(abs(b[i] - a[i]), 1e-4) for i in range(3)]
    bmesh.ops.scale(B, vec=s, verts=B.verts)
    if bi: bmesh.ops.bevel(B, geom=B.edges[:], offset=bi, segments=4, profile=.5, affect='EDGES', clamp_overlap=True)
    B.to_mesh(me); B.free(); o = lie(O.new(n, me), m); o.location = c
    if bi:
        for p in me.polygons: p.use_smooth = True
    if rot: o.rotation_euler = rot
    return o
def cyl(n, a, b, r, m, seg=32, r2=None):
    a, b = Vector(a), Vector(b); me = D.meshes.new(n); B = bmesh.new(); bmesh.ops.create_cone(B, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=(b - a).length); B.to_mesh(me); B.free()
    for p in me.polygons: p.use_smooth = len(p.vertices) == 4
    o = lie(O.new(n, me), m); o.location = (a + b) / 2; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (b - a).to_track_quat('Z', 'Y'); return o
def panneau(n, c, w, h, normal, m, haut=(0, 0, 1), roul=0):
    """plan texture centre en c, face vers normal"""
    z = Vector(normal).normalized(); x = Vector(haut).cross(z).normalized(); y = z.cross(x)
    me = D.meshes.new(n); me.from_pydata([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [], [(0, 1, 2, 3)]); u = me.uv_layers.new()
    for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): u.data[i].uv = q
    o = lie(O.new(n, me), m); o.matrix_world = Matrix.Translation(c) @ Matrix((x, y, z)).transposed().to_4x4() @ Matrix.Rotation(roul, 4, 'Z'); return o
def texte(n, t, c, s, normal, m, haut=(0, 0, 1), ep=.0, font='arialbd'):
    cu = D.curves.new(n, 'FONT'); cu.body = t; cu.size = s; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = ep; cu.font = D.fonts.load(f'C:/Windows/Fonts/{font}.ttf', check_existing=True)
    z = Vector(normal).normalized(); x = Vector(haut).cross(z).normalized(); o = lie(O.new(n, cu), m); o.matrix_world = Matrix.Translation(c) @ Matrix((x, z.cross(x), z)).transposed().to_4x4(); return o
def cable(n, pts, r, m):
    cu = D.curves.new(n, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; s = cu.splines.new('BEZIER'); s.bezier_points.add(len(pts) - 1)
    for p, q in zip(s.bezier_points, pts): p.co = q; p.handle_left_type = p.handle_right_type = 'AUTO'
    return lie(O.new(n, cu), m)
def lampe(n, typ, loc, W_, col, cible=None, taille=1, ang=60, flou=.6):
    l = D.lights.new(n, typ); l.energy = W_; l.color = col; o = lie(O.new(n, l)); o.location = loc
    if typ == 'AREA': l.size = taille
    elif typ == 'SUN': l.angle = math.radians(taille)
    else: l.shadow_soft_size = taille
    if typ == 'SPOT': l.spot_size = math.radians(ang); l.spot_blend = flou
    if cible: o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (Vector(cible) - Vector(loc)).to_track_quat('-Z', 'Y')
    return o
ANNEAUX = {}
def anneau(p, R1, r1, n1, n2, m):   # un tore ; le maillage est partage : bien plus rapide que bpy.ops pour les chaines
    k = (R1, r1, n1, n2, m.name)
    if k not in ANNEAUX: bpy.ops.mesh.primitive_torus_add(major_radius=R1, minor_radius=r1, major_segments=n1, minor_segments=n2); o = bpy.context.object; o.data.materials.append(m); ANNEAUX[k] = o.data
    else: o = lie(O.new('Torus', ANNEAUX[k]))
    o.location = p; return o
def habille(o, m):
    if o.type != 'MESH': return
    ms = m if isinstance(m, (list, tuple)) else [m] * max(1, len(o.data.materials)); 
    if o.data.users > 1: o.data = o.data.copy()
    if not o.data.materials: o.data.materials.append(ms[0])
    for i in range(len(o.data.materials)): o.data.materials[i] = ms[min(i, len(ms) - 1)]
    for s in o.material_slots: s.link = 'DATA'
def cache(*os_, v=True):
    for o in os_:
        o = O[o] if isinstance(o, str) else o; o.hide_render = v
def bbox(o):
    P = [o.matrix_world @ Vector(c) for c in o.bound_box]; return Vector([min(p[i] for p in P) for i in range(3)]), Vector([max(p[i] for p in P) for i in range(3)])

# ---------------------------------------------------------------- habillage de la scene d'origine
def MUG(o):
    if o.data.users > 1: o.data = o.data.copy()
    for p in o.data.polygons: p.use_smooth = True
    q = o.modifiers.new('s', 'SUBSURF'); q.levels = q.render_levels = 2
    return [image('love', V3D + '/Couloir/cup-love/obj/love.jpg', rug=.2) if 'blinn2' in s.material.name else W('mug', (.74, .73, .70), rug=.2) for s in o.material_slots]
for o in list(O):
    if o.type == 'LIGHT': O.remove(o)
for o in O:
    if o.type != 'MESH': continue
    n = o.name; x = o.matrix_world.translation.x if o.type != 'MESH' else bbox(o)[0].x; y = bbox(o)[0].y; nm = [s.material.name if s.material else '' for s in o.material_slots]; k = nm[0] if nm else ''
    if n.startswith('mur '): habille(o, mclasse)
    elif n == 'sol': habille(o, solc)
    elif k.startswith('bois table') and x < 10: habille(o, bois)
    elif k.startswith('pied table'): habille(o, rouge)
    elif k.startswith('bois table'): habille(o, boisf)
    elif n == 'Desk1_Polygon': habille(o, [strat, strat, noirp])
    elif n == 'monitor' or n == 'Cube.026': habille(o, noirp)
    elif n.startswith('keyboard'): habille(o, gris)
    elif n.startswith('Metal Paper'): habille(o, acier)
    elif n in ('Cube.022', 'Cube.027', 'Cube.029', 'Cube.030'): habille(o, mcoul)
    elif n in ('Cube.037', 'Cube.038', 'Cube.040'): habille(o, mprof)
    elif n in ('Cube.028', 'Cube.031'): habille(o, solg)
    elif n == 'Cube.039': habille(o, solp)
    elif n in ('Cube.001', 'Cube.041', 'Cube.042', 'Cube.043'): habille(o, strat)
    elif n in ('Cube.032',): habille(o, bitume)
    elif n in ('Cube.033', 'Cube.034'): habille(o, herbe)
    elif n.startswith('Gate'): habille(o, grl)
    elif n.startswith('wood_fance'): habille(o, boisv)
    elif n.startswith('tree'): habille(o, ecorce)
    elif n.startswith('terre'): habille(o, terre)
    elif n.startswith('cadre'): habille(o, boisv)
    elif n.startswith(('Cylinder.040', 'Cylinder.042', 'Cylinder.041')): habille(o, beton)
    elif n.startswith(('ChamferBox', 'large_fence')): habille(o, acier)
    elif n.startswith('Object004'): habille(o, grc)
    elif n.startswith('Cube.309'): habille(o, noirp)
    elif n.startswith('Cube.002_Cube'): habille(o, [W('porteprof', (.10, .19, .26), rug=.45), acier])
    elif n.startswith('12.0'): habille(o, gris)
    elif n.startswith('soccer'): habille(o, W('ballon', (.7, .7, .68), rug=.4))
    elif n == 'espresso_machine_Mesh': habille(o, W('machine', (.50, .51, .53), rug=.25, met=.9))
    elif n == 'wall-plug': habille(o, blancp)
    elif n.startswith('objCup'): habille(o, MUG(o))
    elif n == 'tied': habille(o, [image('sacdif', V3D + '/Classe/sac/bagDiffuseMap.jpg', rug=.7), image('sacfil', V3D + '/Classe/sac/KD1881-2.jpg', rug=.7)])
cache('Cube.021', 'Cube.023', 'Cube.024', 'Cube.035', 'Cube.036', 'Plane', 'Cube.025', 'Cube.026')
for n in list(O.keys()):
    if n.startswith(('Carcasa', 'Pantalla', 'Volumen', 'Desbloqueo', 'Cargador', 'CamaraFront', 'Key.', 'BezierCircle')): O[n].hide_render = True

# ---------------------------------------------------------------- ciel et lune
w = sc.world; w.use_nodes = True; T = w.node_tree; T.nodes.clear(); L = T.links
tc = T.nodes.new('ShaderNodeTexCoord'); sx = T.nodes.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sx.inputs[0]); rp = T.nodes.new('ShaderNodeValToRGB'); L.new(sx.outputs[2], rp.inputs[0])
e = rp.color_ramp.elements; e[0].position = .0; e[0].color = (.030, .042, .075, 1); e[1].position = .55; e[1].color = (.004, .007, .019, 1); q = e.new(.14); q.color = (.015, .024, .052, 1)
vo = T.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 170; L.new(tc.outputs['Generated'], vo.inputs['Vector']); st = T.nodes.new('ShaderNodeValToRGB'); st.color_ramp.elements[0].position = 0; st.color_ramp.elements[0].color = (.9, .95, 1, 1); st.color_ramp.elements[1].position = .055; st.color_ramp.elements[1].color = (0, 0, 0, 1); L.new(vo.outputs['Distance'], st.inputs[0])
ad = T.nodes.new('ShaderNodeMix'); ad.data_type = 'RGBA'; ad.blend_type = 'ADD'; ad.inputs[0].default_value = 1; L.new(rp.outputs[0], ad.inputs[6]); L.new(st.outputs[0], ad.inputs[7]); bg = T.nodes.new('ShaderNodeBackground'); L.new(ad.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = .9; wo = T.nodes.new('ShaderNodeOutputWorld'); L.new(bg.outputs[0], wo.inputs[0])
BLEU = (.55, .70, 1.0); CHAUD = (1.0, .78, .50); VERT = (.25, 1.0, .50); SODIUM = (1.0, .56, .20)
SOLEIL = lampe('lune', 'SUN', (0, 0, 100), 1.1, BLEU, taille=1.2)
def lune(d, W_): SOLEIL.rotation_mode = 'QUATERNION'; SOLEIL.rotation_quaternion = Vector(d).to_track_quat('-Z', 'Y'); SOLEIL.data.energy = W_

# ================================================================ SALLE DE CLASSE
boite('c_mur', (20, -12, -1), (20.6, 12, 9.6), mclasse); boite('c_plaf', (-20.6, -12.5, 9.55), (20.6, 12.5, 9.9), plafond)
for x0, x1 in ((-15.3, -5.2), (4.77, 15.1)):
    for i in range(4): x = x0 + (x1 - x0) * i / 3; boite('c_mont', (x - .1, 11.4, 1.6), (x + .1, 11.75, 6.9), blancp, .02)
    for z in (1.6, 5.3, 6.9): boite('c_trav', (x0, 11.4, z - .1), (x1, 11.75, z + .1), blancp, .02)
    boite('c_appui', (x0 - .2, 10.7, 1.4), (x1 + .2, 11.5, 1.55), blancp, .03); boite('c_radia', (x0 + 1, 10.75, -.4), (x1 - 1, 11.05, 1.0), blancp, .05)
for i in range(3):
    for y in (-5, 4.5): boite('c_neon', (-13 + i * 11.5, y - .25, 9.2), (-9 + i * 11.5, y + .25, 9.42), neon if (i == 2 and y < 0) else neonoff, .05)
def chaise(x, y, r):
    e = O.new('chaise', None); sc.collection.objects.link(e); e.location = (x, y, -.74); e.rotation_euler = (0, 0, r); P = []
    P.append(boite('ch', (-.5, -.5, 1.02), (.5, .5, 1.09), bois, .03)); P.append(boite('ch', (-.55, -.5, 1.75), (-.48, .5, 2.2), bois, .03))
    for a, b in ((-.5, -.42), (-.5, .42), (.45, -.42), (.45, .42)): P.append(cyl('ch', (a, b, 0), (a, b, 2.1 if a < 0 else 1.02), .035, rouge, 12))
    for p in P: p.parent = e
for tx in (0.51, 5.49, -5.17, -10.79, -15.35):
    for ty in (-9, -5.33, 2.0, 5.67):
        for k in (.75, 2.2): chaise(tx - .35 + random.uniform(-.25, .15), ty + k, random.uniform(-.25, .25))
PX = -2.2  # porte
boite('c_cadre', (PX - .25, -11.2, -.74), (PX + 3.15, -10.95, 5.55), gris, .03); boite('porte', (PX, -11.1, -.72), (PX + 2.9, -10.85, 5.3), W('portecl', (.16, .27, .30), rug=.4), .02)
boite('c_hublot', (PX + 1.75, -10.88, 2.9), (PX + 2.45, -10.82, 4.7), W('hublot', (.05, .30, .14), rug=.2, emi=.5), .01); cyl('poignee1', (PX + .32, -10.9, 1.75), (PX + .32, -10.55, 1.75), .06, acier); POIGN = boite('poignee', (PX + .26, -10.62, 1.68), (PX + .95, -10.5, 1.82), acier, .04); boite('c_plaq', (PX + .18, -10.87, 1.15), (PX + .46, -10.82, 2.05), acier, .02); cyl('c_trou', (PX + .32, -10.83, 1.35), (PX + .32, -10.79, 1.35), .05, noirp)
HOR = panneau('horaires', (PX - 2.1, -11.12, 2.95), 1.75, 2.45, (0, 1, 0), image('hor', 'horaires')); panneau('c_horl', (PX + 1.45, -11.12, 6.6), 1.3, 1.3, (0, 1, 0), image('horl', 'horloge'))
for i, x in enumerate((-12, -9.6, -7.3, 6.5, 8.6)): panneau('c_aff', (x, -11.13, 3.4 + .2 * (i % 2)), 1.6, 2.24, (0, 1, 0), image(f'aff{i}', f'affiche{i}'), roul=random.uniform(-.04, .04))
for i, y in enumerate((-7, -4, 5)): panneau('c_aff', (-19.2, y, 4), 1.9, 2.66, (1, 0, 0), image(f'affb{i}', f'affiche{(i + 2) % 5}'))
cb = O['Cube']; NM = cb.matrix_world.to_3x3().inverted().transposed(); fa = max(cb.data.polygons, key=lambda p: (NM @ p.normal).normalized().x); nn = (NM @ fa.normal).normalized(); co = [cb.matrix_world @ cb.data.vertices[i].co for i in fa.vertices]; cc = sum(co, Vector()) / len(co)
hau = max(q.z for q in co) - min(q.z for q in co); lar = max((Vector((a.x, a.y)) - Vector((b.x, b.y))).length for a in co for b in co)
ECR = panneau('ecran', cc + nn * .012, lar * .985, hau * .98, nn, image('ecr', 'ecran', emi=1.0, rug=.15)); cache('Cube')
gd = Vector((0, 0, 1)).cross(nn).normalized(); PC = cc + nn * .125 - gd * (lar / 2 - .13) - Vector((0, 0, hau / 2 - .12)); PIT = panneau('postit', PC, .38, .38, nn - Vector((0, 0, .05)), image('pit', 'postit', rug=.9), roul=.06)
TEL = boite('tel', (15.35, 5.55, .965), (16.0, 5.87, 1.0), noirp, .015); TEL.rotation_euler = (0, 0, .35); TELE = panneau('tele', (15.675, 5.71, 1.002), .30, .62, (0, 0, 1), image('tele', 'telephone', emi=1.6, rug=.1), haut=(-math.cos(.35), -math.sin(.35), 0))
def sacoche(c, s, rot, ouvert=False):
    """cartable du prof, face vers +x local"""
    e = O.new('sacoche', None); sc.collection.objects.link(e); P = [boite('sa', (-.5, -.95, 0), (.5, .95, 1.25), cuir, .12), boite('sa', (-.1, -1.0, .45), (.56, 1.0, 1.32), cuir, .1)]
    for y in (-.55, .55): P += [boite('sa', (.50, y - .1, .28), (.60, y + .1, 1.2), cuirc, .03), boite('sa', (.58, y - .14, .42), (.63, y + .14, .60), laiton, .02)]
    cu = cable('anse', [(0, -.4, 1.3), (0, -.3, 1.6), (0, .3, 1.6), (0, .4, 1.3)], .055, cuirc); P.append(cu); P += [boite('sa', (.56, -.17, .30), (.70, .17, .58), laiton, .04)]
    for p in P: p.parent = e
    e.location = c; e.scale = (s,) * 3; e.rotation_euler = (0, 0, rot); return e, P
SAC, SACP = sacoche((15.55, 3.25, .96), .68, .25)
cyl('gobelet', (15.1, 4.95, .96), (15.1, 4.95, 1.28), .13, noirp, r2=.16)
for i in range(5): cyl('stylo', (15.1, 4.95, 1.0), (15.1 + .1 * math.cos(i * 1.3), 4.95 + .1 * math.sin(i * 1.3), 1.55 + .05 * i), .018, (rouge, noirp, W('sbleu', (.03, .08, .4), rug=.3))[i % 3], 10)
for i in range(4): boite('copies', (14.75, 5.2 - .02 * i, .96 + i * .02), (15.15 + .02 * i, 5.9, .975 + i * .02), blancp, 0, (0, 0, .05 * i))
# exterieur vu de la fenetre
boite('x_sol', (-200, 14, -31), (200, 330, -30), W('gazon', (.012, .022, .012), (.03, .045, .025), .5, .9)); boite('x_rue', (-200, 95, -30), (200, 112, -29.9), bitume)
fen = [W('fenj', (1, .72, .35), emi=2.2), W('fenn', (.012, .016, .025), rug=.1)]
for i in range(9):
    x = -175 + i * 42; h = random.uniform(-8, 6); boite('x_imm', (x, 150, -30), (x + 32, 175, h), W(f'imm{i}', (.03, .035, .045), rug=.9))
    for a in range(5):
        for b in range(int((h + 28) / 7)): boite('x_f', (x + 3 + a * 6, 149.8, -26 + b * 7), (x + 6 + a * 6, 150, -22.5 + b * 7), fen[0 if random.random() < .17 else 1])
for x in (-60, 5, 70):
    cyl('x_lamp', (x, 92, -30), (x, 92, -12), .35, gris, 12); boite('x_l', (x - 1.5, 89, -12), (x + 1.5, 93, -11.5), W('sod', SODIUM, emi=25)); lampe('x_sp', 'POINT', (x, 90, -14), 9000, SODIUM, taille=1)
for i, x in enumerate((-46, -26, -2, 22, 48)):
    t = O['tree_Mesh'].copy(); sc.collection.objects.link(t); t.location = (0, 0, 0); lo, hi = bbox(O['tree_Mesh']); t.matrix_world = Matrix.Translation((x, 52 + 9 * (i % 2), -30)) @ Matrix.Scale(1.05 + .1 * i, 4) @ Matrix.Rotation(i * 1.7, 4, 'Z') @ Matrix.Translation(-Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))) @ O['tree_Mesh'].matrix_world
LUNED = []
def disque(c, r, vers): o = cyl('lunedisque', Vector(c), Vector(c) + (Vector(vers) - Vector(c)).normalized() * .5, r, W('lunem', (.95, .96, 1), (.62, .66, .74), 3 / r, emi=0), 64); m = o.data.materials[0]; b = m.node_tree.nodes['Principled BSDF']; m.node_tree.links.new(b.inputs['Base Color'].links[0].from_socket, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 3.2; LUNED.append(o); return o
disque((-50, 300, 38), 10, (-9, 9, 3))
lampe('c_l1', 'AREA', (12, -5, 9.0), 230, CHAUD, (12, -5, 0), 3.5); lampe('c_l2', 'AREA', (17.5, 5, 8.8), 34, CHAUD, (15, 5, 0), 3); lampe('c_e', 'POINT', (16.2, 7.4, 1.8), 1.6, (.4, .65, 1), taille=.3); lampe('c_h', 'POINT', (PX + 2, -10, 3.6), 3, VERT, taille=.4)
for x in (-10.2, 9.9): lampe('c_f', 'AREA', (x, 11.3, 4.2), 60, BLEU, (x, 0, 0), 6)

# ================================================================ COULOIR
boite('k_plaf', (35, -110, 33), (240, 60, 34), plafond)
for x in (62, 92, 122, 150): boite('k_neon', (x - 7, -16, 32.2), (x + 7, -13.5, 32.9), W(f'kn{x}', (.7, .85, 1), emi=9 if x == 122 else 0), .1)
for i in range(6): boite('casier', (98.5 + i * 3.1, 11.4, .4), (101.4 + i * 3.1, 14.9, 15.4), (W('cas1', (.08, .22, .28), rug=.35, met=.3), W('cas2', (.30, .11, .06), rug=.35, met=.3))[i % 2], .15); [boite('casf', (99.2 + i * 3.1, 11.3, 12.4 + j * .5), (100.7 + i * 3.1, 11.42, 12.6 + j * .5), noirp) for j in range(3)]; boite('casp', (100.6 + i * 3.1, 11.1, 7.2), (100.95 + i * 3.1, 11.4, 8.4), acier, .05)
boite('k_cdi', (85.6, 14.8, 18.2), (93.8, 15.2, 21.8), noirp, .04); panneau('k_cdi', (89.7, 14.79, 20), 8, 3.4, (0, -1, 0), image('cdi', 'cdi')); lo, hi = bbox(O['Cube.309_Cube.001'])
SORT = (166.0, -4.2, 22.4); nS = Vector((44 - 166, -12 + 4, 0)).normalized(); boite('k_sort', (SORT[0] + .3, SORT[1] - 5, 20.6), (SORT[0] + 1.3, SORT[1] + 5, 24.2), noirp, .1); panneau('k_sortp', Vector(SORT), 9.6, 3.3, nS, image('sortie', 'sortie', emi=5)); lampe('k_lv', 'POINT', (160, -8, 20), 5200, VERT, taille=2)
DIGI = boite('digimur', (158.8, -8.2, 8.0), (159.5, -5.6, 12), acier, .1); boite('digiled', (158.6, -7.1, 11.2), (158.85, -6.7, 11.6), W('ledr', (1, .05, .03), emi=30)); lampe('k_led', 'POINT', (157, -7, 11), 160, (1, .1, .05), taille=.3)
panneau('k_cour', (133.9, -39.4, 22.5), 8, 3.2, (0, 1, 0), image('cour', 'cour')); panneau('k_local', (86.5, -39.2, 22.4), 8, 3.4, (0, 1, 0), image('local', 'local')); [boite('k_dos', (x - 4.1, -39.8, z - h), (x + 4.1, y - .01, z + h), noirp, .04) for x, y, z, h in ((133.9, -39.4, 22.5, 1.7), (86.5, -39.2, 22.4, 1.8), (111.85, -39.3, 22.45, 1.7))]   # les panneaux sont fixes au mur
for i, x in enumerate((112.4 + 7, 44, 72)): panneau('k_aff', (x if i else 122.5, 14.9 if i else 11.0, 14), 6, 8.4, (0, -1, 0), image(f'kaff{i}', f'affiche{i}'))
lampe('k_l1', 'AREA', (122, -14.7, 32), 9000, (.72, .86, 1), (122, -14.7, 0), 10); lampe('k_l2', 'AREA', (60, -10, 31), 1700, (.72, .86, 1), (70, -5, 0), 14)
for x in (86.5, 111.8, 133.7, 65): lampe('k_f', 'SPOT', (x, -75, 38), 60000, BLEU, (x + 3, -12, 0), 3, 32, .3)

# ================================================================ SALLE DES PROFS
boite('p_plaf', (118, -490, 38), (208, -400, 39), plafond); boite('p_mur', (204, -490, -1), (206, -400, 40), mprof)
CAB = [(171, -484.5, 7.6), (175, -484.6, 7.4), (180.4, -484.4, 6.6), (181, -483, 1.4)]; MU = O['wall-plug']; lo, hi = bbox(MU); PR = (lo + hi) / 2; MU.matrix_world = Matrix.Translation(PR) @ Matrix.Scale(.72, 4) @ Matrix.Translation(-PR) @ MU.matrix_world
C0 = [cable('cable0', CAB + [(181.6, -481, 1.2), (183.0, -479.6, 1.2), (184.9, -480.4, 1.45)], .16, noirp), cyl('fiche0', (184.8, -480.35, 1.5), (186.1, -481.0, 1.5), .5, noirp, r2=.42)] + [cyl('fiche0', (186.05 + s * .1, -480.98 + s * .22, 1.5), (186.75 + s * .1, -481.33 + s * .22, 1.52), .07, acier, 10) for s in (-1, 1)]
C1 = [cable('cable1', CAB + [(182.6, -481, 1.3), (184.6, -482, 2.4), (PR.x, -482.9, PR.z)], .16, noirp), cyl('fiche1', (PR.x, -484.2, PR.z), (PR.x, -482.7, PR.z), .62, noirp, r2=.45)]
panneau('p_dang', (PR.x, -485.3, PR.z + 3.0), 3.4, 1.46, (0, 1, 0), image('danger', 'danger'))
boite('p_liege', (150, -485.42, 15), (172, -485.1, 27), W('liege', (.30, .18, .09), (.42, .27, .14), 1.5, .95), .1)
for i in range(9): panneau('p_note', (152.5 + (i % 5) * 4.2, -484.95, 23.8 - 5.6 * (i // 5)), 3, 4, (0, 1, 0), image(f'pn{i}', f'affiche{i % 5}' if i % 2 else ('morse', 'ratio', 'rappel', 'perdu', 'cantine')[i // 2]), roul=random.uniform(-.09, .09))
boite('p_frigo', (190, -485.3, 1), (201, -475, 24), W('frigo', (.62, .64, .64), rug=.25), .5); boite('p_frigop', (190.3, -474.9, 15.5), (190.9, -474.2, 21), acier, .1); boite('p_frigol', (190, -475.02, 14.4), (201, -474.95, 14.6), noirp)
VOY = boite('voyant', (169.35, -480.75, 10.95), (169.75, -480.4, 11.3), W('voy', (.1, 1, .3), emi=22), .05); LM = [lampe('p_lm', 'POINT', (165.4, -481.6, 10.2), 100, CHAUD, taille=.4), lampe('p_lm2', 'POINT', (169.6, -479.8, 11.2), 12, VERT, taille=.1)]
lampe('p_l1', 'AREA', (165, -452, 36), 4600, CHAUD, (165, -462, 0), 12); lampe('p_l2', 'SPOT', (166, -470, 33), 6500, CHAUD, (166, -483, 7), 2, 50); lampe('p_l3', 'AREA', (200, -415, 30), 1500, BLEU, (160, -470, 5), 10)
VAP = []
for i in range(5): VAP.append(boite('vap', (0, 0, 0), (1, 1, 1), None or W(f'vap{i}', (1, 1, 1))))
cache(*VAP)
def tasse(c, r, h, m, dedans):
    me = D.meshes.new('tasse'); B = bmesh.new(); pr = [(0, 0), (r * .8, 0), (r * .92, h * .08), (r, h), (r * .92, h), (r * .82, h * .13), (0, h * .10)]; vs = [B.verts.new((a, 0, b)) for a, b in pr]; ed = [B.edges.new((vs[i], vs[i + 1])) for i in range(len(vs) - 1)]
    bmesh.ops.spin(B, geom=vs + ed, cent=(0, 0, 0), axis=(0, 0, 1), dvec=(0, 0, 0), angle=2 * math.pi, steps=64); bmesh.ops.remove_doubles(B, verts=B.verts, dist=1e-4); bmesh.ops.recalc_face_normals(B, faces=B.faces); B.to_mesh(me); B.free()
    for p in me.polygons: p.use_smooth = True
    o = lie(O.new('tasse', me), m); o.location = c; return o

# ================================================================ COUR
def ballon(n, c, ra):
    g = (1 + 5 ** .5) / 2; S12 = [Vector(q).normalized() for a in (-1, 1) for b in (-g, g) for q in ((0, a, b), (a, b, 0), (b, 0, a))]; me = D.meshes.new(n); B = bmesh.new(); bmesh.ops.create_icosphere(B, subdivisions=6, radius=ra)
    for f in B.faces:
        k = f.calc_center_median().normalized(); ds = sorted((k.dot(q) for q in S12), reverse=True); f.material_index = 1 if ds[0] > .932 else (2 if ds[0] - ds[1] < .02 and ds[0] < .925 else 0); f.smooth = True
    B.to_mesh(me); B.free(); O.remove(O[n]); o = lie(O.new(n, me))
    for m in (W('bal1', (.72, .72, .69), rug=.38), noirp, gris): me.materials.append(m)
    o.location = c; o.rotation_euler = (c[0], c[1] * 2, .4)
for n, (dx, dy) in {'soccer_ball': (-110.6, -307.0), 'soccer_ball.001': (-109.3, -309.4), 'soccer_ball.002': (-111.6, -309.1)}.items():
    ballon(n, (dx, dy, .64 + .86), .86)
o = O['12.0.921.0']; o.matrix_world = Matrix.Translation((-6.3, -27.55, -.4)) @ o.matrix_world   # le panier de basket : au bout du terrain, face au milieu
def pose_sac(o, p, s, r, penche):
    """debout, appuye vers l'arbre, le fond ecrase sur le sol"""
    lo, hi = bbox(o); c = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z)); M = Matrix.Scale(s, 4) @ Matrix.Rotation(r, 4, 'Z') @ Matrix.Translation(-c) @ o.matrix_world; V_ = np.array([M @ q.co for q in o.data.vertices]); m_ = V_.mean(0); u = Vector(np.linalg.eigh(np.cov((V_ - m_).T))[1][:, 2]); u = -u if u.z < 0 else u
    Q = np.array(u.rotation_difference(Vector(penche).normalized()).to_matrix()); V_ = (V_ - m_) @ Q.T; z0, z1 = V_[:, 2].min(), V_[:, 2].max(); f = z0 + .13 * (z1 - z0); V_[:, 2] = np.maximum(V_[:, 2], f) - f; o.parent = None; o.matrix_world = Matrix.Translation(p); o.data.vertices.foreach_set('co', V_.astype('f').ravel()); o.data.update()
pose_sac(O['tied'], (-113.7, -338.3, .6), 2.6, -.9, (-.16, -.22, 1))
jaune = W('gant', (.72, .55, .03), rug=.42, coat=.2)
def gant(c, rot, s, mir=1):
    mb = D.metaballs.new('gant'); mb.resolution = .05; mb.render_resolution = .035; mb.threshold = .3
    def el(p, r): e = mb.elements.new(); e.co = p; e.radius = r
    def seg(a, b, r, n=9): [el(Vector(a).lerp(Vector(b), i / (n - 1)), r) for i in range(n)]
    seg((0, 0, 0), (0, .55, 0), .52); seg((-.22, .1, 0), (-.24, .55, 0), .42); seg((.22, .1, 0), (.24, .55, 0), .42); seg((-.08, -.2, 0), (-.13, -1.35, 0), .40, 16); seg((.08, -.2, 0), (.13, -1.35, 0), .40, 16)
    for x, l, a in ((-.38, 1.45, -.16), (-.13, 1.72, -.05), (.13, 1.68, .06), (.37, 1.38, .18)): seg((x, .6, 0), (x + a, l, .1), .185, 16)
    seg((mir * .35, .0, 0), (mir * .82, .55, .08), .22, 10); o = lie(O.new('gant', mb), jaune); o.location = c; o.rotation_euler = rot; o.scale = (s, s, s * .62); return o
GANTS = []
def gants_mesh():
    dg = bpy.context.evaluated_depsgraph_get()
    for c, r, mi in (((-108.6, -306.6, 1.0), (.12, .1, 2.0), 1), ((-107.6, -308.3, 1.02), (.1, -.1, 1.15), -1)):
        g = gant((0, 0, 0), (0, 0, 0), 1, mi); g.name = f'gsrc{mi}'; dg.update(); me = D.meshes.new_from_object(g.evaluated_get(bpy.context.evaluated_depsgraph_get())); O.remove(g)
        for p in me.polygons: p.use_smooth = True
        if not me.materials: me.materials.append(jaune)
        o = lie(O.new('GANT', me)); o.location = c; o.rotation_euler = r; o.scale = (1.15, 1.15, .72); GANTS.append(o)
gants_mesh()
cyl('y_mat', (-125, -337.6, 0), (-125, -337.6, 27), .32, gris, 16); boite('y_bras', (-125.3, -337.6, 26.6), (-124.7, -331.5, 27.1), gris, .05); boite('y_tete', (-125.9, -332, 26.2), (-124.1, -329, 26.8), W('sodc', SODIUM, emi=30), .1); lampe('y_l', 'SPOT', (-122, -330.5, 26), 95000, SODIUM, (-116, -333, 0), .8, 105, .8)
lampe('y_porte', 'AREA', (-58, -305, 14), 2600, (.72, .86, 1), (-90, -310, 0), 8)
for i in range(16):
    x = -330 + i * 9 if i < 8 else -215; y = -420 + i * 18; h = random.uniform(18, 40); boite('y_imm', (-250 - 10 * (i % 3), y, -1), (-225 - 10 * (i % 3), y + 14, h), W(f'yimm{i}', (.02, .024, .034), rug=.95))
    for a in range(3):
        for b in range(int(h / 7)):
            if random.random() < .16: boite('y_f', (-224.9 - 10 * (i % 3), y + 1.5 + a * 4.5, 4 + b * 7), (-224.7 - 10 * (i % 3), y + 4 + a * 4.5, 7.5 + b * 7), fen[0])
            else: boite('y_f', (-224.9 - 10 * (i % 3), y + 1.5 + a * 4.5, 4 + b * 7), (-224.7 - 10 * (i % 3), y + 4 + a * 4.5, 7.5 + b * 7), fen[1])
boite('y_loin', (-420, -520, -1.6), (-20, -200, -1), W('loin', (.012, .014, .018), rug=1)); disque((-560, -345, 142), 19, (-85, -312, 7))
# le terrain de basket : un demi-terrain dans l'axe du panier (y = -323), du grillage vers le milieu de la cour
cache('Cube.033', 'Cube.034', '12.0.921.001', '12.0.921.002'); TX0, TX1, TY, TL = -148, -108, -323, 10; PAN = (-143.3, TY, 8.98)
boite('y_terr', (TX0 - .6, TY - TL - .6, .5), (TX1 + .6, TY + TL + .6, .625), herbe); boite('y_raq', (TX0, TY - 3.6, .5), (-134.5, TY + 3.6, .632), W('raquette', (.030, .050, .085), (.055, .085, .135), .8, .8, relief=.4)); ltr = W('lignet', (.52, .51, .47), (.70, .69, .65), 2.5, .8)
def ligne(P, l=.3, z=.645):   # un trait peint au sol, d'un seul tenant
    n = len(P); C_ = P[0] == P[-1]; V_ = []
    for i, p in enumerate(P):
        a, b = (P[i - 1] if i else (P[-2] if C_ else p)), (P[i + 1] if i < n - 1 else (P[1] if C_ else p)); u, w_ = [Vector((q[0] - r[0], q[1] - r[1])) for q, r in ((p, a), (b, p))]; u = u if u.length else w_; w_ = w_ if w_.length else u; u.normalize(); w_.normalize(); t = (u + w_).normalized(); k = Vector((-t.y, t.x)) * l / 2 / max(.5, t.dot(u)); V_ += [(p[0] + k.x, p[1] + k.y, z), (p[0] - k.x, p[1] - k.y, z)]
    me = D.meshes.new('y_ligne'); me.from_pydata(V_, [], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n - 1)]); lie(O.new('y_ligne', me), ltr)
arc = lambda cx, r, a, b, n=48: [(cx + r * math.cos(a + (b - a) * i / n), TY + r * math.sin(a + (b - a) * i / n)) for i in range(n + 1)]
ligne([(TX0, TY - TL), (TX1, TY - TL), (TX1, TY + TL), (TX0, TY + TL), (TX0, TY - TL)]); ligne([(TX0, TY - 3.6), (-134.5, TY - 3.6), (-134.5, TY + 3.6), (TX0, TY + 3.6)]); ligne(arc(-134.5, 3.6, -math.pi / 2, math.pi / 2)); ligne([(TX0, TY - 8.4), *arc(PAN[0], 8.4, -math.pi / 2, math.pi / 2), (TX0, TY + 8.4)]); ligne(arc(TX1, 3.6, math.pi / 2, 1.5 * math.pi))
# le panier : l'arceau orange et le carre du panneau
bpy.ops.mesh.primitive_torus_add(location=PAN, major_radius=.74, minor_radius=.075, major_segments=48, minor_segments=12); bpy.context.object.data.materials.append(W('arceau', (.62, .13, .02), rug=.4)); [boite('y_car', (-144.24, TY + a, z), (-144.20, TY + b, y), noirp) for a, b, z, y in ((-.95, .95, 9.2, 9.32), (-.95, .95, 10.65, 10.77), (-.95, -.83, 9.2, 10.77), (.83, .95, 9.2, 10.77))]

# ================================================================ PLATEAUX (gros plans loin de la scene)
def plateau(x): return Vector((x, 1000, 0))
# cadenas : 4 molettes
A = plateau(1000); boite('z_cuir', A + Vector((-6, .5, -4)), A + Vector((6, 1.2, 4)), cuir); 
for x in (-3.6, 3.6): boite('z_sangle', A + Vector((x - .55, .2, -4)), A + Vector((x + .55, .55, 4)), cuirc, .08); [boite('z_cout', A + Vector((x + s * .42 - .02, .12, -4 + k * .22)), A + Vector((x + s * .42 + .02, .2, -3.88 + k * .22)), strat) for s in (-1, 1) for k in range(36)]
cable('z_anse', [A + Vector(p) for p in ((-1.25, -.35, .9), (-1.2, -.35, 2.0), (0, -.35, 2.75), (1.2, -.35, 2.0), (1.25, -.35, .9))], .24, acier); boite('z_corps', A + Vector((-2.3, -.95, -1.35)), A + Vector((2.3, .25, 1.15)), laiton, .22); boite('z_bande', A + Vector((-1.95, -1.0, -.72)), A + Vector((1.95, -.6, .62)), noirp, .06)
MOL = []; molm = W('molette', (.78, .76, .70), rug=.35)
for i in range(4):
    x = -1.35 + i * .9; cyl('z_mol', A + Vector((x - .33, -.55, -.05)), A + Vector((x + .33, -.55, -.05)), .72, molm, 60); t = texte(f'z_ch{i}', '0', A + Vector((x, -1.285, -.05)), .78, (0, -1, 0), noirp, ep=.004); MOL.append(t)
texte('z_marque', 'VERMISEL', A + Vector((0, -.96, .88)), .24, (0, -1, 0), noirp); texte('z_bas', '4 CHIFFRES', A + Vector((0, -.96, -1.03)), .2, (0, -1, 0), noirp)
lampe('z_l1', 'AREA', A + Vector((-4, -6, 5)), 420, CHAUD, A, 2.5); lampe('z_l2', 'AREA', A + Vector((5, -5, -1)), 120, BLEU, A, 3)
# cartable ouvert (vu de dessus)
B_ = plateau(1100); boite('s_fond', B_ + Vector((-5, -3, -1.6)), B_ + Vector((5, 3, -1.5)), W('doublure', (.10, .085, .06), (.17, .145, .10), 5, .95, relief=.5))
for a, b in (((-6, 2.6, -1.6), (6, 3.6, .35)), ((-6, -3.6, -1.6), (6, -2.6, .35)), ((-6, -3.6, -1.6), (-4.7, 3.6, .3)), ((4.7, -3.6, -1.6), (6, 3.6, .3))): boite('s_bord', B_ + Vector(a), B_ + Vector(b), cuir, .25)
boite('s_t', B_ + Vector((-9, -7, -2)), B_ + Vector((9, 7, -1.7)), strat)
for i, (c, x) in enumerate((((.32, .04, .03), -4.3), ((.03, .13, .28), -3.55), ((.05, .22, .10), -2.9))): boite('s_livre', B_ + Vector((x, -2.3, -1.5)), B_ + Vector((x + .6, 2.35, -.15 - i * .12)), W(f'livre{i}', c, rug=.5), .05); boite('s_page', B_ + Vector((x + .07, -2.25, -1.4)), B_ + Vector((x + .53, 2.3, -.12 - i * .12)), blancp)
for i in range(6): boite('s_copie', B_ + Vector((-1.9 + .05 * i, -1.9, -1.5 + i * .03)), B_ + Vector((1.3 + .04 * i, 2.2, -1.48 + i * .03)), blancp, 0, (0, 0, .08 * i - .3))
CLE = []; K = [O[n] for n in O.keys() if n.startswith('Key.')]; lo = Vector([min(bbox(k)[0][i] for k in K) for i in range(3)]); hi = Vector([max(bbox(k)[1][i] for k in K) for i in range(3)]); c = (lo + hi) / 2
kc = B_ + Vector((1.9, -.35, -1.15)); R = lambda a, b, r, m: CLE.append(cyl('CLE', kc + Vector(a), kc + Vector(b), r, m, 24))
me = bpy.ops.mesh.primitive_torus_add(location=kc + Vector((-.95, .35, .02)), major_radius=.44, minor_radius=.10); CLE.append(bpy.context.object); R((-.55, .2, 0), (1.55, -.6, 0), .10, laiton)
for a, l in ((1.05, .42), (1.35, .55)): p = Vector((-.55 + 2.1 * (a + .25) / 2, .2 - .8 * (a + .25) / 2, 0)); R(p, p + Vector((-.17 * l * 2, -.46 * l * 2, 0)), .085, laiton)
bpy.ops.mesh.primitive_torus_add(location=kc + Vector((-1.45, .75, .08)), major_radius=.42, minor_radius=.035, rotation=(.3, .2, 0)); CLE.append(bpy.context.object); CLE.append(boite('CLE', kc + Vector((-2.45, .85, -.06)), kc + Vector((-1.55, 1.5, .06)), W('porteclef', (.55, .04, .04), rug=.4), .05, (0, 0, .5)))
CLE.append(texte('CLE', 'B212', kc + Vector((-2.0, 1.175, .075)), .30, (0, 0, 1), blancp, haut=(-.48, .88, 0)))
for k in CLE:
    if k.type == 'MESH': 
        if not k.data.materials: k.data.materials.append(laiton)
        for p in k.data.polygons: p.use_smooth = True
lampe('s_l1', 'AREA', B_ + Vector((3, -4, 7)), 520, CHAUD, B_, 1.6); lampe('s_l2', 'AREA', B_ + Vector((-6, 5, 6)), 90, BLEU, B_, 3)
# digicode
C_ = plateau(1200); boite('d_mur', C_ + Vector((-12, .3, -8)), C_ + Vector((12, .8, 8)), W('murdigi', (.30, .34, .35), (.42, .46, .46), .9, .9, relief=.5)); boite('d_corps', C_ + Vector((-2.35, -.35, -3.5)), C_ + Vector((2.35, .35, 2.75)), W('digiacier', (.42, .43, .45), rug=.38, met=1), .18); boite('d_ecr', C_ + Vector((-1.8, -.42, 1.7)), C_ + Vector((1.8, -.3, 2.4)), W('ecrv', (.01, .05, .02), rug=.15), .05); texte('d_et', '_ _ _ _ _ _ _ _', C_ + Vector((0, -.44, 2.02)), .42, (0, -1, 0), W('led', (.2, 1, .35), emi=5), font='consolab')
TOU = {}; tb = W('touche', (.70, .70, .68), rug=.4)
for i, t in enumerate(['1', '2', '3', '4', '5', '6', '7', '8', '9', None, '0', 'OK']):
    if not t: continue
    x = (i % 3 - 1) * 1.42; z = .95 - (i // 3) * 1.22; TOU[t] = boite('touche', C_ + Vector((x - .56, -.62, z - .48)), C_ + Vector((x + .56, -.3, z + .48)), W('tok', (.10, .42, .16), rug=.4) if t == 'OK' else tb, .1); texte('d_t', t, C_ + Vector((x, -.63, z)), .62 if t != 'OK' else .48, (0, -1, 0), noirp if t != 'OK' else blancp, ep=.003)
cyl('d_led', C_ + Vector((-1.42, -.45, -2.7)), C_ + Vector((-1.42, -.3, -2.7)), .14, W('ledr2', (1, .06, .03), emi=18)); panneau('d_cons', C_ + Vector((5.0, .28, .7)), 4.0, .8, (0, -1, 0), image('cons', 'consigne'), roul=-.035); lampe('d_ll', 'POINT', C_ + Vector((-1.42, -.9, -2.7)), 5, (1, .1, .05), taille=.1)
lampe('d_l1', 'AREA', C_ + Vector((-5, -7, 6)), 560, (.80, .90, 1), C_, 2.5); lampe('d_l2', 'POINT', C_ + Vector((7, -4, 6)), 330, VERT, taille=.8)
# fond de tasse
E_ = plateau(1300); boite('t_table', E_ + Vector((-9, -9, -.2)), E_ + Vector((9, 9, 0)), boisf); tasse(E_, 2.0, 3.6, W('porcel', (.78, .76, .70), rug=.16, coat=.6), None); cyl('t_marc', E_ + Vector((0, 0, .46)), E_ + Vector((0, 0, .475)), 1.55, W('cafe', (.82, .76, .66), (.16, .07, .03), 1.6, .3, detail=9), 64)
texte('t_eh', 'e h', E_ + Vector((0, .1, .485)), 1.15, (0, 0, 1), noirp, haut=(0, 1, 0)); texte('t_2', '2 / 2', E_ + Vector((0, -.75, .485)), .42, (0, 0, 1), rouge, haut=(0, 1, 0)); lampe('t_l1', 'AREA', E_ + Vector((-2.5, -2, 9)), 520, CHAUD, E_, 2.2); lampe('t_l2', 'POINT', E_ + Vector((0, 0, 5.2)), 60, CHAUD, taille=.5)
# passage : silhouettes devant les fenetres
G_ = plateau(1400); boite('g_sol', G_ + Vector((-30, -14, -.2)), G_ + Vector((30, 6, 0)), carrelage('gsol', (.20, .24, .26), (.30, .33, .35), (.1, .1, .1), 2.2, .12)); gm = W('gmur', (.16, .20, .23), (.24, .28, .30), .5, .85, relief=.15); vit = W('gvit', (.30, .46, .78), (.17, .28, .54), .15, emi=0)
b = vit.node_tree.nodes['Principled BSDF']; vit.node_tree.links.new(b.inputs['Base Color'].links[0].from_socket, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.5
boite('g_bas', G_ + Vector((-30, 5, 0)), G_ + Vector((30, 5.6, 2.0)), gm); boite('g_haut', G_ + Vector((-30, 5, 9.2)), G_ + Vector((30, 5.6, 14)), gm); boite('g_vit', G_ + Vector((-30, 5.5, 2)), G_ + Vector((30, 5.55, 9.2)), vit)
for i in range(-5, 6): boite('g_p', G_ + Vector((i * 5.2 - .55, 4.9, 2)), G_ + Vector((i * 5.2 + .55, 5.6, 9.2)), gm); boite('g_m', G_ + Vector((i * 5.2 + 2.52, 5.2, 2)), G_ + Vector((i * 5.2 + 2.68, 5.45, 9.2)), noirp); boite('g_t', G_ + Vector((i * 5.2, 5.2, 6.4)), G_ + Vector((i * 5.2 + 5.2, 5.45, 6.55)), noirp); lampe('g_l', 'AREA', G_ + Vector((i * 5.2 + 2.6, 4.7, 6)), 55, BLEU, G_ + Vector((i * 5.2 + 2.6, -5, 0)), 3)
panneau('g_so', G_ + Vector((10.4, 4.85, 11)), 3.6, 1.25, (0, -1, 0), image('gso', 'sortie', emi=4))
# rue : la sortie
fen.append(W('fenr', (1, .50, .15), emi=.5)); menui = W('menuiserie', (.34, .34, .33), rug=.5)
R_ = plateau(1700); boite('r_route', R_ + Vector((-90, -22, -.3)), R_ + Vector((90, 4, 0)), bitume); boite('r_trot', R_ + Vector((-90, 4, -.3)), R_ + Vector((90, 13, .35)), beton, .05); [boite('r_l', R_ + Vector((-60 + i * 12, -9.2, 0)), R_ + Vector((-54 + i * 12, -8.8, .02)), blancp) for i in range(11) if i not in (4, 5)]
boite('r_ecole', R_ + Vector((-37, 42, 0)), R_ + Vector((23, 60, 21)), W('ecole', (.10, .085, .075), (.15, .13, .115), .4, .9)); boite('r_toit', R_ + Vector((-38, 41, 21)), R_ + Vector((24, 61, 22)), noirp)
for a in range(1, 9):
    for b in range(3):
        if (a, b) == (5, 0): continue
        x, z = -40 + a * 7, 3 + b * 6; boite('r_f', R_ + Vector((x, 41.8, z)), R_ + Vector((x + 4, 42, z + 4)), fen[2] if (a, b) == (6, 1) else fen[1]); boite('r_ap', R_ + Vector((x - .3, 41.3, z - .3)), R_ + Vector((x + 4.3, 42, z)), beton)
        for q in (0, 1.9, 3.8): boite('r_mo', R_ + Vector((x + q, 41.65, z)), R_ + Vector((x + q + .2, 41.85, z + 4)), menui)
        for q in (0, 2.5, 3.8): boite('r_mo', R_ + Vector((x, 41.65, z + q)), R_ + Vector((x + 4, 41.85, z + q + .2)), menui)
texte('r_nom', 'COLLÈGE  VERMISEL', R_ + Vector((-7, 41.6, 19.6)), 2.0, (0, -1, 0), W('lettres', (.75, .72, .62), rug=.4, emi=.6), ep=.1); boite('r_mur', R_ + Vector((-40, 13, 0)), R_ + Vector((-9, 14, 3.2)), beton, .05); boite('r_mur2', R_ + Vector((3, 13, 0)), R_ + Vector((26, 14, 3.2)), beton, .05)
for x in (-9, 3): boite('r_pil', R_ + Vector((x - .8, 12.6, 0)), R_ + Vector((x + .8, 14.4, 7)), beton, .1)
for i in range(9): cyl('r_gr', R_ + Vector((3.4 + i * .1, 14 + i * .72, .3)), R_ + Vector((3.4 + i * .1, 14 + i * .72, 6)), .09, noirp, 10)
[boite('r_gb', R_ + Vector((3.3, 14, z)), R_ + Vector((3.5, 20, z + .2)), noirp, 0, (0, 0, -.13)) for z in (1, 5.6)]
for x in (-24, 20):
    cyl('r_lam', R_ + Vector((x, 5.5, 0)), R_ + Vector((x, 5.5, 15)), .2, gris, 14); boite('r_br', R_ + Vector((x - .1, 1.8, 14.8)), R_ + Vector((x + .1, 5.6, 15.1)), gris); boite('r_te', R_ + Vector((x - .5, .6, 14.6)), R_ + Vector((x + .5, 2.4, 14.9)), W('sodr', SODIUM, emi=30), .05); lampe('r_sp', 'SPOT', R_ + Vector((x, 1.5, 14.4)), 5200, SODIUM, R_ + Vector((x, 2, 0)), .4, 125, .7)
for i, x in enumerate((-29, -60, 16, 52)): lo, hi = bbox(O['tree_Mesh']); t = O['tree_Mesh'].copy(); sc.collection.objects.link(t); t.matrix_world = Matrix.Translation(R_ + Vector((x, 26 + 5 * (i % 2), 0))) @ Matrix.Scale(.95, 4) @ Matrix.Rotation(i * 2.1, 4, 'Z') @ Matrix.Translation(-Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))) @ O['tree_Mesh'].matrix_world
lampe('r_fac', 'AREA', R_ + Vector((-7, 20, 3)), 4200, CHAUD, R_ + Vector((-7, 42, 15)), 14).visible_glossy = False; lampe('r_por', 'POINT', R_ + Vector((-3, 16, 8)), 700, CHAUD, taille=.6)
disque(R_ + Vector((62, 330, 118)), 17, R_ + Vector((0, -40, 8))); boite('r_h', R_ + Vector((-300, 14, -1)), R_ + Vector((300, 400, -.1)), W('pel', (.010, .018, .010), rug=1))

# rue : quartier (1 m = 2 unites)
RQ = random.Random(11); P3 = lambda x, y, z: R_ + Vector((x, y, z))
def prisme(n, pts, a, b, m, axe='y', bi=0):
    """extrude un profil : (x, z) le long de y, ou (y, z) le long de x"""
    f = (lambda p, t: P3(p[0], t, p[1])) if axe == 'y' else (lambda p, t: P3(t, p[0], p[1])); k = len(pts); me = D.meshes.new(n); me.from_pydata([f(p, a) for p in pts] + [f(p, b) for p in pts], [], [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [(i, k + i, k + (i + 1) % k, (i + 1) % k) for i in range(k)])
    B = bmesh.new(); B.from_mesh(me); bmesh.ops.recalc_face_normals(B, faces=B.faces)
    if bi: bmesh.ops.bevel(B, geom=B.edges[:], offset=bi, segments=3, profile=.5, affect='EDGES', clamp_overlap=True)
    B.to_mesh(me); B.free(); return lie(O.new(n, me), m)
feuil = W('haie', (.010, .022, .010), (.045, .080, .030), 3.2, .9, relief=1.0); sapin = W('sapin', (.008, .020, .014), (.030, .060, .036), 2.6, .95, relief=1.0); tuile = W('tuile', (.055, .022, .014), (.14, .055, .034), 1.8, .8, relief=.7, etire=(1, .25, 3)); ardoise = W('ardoise', (.020, .024, .032), (.05, .056, .07), 1.8, .6, relief=.6, etire=(1, .25, 3))
def buisson(x, y, z, rx, ry, rz, m=feuil, n=3):
    me = D.meshes.new('buisson'); B = bmesh.new(); bmesh.ops.create_icosphere(B, subdivisions=n, radius=1)
    for q in B.verts: k = 1 + RQ.uniform(-.13, .13); q.co = (q.co.x * rx * k, q.co.y * ry * k, q.co.z * rz * k)
    B.to_mesh(me); B.free(); o = lie(O.new('buisson', me), m); o.location = P3(x, y, z); return o
def haie(x0, x1, y, h, e=1.1):
    n = max(1, round((x1 - x0) / 1.3)); boite('haie', P3(x0, y - e * .7, 0), P3(x1, y + e * .7, h * .85), feuil, .2)
    for i in range(n + 1):
        for z in (.35, .85): buisson(x0 + (x1 - x0) * i / n, y, h * z, 1.05, e, h * .3, n=2)
def conifere(x, y, h, r):
    cyl('tronc', P3(x, y, 0), P3(x, y, h * .2), r * .12, ecorce, 10)
    for i in range(7):
        k = i / 7; me = D.meshes.new('sapin'); B = bmesh.new(); bmesh.ops.create_cone(B, cap_ends=True, segments=22, radius1=r * (1 - k * .88), radius2=r * .10 * (1 - k), depth=h * .27)
        for q in B.verts: w = RQ.uniform(.80, 1.12); q.co.x *= w; q.co.y *= w; q.co.z += RQ.uniform(-.25, .1)
        B.to_mesh(me); B.free(); lie(O.new('sapin', me), sapin).location = P3(x, y, h * (.24 + k * .72))
def fenetre_(x, y, z, l, h, allume, volet):
    boite('f_v', P3(x - l / 2, y - .08, z), P3(x + l / 2, y + .05, z + h), fen[2] if allume else fen[1]); boite('f_a', P3(x - l / 2 - .25, y - .45, z - .22), P3(x + l / 2 + .25, y, z), beton)
    for q in (-l / 2, -.08, l / 2 - .16): boite('f_m', P3(x + q, y - .16, z), P3(x + q + .16, y, z + h), menui)
    for q in (0, h * .62, h - .16): boite('f_m', P3(x - l / 2, y - .16, z + q), P3(x + l / 2, y, z + q + .16), menui)
    if volet: [boite('volet', P3(x + q, y - .2, z - .05), P3(x + q + l * .48, y, z + h + .05), volet, .03) for q in (-l * 1.0, l * .52)]
def maison(x, y, l, p, h, t, mur, toit, volet, lum, pignon=False, chem=1):
    """x, y : milieu de la facade ; lum : fenetres eclairees ; pignon : pignon sur rue"""
    boite('maison', P3(x - l / 2, y, 0), P3(x + l / 2, y + p, h), mur); boite('soub', P3(x - l / 2 - .1, y - .1, 0), P3(x + l / 2 + .1, y + p, 1.1), beton); d = 1.0
    if pignon:
        prisme('m_pi', [(x - l / 2, h), (x + l / 2, h), (x, h + t)], y, y + p, mur); k = t / (l / 2)
        for q in (-1, 1): prisme('m_to', [(x + q * (l / 2 + d), h - d * k), (x, h + t), (x, h + t + .55), (x + q * (l / 2 + d), h - d * k + .55)], y - .9, y + p + .9, toit)
        cyl('m_oe', P3(x, y - .12, h + t * .32), P3(x, y + .1, h + t * .32), .8, fen[2] if 9 in lum else fen[1], 24)
    else:
        prisme('m_to', [(y - d, h - .2), (y - d, h + .3), (y + p / 2, h + t), (y + p + d, h + .3), (y + p + d, h - .2)], x - l / 2 - .8, x + l / 2 + .8, toit, 'x'); cyl('m_go', P3(x - l / 2 - .8, y - d - .15, h), P3(x + l / 2 + .8, y - d - .15, h), .2, gris, 12)
        if 9 in lum or 8 in lum: prisme('m_lu', [(x - 1.7, h + 1), (x + 1.7, h + 1), (x + 1.7, h + 3.6), (x, h + 4.8), (x - 1.7, h + 3.6)], y + .6, y + p / 2, mur); fenetre_(x, y + .55, h + 1.4, 2, 2.1, 9 in lum, None)
    for i in range(chem): cx = x + l * (.28 if i == 0 else -.3); boite('m_ch', P3(cx - .8, y + p * .55, h), P3(cx + .8, y + p * .55 + 1.5, h + t + 1.6), brique, .04); cyl('m_mi', P3(cx, y + p * .55 + .75, h + t + 1.6), P3(cx, y + p * .55 + .75, h + t + 2.3), .35, terrec, 14, .28)
    n = max(2, int(l // 6)); pas = l / n; po = 0 if x > 0 else n - 1
    for i in range(n):
        cx = x - l / 2 + pas * (i + .5)
        for e in range(max(1, int(h // 5.4))):
            if e == 0 and i == po:
                boite('m_po', P3(cx - 1.1, y - .15, .5), P3(cx + 1.1, y + .05, 5), volet, .04); boite('m_se', P3(cx - 1.6, y - 1.6, 0), P3(cx + 1.6, y, .5), beton, .05); boite('m_au', P3(cx - 1.8, y - 1.7, 5.4), P3(cx + 1.8, y, 5.7), toit, .04)
                boite('m_ap', P3(cx + 1.45, y - .4, 4.1), P3(cx + 1.75, y - .05, 4.7), ampoule, .05); lampe('m_lp', 'POINT', P3(cx + 1.6, y - 1.1, 4.3), 130, CHAUD, taille=.25)
            else: fenetre_(cx, y, 2 + e * 5.4, 2.1, 2.7, (e * n + i) in lum, volet)
def voiture(x, y, m, s=1):
    P = lambda *q: [(x + s * a, b) for a, b in q]; L_ = 3.5; prisme('v_ca', P((-4.2, .75), (-4.3, 1.5), (-3.9, 1.95), (-2.2, 2.1), (3.2, 2.05), (4.1, 1.75), (4.3, 1.2), (4.2, .75)), y, y + L_, m, bi=.16)
    prisme('v_vi', P((-2.2, 2.0), (-1.0, 3.0), (1.7, 3.05), (3.0, 2.0)), y + .22, y + L_ - .22, verre, bi=.1); prisme('v_to', P((-1.2, 2.94), (-.9, 3.12), (1.6, 3.17), (1.95, 2.94)), y + .18, y + L_ - .18, m, bi=.08)
    for a in (-2.2, -.05, .35, 2.95): prisme('v_mo', P((a, 2.0), (a + .16, 2.0), ({-2.2: -.92, 2.95: 1.75}.get(a, a) + .16, 3.02), ({-2.2: -.92, 2.95: 1.75}.get(a, a), 3.02)), y + .17, y + L_ - .17, m)
    for a in (-2.6, 2.6):
        for b in (y - .03, y + L_ - .55): cyl('v_ro', P3(x + a, b, .78), P3(x + a, b + .58, .78), .78, pneu, 28); cyl('v_ja', P3(x + a, b - .03, .78), P3(x + a, b + .1, .78), .46, acier, 10)
    boite('v_ph', P3(x + s * -4.36, y + .25, 1.3), P3(x + s * -4.0, y + .95, 1.65), blancp, .05); boite('v_fe', P3(x + s * 4.02, y - .04, 1.35), P3(x + s * 4.3, y + .8, 1.75), rouge, .05); boite('v_bs', P3(x - 4, y - .05, 1.12), P3(x + 4, y + .02, 1.22), noirp); [boite('v_pg', P3(x + s * a, y - .08, 1.62), P3(x + s * a + .4, y, 1.72), acier) for a in (-.1, 2.0)]
brique = W('brique', (.10, .035, .022), (.19, .075, .05), 2.2, .9, relief=.5); terrec = W('terrecuite', (.22, .08, .04), rug=.9); pneu = W('pneu', (.012, .012, .013), rug=.85); ampoule = W('ampoule', (1, .75, .42), emi=9)
crep = [W(f'crepi{i}', a, tuple(1.25 * q for q in a), .7, .92, relief=.2) for i, a in enumerate(((.30, .25, .17), (.24, .15, .10), (.25, .26, .26), (.33, .29, .23), (.17, .20, .22)))]; vol_ = [W(f'volet{i}', a, rug=.55) for i, a in enumerate(((.05, .12, .16), (.12, .04, .03), (.05, .11, .06), (.16, .15, .13)))]
# maisons voisines, puis rangee de derriere et immeubles au loin
maison(-52, 25, 21, 16, 11, 7, crep[0], tuile, vol_[0], (3, 8), chem=2); maison(-76, 29, 18, 16, 11, 9, crep[2], ardoise, vol_[1], (0, 9), True)
maison(39.5, 26, 19, 16, 11, 9, crep[3], tuile, vol_[2], (1, 4, 9), True); maison(62.5, 24, 21, 16, 11, 7, crep[1], ardoise, vol_[3], (2, 4))
for i, (x, y, l) in enumerate(((-96, 74, 22), (-72, 70, 20), (-50, 78, 21), (34, 76, 20), (57, 70, 22), (80, 76, 21), (103, 72, 20))): maison(x, y, l, 15, 11 if i % 3 else 16.2, 7 + i % 2, crep[(i * 2 + 1) % 5], (tuile, ardoise)[i % 2], vol_[i % 4], {RQ.randrange(9), RQ.randrange(6)}, i % 2 == 0)
for x, y, l, h in ((-128, 170, 34, 62), (-84, 190, 30, 78), (-40, 205, 38, 66), (118, 190, 32, 60), (160, 180, 36, 72)):
    boite('r_im', P3(x, y, 0), P3(x + l, y + 20, h), crep[4]); boite('r_it', P3(x + 6, y + 4, h), P3(x + 14, y + 12, h + 4), noirp)
    for a in range(int(l // 5)):
        for b in range(int(h // 6) - 1): boite('r_if', P3(x + 1.5 + a * 5, y - .1, 5 + b * 6), P3(x + 4.3 + a * 5, y + .1, 8.4 + b * 6), fen[2] if RQ.random() < .22 else fen[1])
# clocher
boite('r_cl', P3(44, 128, 0), P3(54, 138, 40), beton); prisme('r_cf', [(43, 40), (55, 40), (49, 62)], 127, 139, ardoise); boite('r_ce', P3(47, 127.8, 30), P3(51, 128, 36), fen[2])
# jardins
haie(-62, -53.5, 14, 3.2); haie(-49, -41.5, 14, 3.2); haie(27.5, 33.5, 14, 3.0); haie(38, 49, 14, 3.2); haie(52, 73, 14, 3.6); haie(-86, -66, 14, 3.4)
for g in (33.8, -53.2):
    for x in (g, g + 3.8): boite('r_pp', P3(x - .3, 13.4, 0), P3(x + .3, 14.6, 4), beton, .06)
    [boite('r_pt', P3(g + .4 + i * .42, 13.9, .4), P3(g + .62 + i * .42, 14.05, 3.3 + .25 * math.sin(i * .45)), menui) for i in range(8)]; [boite('r_pt', P3(g + .3, 14.05, z), P3(g + 3.6, 14.15, z + .2), menui) for z in (1, 2.6)]
for x, y, h, r_ in ((-65, 34, 23, 4.0), (27, 36, 19, 3.2), (51, 32, 21, 3.6), (-41, 64, 30, 5.0), (28, 62, 28, 4.6), (-18, 74, 36, 6)): conifere(x, y, h, r_)
for i in range(11):
    x = -36 + i * 5.7
    if not -11 < x < 5: buisson(x, 38.5 + RQ.uniform(-.8, .8), 2.2, 2.6 + RQ.random(), 1.8, 2.4 + RQ.random())
# college : entree, corniche, horloge, drapeaux, toit
for x in (-6.2, -2.9): boite('r_po', P3(x, 41.7, .9), P3(x + 3.1, 41.95, 7.2), W('hall', (.45, .62, .42), rug=.3, emi=.28)); [boite('r_pm', P3(x + a, 41.5, .9), P3(x + a + .25, 41.8, 7.2), noirp) for a in (0, 2.85)]; [boite('r_pm', P3(x, 41.5, z), P3(x + 3.1, 41.8, z + .3), noirp) for z in (.9, 3.4, 6.9)]
boite('r_au', P3(-8.4, 36.6, 7.7), P3(2.4, 42, 8.3), beton, .08); [cyl('r_ac', P3(x, 37.2, 0), P3(x, 37.2, 7.7), .22, gris, 14) for x in (-7.8, 1.8)]; [boite('r_ma', P3(-7.6, 38.8 + i, 0), P3(1.6, 42, .3 * (i + 1)), beton, .04) for i in range(3)]; lampe('r_ha', 'AREA', P3(-3, 39.4, 7.5), 260, CHAUD, P3(-3, 39, 0), 3)
boite('r_ch', P3(-7, 14, -.05), P3(1, 39, .06), beton); boite('r_so', P3(-37.2, 41.7, 0), P3(23.2, 42, 2), beton); [boite('r_co', P3(-37.3, 41.5, z), P3(23.3, 42, z + .35), beton) for z in (8.05, 14.05)]
for x in (-37, 22.4): cyl('r_go', P3(x + .3, 41.6, 0), P3(x + .3, 41.6, 21), .2, gris, 12)
for x, l, h in ((-31, 3, 4), (-20, 5, 2.4), (10, 3, 4), (16, 5, 2.2)): boite('r_ed', P3(x, 47, 22), P3(x + l, 50, 22 + h), brique if h > 3 else gris, .05)
cyl('r_an', P3(4, 50, 22), P3(4, 50, 30), .1, gris, 8); [boite('r_an', P3(4 - k, 49.95, z), P3(4 + k, 50.05, z + .1), gris) for k, z in ((1.6, 29), (1.2, 28), (.8, 27))]
for k, c_ in enumerate(((.02, .04, .25), (.6, .6, .6), (.45, .02, .02))): prisme('r_dr', [(4.6 + k * 1.1, 10.0 - .12 * k), (5.7 + k * 1.1, 9.88 - .12 * k), (5.7 + k * 1.1, 12.3 - .25 * k), (4.6 + k * 1.1, 12.4 - .25 * k)], 39.4 - k * .15, 39.45 - k * .15, W(f'drap{k}', c_, rug=.9))
cyl('r_ha', P3(4.5, 42, 8.6), P3(4.5, 39.2, 12.8), .1, acier, 10)
# grilles sur le mur
for x0, x1 in ((-39.5, -10), (4, 25.5)):
    [boite('r_gz', P3(x0, 13.42, z), P3(x1, 13.58, z + .14), noirp) for z in (3.6, 5.7)]
    for i in range(int((x1 - x0) / .95)): boite('r_gz', P3(x0 + i * .95, 13.45, 3.2), P3(x0 + i * .95 + .11, 13.55, 6.2), noirp)
# trottoir et chaussee
[boite('r_jo', P3(-90 + i * 4, 4.9, .34), P3(-89.93 + i * 4, 13, .356), noirp) for i in range(45)]; boite('r_bo', P3(-90, 4, 0), P3(90, 4.9, .42), W('bordure', (.30, .30, .29), (.42, .42, .40), .8, .9, relief=.3), .06)
[boite('r_pa', P3(-9.2 + i * 2.1, -17, 0), P3(-8.1 + i * 2.1, 3.4, .025), W('peinture', (.16, .16, .155), (.40, .40, .38), 1.1, .85)) for i in range(7)]; [cyl('r_pl', P3(x, y, 0), P3(x, y, .03), 1.2, W('fonte', (.05, .05, .052), rug=.45, met=.8), 32) for x, y in ((15, -4), (-22, -13))]
[boite('r_ca', P3(x - 1.2, 3.1, .0), P3(x + 1.2, 4.0, .03), noirp) for x in (-17, 25)]
# mobilier : abribus, banc, poubelles, panneaux, boite aux lettres, bancs, velos
for x in (24.4, 33): boite('r_ab', P3(x, 11.6, .35), P3(x + .2, 11.8, 5.6), noirp); boite('r_ab', P3(x, 8.4, .35), P3(x + .2, 8.6, 5.4), noirp)
boite('r_at', P3(23.9, 7.8, 5.5), P3(33.7, 12.2, 5.8), noirp, .06); vt = W('vitrabri', (.55, .70, .72), rug=.05); vt.node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value = 1; vt.node_tree.nodes['Principled BSDF'].inputs['IOR'].default_value = 1.05
boite('r_av', P3(24.6, 11.68, .9), P3(33, 11.74, 5.3), vt); boite('r_as', P3(26, 10.2, 1.5), P3(31, 11.2, 1.7), bois, .04); [boite('r_as', P3(x, 10.5, .35), P3(x + .15, 10.9, 1.5), noirp) for x in (26.6, 30.2)]; lampe('r_al', 'AREA', P3(28.8, 10, 5.4), 90, (.8, .92, 1), P3(28.8, 10, 0), 2)
panneau('r_ap', P3(24.35, 10.1, 3.1), 2.2, 3.4, (-1, 0, 0), image('rap', 'affiche1', emi=.5)); boite('r_ai', P3(24.38, 8.9, 1.2), P3(24.55, 11.3, 5), noirp); panneau('r_ap2', P3(31.6, 11.6, 3.6), 1.6, 2.24, (0, -1, 0), image('rap2', 'affiche3', emi=.25))
texte('r_bus', 'BUS', P3(28.8, 7.75, 5.65), .75, (0, -1, 0), W('busl', (.9, .8, .3), emi=1.6), ep=.02)
for x, y in ((9, 11.8), (-28.5, 11.8)): cyl('r_pb', P3(x, y, .35), P3(x, y, 2.3), .5, vol_[2], 24, .62); cyl('r_pb', P3(x, y, 2.3), P3(x, y, 2.45), .7, noirp, 24)
cyl('r_pn', P3(-13, 5.6, .35), P3(-13, 5.6, 7.4), .11, acier, 12); prisme('r_pr', [(-14.3, 5.6), (-11.7, 5.6), (-13, 7.9)], 5.38, 5.44, W('sigr', (.65, .03, .03), rug=.35)); prisme('r_pr', [(-13.85, 5.85), (-12.15, 5.85), (-13, 7.35)], 5.33, 5.37, W('sigb', (.75, .75, .72), rug=.35)); boite('r_pq', P3(-14.1, 5.36, 4.5), P3(-11.9, 5.44, 5.3), W('sigb2', (.75, .75, .72), rug=.35), .02); texte('r_pe', 'ÉCOLE', P3(-13, 5.33, 4.9), .55, (0, -1, 0), noirp, ep=.01)
boite('r_bl', P3(12, 11.6, 1.6), P3(13.5, 12.6, 3.7), W('poste', (.70, .48, .03), rug=.35), .12); boite('r_bl', P3(12.6, 12, .35), P3(12.9, 12.3, 1.6), gris); boite('r_bf', P3(12.25, 11.55, 3.05), P3(13.25, 11.62, 3.2), noirp)
for x in (-34.5,): boite('r_bc', P3(x, 10.3, 1.5), P3(x + 4, 11.6, 1.65), bois, .05); boite('r_bc', P3(x, 11.5, 1.9), P3(x + 4, 11.65, 2.9), bois, .05); [boite('r_bc', P3(x + a, 10.4, .35), P3(x + a + .15, 11.6, 1.5), noirp) for a in (.4, 3.4)]
# voitures garees, fils electriques, lampadaires en plus
voiture(-22, .2, W('car1', (.10, .012, .014), rug=.25, coat=.8), 1); voiture(-32.6, .3, W('car2', (.035, .055, .09), rug=.25, coat=.8), -1); voiture(49, .2, W('car3', (.18, .18, .19), rug=.3, met=.5, coat=.6), 1)
for x in (-42, 35.8, 91): cyl('r_te', P3(x, 12.2, 0), P3(x, 12.2, 24), .3, boisv, 14, .22); boite('r_te', P3(x - .12, 10.6, 22.6), P3(x + .12, 13.8, 22.9), boisv); [cyl('r_is', P3(x, 12.2 + d, 22.9), P3(x, 12.2 + d, 23.4), .12, blancp, 10) for d in (-1.4, 0, 1.4)]
for a, b in ((-140, -42), (-42, 35.8), (35.8, 91)):
    for d in (-1.4, 0, 1.4): cable('r_fil', [P3(a, 12.2 + d, 23.4), P3((a + b) / 2, 12.2 + d, 23.4 - abs(b - a) * .032), P3(b, 12.2 + d, 23.4)], .045, noirp)
for x in (-68, 62): cyl('r_lam', P3(x, 5.5, 0), P3(x, 5.5, 15), .2, gris, 14); boite('r_te', P3(x - .5, .6, 14.6), P3(x + .5, 2.4, 14.9), D.materials['R_sodr'], .05); boite('r_br', P3(x - .1, 1.8, 14.8), P3(x + .1, 5.6, 15.1), gris); lampe('r_sp', 'SPOT', P3(x, 1.5, 14.4), 5200, SODIUM, P3(x, 2, 0), .4, 125, .7)
for x in (-52, 39.5, 62, -76): lampe('r_ja', 'AREA', P3(x, 16, 2), 850, SODIUM, P3(x, 26, 9), 9).visible_glossy = False
for x, y in ((-70, 60), (50, 60), (90, 62)): lampe('r_j2', 'POINT', P3(x, y, 14), 5200, SODIUM, taille=2).visible_glossy = False

# ================================================================ TOUT AUTOUR : la cour et la vue de la fenetre (plus de terrain nu ni de bord du monde)
RQ0, P30, RQ = RQ, P3, random.Random(23)
def repere(b, w, s=1.0):
    """P3 local : x le long de la rue, y vers le fond (direction w), s = echelle"""
    b, w = Vector(b), Vector((*w, 0)); u = Vector((w.y, -w.x, 0)); return lambda x, y, z: b + (u * x + w * y + Vector((0, 0, z))) * s
def arbre(x, y, h, r=0):
    o = O['tree_Mesh']; lo, hi = bbox(o); t = o.copy(); sc.collection.objects.link(t); t.matrix_world = Matrix.Translation(P3(x, y, 0)) @ Matrix.Scale(h / (hi.z - lo.z), 4) @ Matrix.Rotation(r, 4, 'Z') @ Matrix.Translation(-Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))) @ o.matrix_world
def immeuble(x, y, l, h, m, p=16, part=.2):
    boite('q_im', P3(x, y, 0), P3(x + l, y + p, h), m); boite('q_it', P3(x + l * .3, y + 4, h), P3(x + l * .3 + 6, y + 10, h + 3), noirp); boite('q_ic', P3(x - .4, y - .4, h - .8), P3(x + l + .4, y + p + .4, h), noirp)
    for a in range(int(l // 5)):
        for b in range(int((h - 3) // 6)): boite('q_if', P3(x + 1.4 + a * 5, y - .12, 3 + b * 6), P3(x + 4.0 + a * 5, y + .1, 6.4 + b * 6), fen[2] if RQ.random() < part else fen[1])
def colline(x0, x1, y, h, m, n=60, lum=40):
    f = [RQ.uniform(0, 6.3) for _ in range(4)]; H = lambda t: h * (.62 + .22 * math.sin(t * 5 + f[0]) + .11 * math.sin(t * 13 + f[1]) + .04 * math.sin(t * 37 + f[2]) + .025 * math.sin(t * 90 + f[3]))
    prisme('q_co', [(x0, -20)] + [(x0 + (x1 - x0) * i / n, H(i / n)) for i in range(n + 1)] + [(x1, -20)], y, y + 30, m)
    for _ in range(lum): t = RQ.random(); z = H(t) * RQ.uniform(.12, .75); x = x0 + (x1 - x0) * t; r = RQ.uniform(.5, .9) * y / 700; boite('q_cl', P3(x - r, y - 1.5, z - r), P3(x + r, y - .5, z + r), RQ.choice((fen[2], fen[2], D.materials['R_sodr'])))
def reverbere(x, y, h, W_, sens=-1): cyl('q_la', P3(x, y, 0), P3(x, y, h), .22, gris, 12); boite('q_lb', P3(x - .12, y, h - .3), P3(x + .12, y + sens * 3, h), gris); boite('q_lt', P3(x - .5, y + sens * 2, h - .55), P3(x + .5, y + sens * 4, h - .2), D.materials['R_sodr'], .05); lampe('q_ls', 'POINT', P3(x, y + sens * 3, h - 1.6), W_, SODIUM, taille=.7)
def feuilles(n, zone, z, t=.26):   # feuilles mortes, en un seul objet
    V_, F = [], []
    for _ in range(n):
        x, y = zone(); a = RQ.uniform(0, 6.3); r = t * RQ.uniform(.6, 1.2); k = len(V_)
        for q, l in ((0, 1.3), (1.2, .6), (2.4, .55), (3.14, 1), (3.9, .55), (5.1, .6)): V_.append((x + r * l * math.cos(a + q), y + r * l * math.sin(a + q), z + RQ.uniform(.01, .10)))
        F.append(tuple(range(k, k + 6)))
    me = D.meshes.new('feuilles'); me.from_pydata(V_, [], F); lie(O.new('feuilles', me), W('feuille', (.10, .045, .012), (.26, .13, .03), 6, .85))
nuitm = [W(f'nuit{i}', a, tuple(1.4 * q for q in a), .5, .95) for i, a in enumerate(((.050, .052, .062), (.070, .060, .055), (.040, .046, .060), (.060, .062, .066)))]; crete = [W('crete0', (.010, .015, .026), rug=1), W('crete1', (.016, .024, .040), rug=1)]; pre = W('pre', (.010, .018, .010), (.022, .034, .018), .3, 1)

# ---- derriere la cour : jardins, deux rangs de maisons, immeubles, collines
boite('q_sol', (-2400, -2400, -1.9), (-60, 900, -1.55), pre)
for cote in 'OS':
    OU = cote == 'O'; P3 = repere((-152, -330, -1), (-1, 0), 1.4) if OU else repere((-127, -347, -1), (0, -1), 1.4)
    # la haie et les arbustes au ras de la cloture, puis la ruelle
    if OU: haie(-7, 62, 3.6, 3.0, 1.3)
    else: haie(-26, 6, 3.6, 3.0, 1.3)
    boite('q_ru', P3(-70, 11, -.3), P3(80, 17, .06), bitume); boite('q_tr', P3(-70, 17, -.3), P3(80, 19, .3), beton, .04)
    L1 = ((-17, 24, 19, crep[3], tuile, (1, 3, 4), 1), (7, 26, 20, crep[0], ardoise, (3, 5, 8), 0), (31, 24, 18, crep[1], tuile, (0, 9), 1), (55, 26, 21, crep[2], ardoise, (2, 4), 0)) if OU else ((-16, 25, 20, crep[2], tuile, (1, 5, 8), 0), (9, 24, 19, crep[0], ardoise, (2, 3, 9), 1), (33, 26, 20, crep[3], tuile, (0, 4), 0), (57, 24, 19, crep[1], tuile, (1, 9), 1))
    for i, (x, y, l, mu, to, lu, pi_) in enumerate(L1):
        maison(x, y, l, 15, 11, 7 + 2 * pi_, mu, to, vol_[(i + OU) % 4], lu, bool(pi_), 1 + i % 2); haie(x - l / 2, x + l / 2 - 4.5, 20.3, 2.4, .9); lampe('q_ja', 'AREA', P3(x + 3, 15, 3), 260, SODIUM, P3(x, 26, 9), 9).visible_glossy = False
        if i % 2: conifere(x + 12.2, 23, 17 + 3 * i, 3.0)
        else: arbre(x + 12.2, 21.5, 24)
    for i in range(6): x = -52 + i * 25; maison(x, 56 + 3 * (i % 2), 21, 15, 16.2 if i % 3 else 11, 8, crep[(i + 2 * OU) % 5], (ardoise, tuile)[i % 2], vol_[i % 4], {RQ.randrange(9), RQ.randrange(8), RQ.randrange(6)}, i % 2 == 0)
    for x in (-34, 20, 70): lampe('q_j2', 'POINT', P3(x, 47, 13), 3200, SODIUM, taille=2).visible_glossy = False
    for x, h in ((-30, 17), (-4.5, 17), (19.5, 17), (44, 17)): reverbere(x, 17.6, h, 650)
    for i, (x, y, l, h) in enumerate(((-150, 120, 34, 44), (-108, 104, 28, 34), (-70, 118, 36, 50), (-26, 106, 30, 36), (10, 122, 32, 58), (50, 108, 36, 40), (94, 124, 30, 54), (132, 112, 36, 38), (176, 130, 34, 50))): immeuble(x, y, l, h, nuitm[i % 4])
    colline(-900, 900, 560, 62, crete[1]); colline(-1300, 1300, 800, 118, crete[0], lum=26)
# le jardin de M. Ratio, derriere la palissade : cabanon, sapin, corde a linge
P3 = repere((-152, -347, -1), (-1, 0), 1.4); boite('q_ca', P3(-11, 4, 0), P3(-4, 9, 6), bois, .03); prisme('q_ct', [(-11.8, 5.8), (-3.2, 5.8), (-7.5, 8.8)], 3.3, 9.7, ardoise); boite('q_cf', P3(-8.6, 3.85, 2.6), P3(-6.4, 4.05, 4.6), fen[2]); boite('q_cm', P3(-7.58, 3.7, 2.6), P3(-7.42, 3.86, 4.6), menui); boite('q_cm', P3(-8.6, 3.7, 3.55), P3(-6.4, 3.86, 3.7), menui); conifere(-14.5, 8, 19, 3.4); conifere(-1, 10, 14, 2.6); arbre(-19, 14, 19, 2)

# ---- la cour elle-meme : banc, poubelle, table de ping-pong, marelle, feuilles mortes
P3 = lambda x, y, z: Vector((x, y, z + .6)); craie = W('craie', (.42, .42, .40), (.62, .62, .58), 3, .95); beton2 = W('beton2', (.17, .17, .165), (.27, .27, .26), 1.4, .85, relief=.3)
boite('k_ba', P3(-129.6, -343.6, 1.5), P3(-122.4, -341.9, 1.68), bois, .05); [boite('k_ba', P3(-129.6, -343.9, z), P3(-122.4, -343.7, z + .55), bois, .05) for z in (2.15, 2.95)]; [boite('k_bp', P3(x, -343.95, 0), P3(x + .22, -342, 1.5), noirp, .03) for x in (-128.8, -123.4)]; [boite('k_bp', P3(x, -344.05, 1.4), P3(x + .22, -343.85, 3.5), noirp, .03) for x in (-128.8, -123.4)]
cyl('k_po', P3(-111.4, -343.6, 0), P3(-111.4, -343.6, 2.9), .85, vol_[2], 32, 1.0); cyl('k_po', P3(-111.4, -343.6, 2.9), P3(-111.4, -343.6, 3.1), 1.08, noirp, 32)
P3 = lambda x, y, z: Vector((x - .8, y + 17.6, z + .6)); boite('k_pp', P3(-135.5, -318, 2.35), P3(-126.5, -313, 2.65), W('pingpong', (.03, .11, .09), rug=.6), .04); boite('k_pl', P3(-135.5, -315.55, 2.66), P3(-126.5, -315.45, 2.67), craie); boite('k_pf', P3(-131.06, -318.3, 2.65), P3(-130.94, -312.7, 3.2), acier); [boite('k_pi', P3(x, -317.1, 0), P3(x + .7, -313.9, 2.35), beton2, .05) for x in (-134, -128.7)]
P3 = lambda x, y, z: Vector((x, y, z + .6)); MA = Vector((-102.6, -314, .612)); ma = lambda a, b: MA + Matrix.Rotation(-1.68, 3, 'Z') @ Vector((a, b, 0))
def trait(a, b): p, q = ma(*a), ma(*b); d = (q - p).length; o = boite('k_ma', (-d / 2 - .06, -.06, 0), (d / 2 + .06, .06, .012), craie); o.location = (p + q) / 2; o.rotation_euler = (0, 0, math.atan2(q.y - p.y, q.x - p.x))
def case(a, b, l=1.7, c=1.7): P = ((a, b), (a + l, b), (a + l, b + c), (a, b + c)); [trait(P[i], P[(i + 1) % 4]) for i in range(4)]
for i, dbl in enumerate((0, 0, 0, 1, 0, 1)): [case(i * 1.7, b) for b in ((-1.7, 0) if dbl else (-.85,))]
case(-1.9, -1.7, 1.9, 3.4); case(10.2, -1.7, 2.1, 3.4)
for t, a in (('TERRE', -.95), ('CIEL', 11.25)): texte('k_mt', t, ma(a, 0) + Vector((0, 0, .01)), .85, (0, 0, 1), craie, haut=tuple((ma(1, 0) - ma(0, 0)) * 1))
def pres_arbres():
    x, y = RQ.choice(((-117, -342), (-134, -341), (-147, -339))); return min(-81, max(-151.5, x + RQ.gauss(0, 6))), max(-346.3, y + abs(RQ.gauss(0, 5.5)) - 3)
feuilles(420, pres_arbres, .62); feuilles(120, lambda: (RQ.uniform(-151, -92), RQ.uniform(-346, -309)), .62)

# ---- la vue de la fenetre : mur du college, trottoirs, commerces, square, voitures, rangees d'immeubles, collines
P3 = repere((0, 0, -30), (0, 1)); boite('w_so', P3(-700, 20, -.9), P3(700, 860, -.4), pre)
boite('w_mu', P3(-200, 84, 0), P3(200, 85, 3), beton, .05); [boite('w_gr', P3(-200, 84.4, z), P3(200, 84.6, z + .16), noirp) for z in (3.5, 6)]; [boite('w_gr', P3(-140 + i * 1.6, 84.42, 3), P3(-139.8 + i * 1.6, 84.58, 6.5), noirp) for i in range(170)]
for a, b in ((88, 95), (112, 119)): boite('w_tr', P3(-200, a, -.2), P3(200, b, .35), beton, .05)
for i in [i for i in range(34) if not -30 < -170 + i * 10 < 0]: boite('w_li', P3(-170 + i * 10, 103.3, .1), P3(-165 + i * 10, 103.7, .13), blancp)
[boite('w_pa', P3(-22 + i * 2.6, 96, .1), P3(-20.6 + i * 2.6, 111, .13), blancp) for i in range(7)]
for i, x in enumerate((-120, -106, -84, -70, -57, 12, 26, 53, 67, 95)): voiture(x, 108, (W('car1', (.10, .012, .014), rug=.25), W('car2', (.035, .055, .09), rug=.25), W('car3', (.18, .18, .19), rug=.3), W('car4', (.22, .20, .15), rug=.3))[i % 4], (-1, 1)[i % 2])
haie(-130, -28, 122, 2.6, 1.1); haie(-6, 125, 122, 2.6, 1.1)
for i, (x, h) in enumerate(((-118, 13), (-96, 11), (-74, 14), (-53, 11), (-9, 12), (12, 14), (31, 12), (52, 13), (73, 12), (94, 14))):
    if i % 3 == 1: conifere(x, 131, h, 2.6)
    else: arbre(x, 130, h + 3, i * 1.3)
for i in range(26): buisson(-128 + i * 10 + RQ.uniform(-2, 2), 126 + RQ.uniform(0, 14), 1, 1.8 + RQ.random(), 1.5, 1.4 + RQ.random())
for x in (-88, -36, 18, 60): boite('w_bc', P3(x, 127, 1.4), P3(x + 5, 128.4, 1.6), bois, .04); boite('w_bc', P3(x, 128.3, 1.9), P3(x + 5, 128.5, 3), bois, .04); reverbere(x + 8, 124, 11, 900)
vit = W('vitrine', (.55, .36, .16), (1, .72, .38), .5, .5, emi=.22); vit2 = W('vitrine2', (.30, .46, .52), (.62, .86, .95), .5, .5, emi=.2)
for x, nom, v_, c_ in ((-88, 'BOULANGERIE', vit, (.24, .10, .03)), (-46, 'CAFÉ DE LA PLACE', vit, (.20, .02, .02)), (-4, 'PHARMACIE', vit2, (.02, .15, .06)), (38, 'LIBRAIRIE', vit, (.03, .07, .20)), (80, 'PRESSING', vit2, (.10, .10, .12))):
    m = W('ens' + nom[:4], c_, rug=.5); boite('w_co', P3(x, 147.6, 0), P3(x + 26, 150, 7.6), m, .05); boite('w_cv', P3(x + 1.2, 147.4, 1.2), P3(x + 10.5, 147.65, 5), v_); boite('w_cv', P3(x + 15.5, 147.4, 1.2), P3(x + 24.8, 147.65, 5), v_); boite('w_cp', P3(x + 11.5, 147.35, .2), P3(x + 14.5, 147.65, 5), fen[1])
    for d in (1.2, 15.5):
        for q in (0, 3, 6.1, 9.15): boite('w_cm', P3(x + d + q, 147.25, 1.2), P3(x + d + q + .16, 147.4, 5), noirp)
        for q in range(9): h_ = RQ.uniform(.5, 1.7); boite('w_cs', P3(x + d + .4 + q, 147.32, 1.2), P3(x + d + 1.1 + q, 147.39, 1.2 + h_), RQ.choice((noirp, bois, vol_[1], vol_[2])))
        boite('w_st', P3(x + d - .4, 145.4, 5.0), P3(x + d + 9.7, 147.6, 5.25), m, .04)
    texte('w_ct', nom, P3(x + 13, 147.5, 6.35), 1.9, (0, -1, 0), W('enst', (1, .93, .78), emi=1.8), ep=.03); lampe('w_cl', 'AREA', P3(x + 13, 145.5, 5.5), 260, CHAUD if v_ is vit else (.75, .92, 1), P3(x + 13, 141, 0), 9)
croix = W('croix', (.10, 1, .32), emi=5); boite('w_cx', P3(20.5, 146.6, 9), P3(22, 147, 13.5), croix); boite('w_cx', P3(19, 146.6, 10.5), P3(23.5, 147, 12), croix)
for i in range(11): immeuble(-262 + i * 47 + RQ.uniform(-3, 3), 200, 34, (30, 36, 27, 38, 33)[i % 5], nuitm[i % 4])
for i in range(14): immeuble(-420 + i * 60 + RQ.uniform(-6, 6), 262, 42, (40, 47, 36, 44)[i % 4], nuitm[(i + 1) % 4], part=.14)
for x, l, h in ((-330, 34, 64), (-210, 30, 74), (-118, 34, 60), (70, 30, 76), (150, 36, 64), (290, 34, 72)): immeuble(x, 350, l, h, nuitm[2], part=.25)
boite('w_eg', P3(20, 232, 0), P3(30, 242, 46), beton2); prisme('w_ef', [(19, 46), (31, 46), (25, 66)], 231, 243, ardoise); boite('w_eh', P3(23.5, 231.8, 38), P3(26.5, 232, 43), fen[2])
colline(-700, 700, 620, 66, crete[1], lum=46); colline(-700, 700, 780, 108, crete[0], lum=22)
RQ, P3 = RQ0, P30

# tableau noir : chargement, menu, aide, credits
M_ = plateau(2700); mtab = W('murtableau', (.50, .47, .40), (.60, .56, .48), .5, .9, relief=.2, split=-6.6, bas=(.30, .50, .54)); boite('m_mur', M_ + Vector((-60, .3, -30)), M_ + Vector((60, .9, 30)), mtab)
TAB = {n: panneau('tableau_' + n, M_ + Vector((0, -.02, 0)), 20, 10.6, (0, -1, 0), image('tab' + n, 'tableau_' + n, rug=.75)) for n in ('menu', 'charge', 'aide', 'credits', 'parametres')}
for a, b in (((-10.35, -.22, 5.3), (10.35, .3, 5.65)), ((-10.35, -.22, -5.65), (10.35, .3, -5.3)), ((-10.35, -.22, -5.3), (-10, .3, 5.3)), ((10, -.22, -5.3), (10.35, .3, 5.3)), ((-9, -1.0, -5.75), (9, .1, -5.6)), ((-9, -1.05, -5.7), (9, -.95, -5.5))): boite('m_cadre', M_ + Vector(a), M_ + Vector(b), bois, .04)
for x, c, l in ((-7.2, (.85, .85, .80), .8), (-6.1, (.86, .66, .16), .6), (-5.3, (.75, .25, .22), .5), (3.0, (.85, .85, .80), .7)): cyl('m_craie', M_ + Vector((x, -.6, -5.5)), M_ + Vector((x + l, -.5, -5.5)), .1, W(f'craie{x}', c, rug=.95), 14)
boite('m_eponge', M_ + Vector((5.2, -.85, -5.58)), M_ + Vector((6.9, -.2, -5.3)), boisf, .04); boite('m_feutre', M_ + Vector((5.2, -.85, -5.32)), M_ + Vector((6.9, -.2, -5.0)), W('feutre', (.30, .31, .30), (.52, .53, .5), 5, 1, relief=.6), .05)
PHOTO = [panneau('m_photo', M_ + Vector((6.95, -.12, -1.1)), 4.5, 4.67, (0, -1, .03), image('patron', 'photo_equipe', rug=.35), roul=-.07), boite('m_scotch', M_ + Vector((6.2, -.22, .95)), M_ + Vector((7.7, -.17, 1.4)), W('scotch', (.70, .62, .38), rug=.5), 0, (0, .06, 0))]
for a, b in (((-80, 0, 21), (80, .3, 60)), ((-80, 0, -60), (80, .3, 7.5)), ((-80, 0, 7), (-20, .3, 22)), ((-3, 0, 7), (80, .3, 22)), ((-11.9, 0, 7), (-11.5, .3, 22)), ((-20, 0, 14.6), (-3, .3, 14.9))): boite('m_gobo', M_ + Vector(a) + Vector((0, -30, 0)), M_ + Vector(b) + Vector((0, -30, 0)), noirp)
lampe('m_l1', 'AREA', M_ + Vector((-3, -9, 10)), 900, CHAUD, M_ + Vector((-1, 0, 0)), 5); lampe('m_l2', 'AREA', M_ + Vector((14, -10, 2)), 160, VERT, M_ + Vector((5, 0, 0)), 4)
# ================================================================ NOUVELLES FINS : ordinateur, banquette, directeur, petit matin
def V3(b): return lambda x, y, z: b + Vector((x, y, z))
# --- le bureau du prof : ordinateur en panne puis repare
ECR2 = panneau('ecran2', cc + nn * .014, lar * .985, hau * .98, nn, image('ecr2', 'ecran_ok', emi=1.6, rug=.15)); orange = W('fil_o', (.75, .22, .02), rug=.4)
boite('c_multi', (16.12, 6.25, .96), (16.30, 7.15, 1.05), blancp, .03); [cyl('c_trous', (16.21, y, 1.045), (16.21, y, 1.056), .055, noirp, 20) for y in (6.42, 6.66, 6.90)]
[cable('c_fil', [(16.21, 7.14, 1.0), (16.2 + d, 7.34, 1.03 + abs(d)), (16.2 + d * 3, 7.5, 1.05 + d)], .012, m) for d, m in ((-.03, orange), (0, W('fil_b', (.05, .12, .5), rug=.4)), (.03, W('fil_v', (.35, .5, .05), rug=.4)))]
cable('c_multic', [(16.21, 6.26, 1.0), (16.3, 6.0, .99), (16.5, 5.6, .985), (16.72, 5.4, .97), (16.76, 5.35, .3)], .03, blancp); panneau('c_dang', (16.47, 6.70, .972), .62, .266, (0, 0, 1), image('dangc', 'danger'), haut=(-1, 0, 0), roul=.08)
def tour(c, s, m=None, r=0):
    """unite centrale, facade vers +x local"""
    e = O.new('tour', None); sc.collection.objects.link(e); m = m or W('tourm', (.34, .33, .30), rug=.5); P = [boite('to', (-1, -.42, 0), (1, .42, 2.05), m, .05), boite('to', (.98, -.38, .04), (1.05, .38, 2.01), W('tourf', (.44, .42, .37), rug=.45), .04), boite('to', (1.04, -.31, 1.66), (1.08, .31, 1.86), gris, .015), boite('to', (1.04, -.31, 1.36), (1.08, .31, 1.56), gris, .015), cyl('to', (1.04, 0, .98), (1.10, 0, .98), .11, acier), boite('to', (1.04, .17, .92), (1.07, .27, 1.0), W('ledt', (.1, 1, .25), emi=9))] + [boite('to', (1.04, -.28, .22 + i * .09), (1.07, .28, .26 + i * .09), noirp) for i in range(5)] + [boite('to', (-.9 + i * .16, .415, .5), (-.82 + i * .16, .43, 1.4), noirp) for i in range(6)]
    for p in P: p.parent = e
    e.location = c; e.scale = (s,) * 3; e.rotation_euler = (0, 0, r); return P
def souris(c, s, r=0, fil=None):
    e = O.new('souris', None); sc.collection.objects.link(e); o = boite('so', (-.32, -.2, 0), (.32, .2, .2), W('sourism', (.52, .52, .50), rug=.35), .1); P = [o, boite('so', (-.30, -.008, .185), (-.02, .008, .205), noirp), cyl('so', (-.17, -.03, .185), (-.17, .03, .185), .045, noirp, 20)]
    if fil: P.append(cable('so', fil, .018, noirp))
    for p in P: p.parent = e
    e.location = c; e.scale = (s,) * 3; e.rotation_euler = (0, 0, r); return P
REP = tour((14.98, 6.18, .96), .47, r=.05) + souris((15.95, 7.70, .96), .42, .1) + [cable('so_fil', [(15.83, 7.688, 1.0), (15.74, 7.70, .972), (15.70, 7.86, .972), (15.80, 7.99, .972), (15.74, 8.12, .972), (15.66, 8.215, .974), (15.64, 8.25, .93), (15.64, 8.26, .3)], .0085, noirp),   # le fil passe par-dessus le bord du bureau
    cable('c_brc', [(14.6, 6.2, 1.2), (14.55, 6.6, 1.0), (15.0, 6.62, .98), (15.95, 6.05, .98), (16.21, 6.42, 1.2)], .03, noirp), cyl('c_brf', (16.21, 6.42, 1.05), (16.21, 6.42, 1.2), .06, noirp, 20, .045), ECR2]
def ordi(e): cache(*REP, v=not e)
ordi(False)
# --- salle des profs : banquette avec coussin et plaid, carton du materiel informatique
plaid = W('plaid', (.24, .03, .035), (.34, .06, .05), 1.2, .95, relief=.5); boite('p_matel', (133.6, -481.5, 7.0), (139.1, -453.5, 8.3), W('matelas', (.05, .10, .14), (.08, .15, .19), .8, .9, relief=.3), .45)
o = boite('p_couss', (134.0, -480.8, 8.2), (138.8, -475.2, 10.2), W('coussin', (.62, .58, .48), (.72, .68, .58), 1, .95, relief=.3), .9); o.rotation_euler = (.12, 0, .06); boite('p_plaid', (133.2, -466, 8.2), (139.5, -455, 8.8), plaid, .25); boite('p_plaid', (139.0, -466, 3.2), (139.5, -455, 8.6), plaid, .2)
for i in range(12): cable('p_fr', [(139.3, -465.6 + i * .93, 3.3), (139.4, -465.5 + i * .93, 2.5)], .09, plaid)
CART = W('carton', (.36, .23, .12), (.44, .30, .17), 1.2, .92, relief=.2)
def carton(b, s, ouvert):
    q = lambda x, y, z: b + Vector((x, y, z)) * s; ep = .04
    P = [boite('ca', q(-1.4, -1, 0), q(1.4, 1, ep), CART), boite('ca', q(-1.4, -1, 0), q(1.4, -1 + ep, 1.5), CART), boite('ca', q(-1.4, 1 - ep, 0), q(1.4, 1, 1.5), CART), boite('ca', q(-1.4, -1, 0), q(-1.4 + ep, 1, 1.5), CART), boite('ca', q(1.4 - ep, -1, 0), q(1.4, 1, 1.5), CART)]
    if ouvert: o = boite('ca', q(-1.4, -.42, -.02), q(1.4, .42, .02), CART); o.location = q(0, 1.30, 1.66); o.rotation_euler = (.45, 0, 0); P.append(o); o = boite('ca', q(-.42, -1, -.02), q(.42, 1, .02), CART); o.location = q(1.72, 0, 1.30); o.rotation_euler = (0, .55, 0); P.append(o)
    else: P += [boite('ca', q(-1.4, -1, 1.5), q(1.4, -.02, 1.54), CART), boite('ca', q(-1.4, .02, 1.5), q(1.4, 1, 1.54), CART), boite('ca', q(-1.42, -.12, 1.535), q(1.42, .12, 1.55), W('adhesif', (.50, .40, .22), rug=.3))]
    return P
boite('p_neon', (139, -462, 37.3), (157, -459.5, 37.95), neonoff, .1); boite('p_neonb', (138.5, -462.4, 37.8), (157.5, -459.1, 38.0), blancp, .05); cb_ = Vector((150.5, -463.5, 1.0)); CAF = carton(cb_, 3.6, False) + [panneau('ca_et', cb_ + Vector((1.41, 0, .8)) * 3.6, 5.2, 2.6, (1, 0, 0), image('etiq', 'carton', rug=.8))]; CAP = [o.location.copy() for o in CAF]
def sorti(e):   # le carton : range sous la table de la cafetiere, ou sorti devant la banquette
    for o, p in zip(CAF, CAP): o.location = p + (Vector() if e else Vector((170.6, -481.1, 1.0)) - cb_)
# --- gros plan du carton
H_ = plateau(3000); h3 = V3(H_); boite('ha_sol', h3(-14, -12, -.2), h3(14, 12, 0), carrelage('ha_c', (.20, .12, .07), (.28, .17, .10), (.08, .05, .03), 5.5, .3)); carton(H_, 2.0, True); panneau('ha_et', h3(0, -2.02, 1.45), 3.6, 1.8, (0, -1, 0), image('etiq2', 'carton', rug=.8))
TOURC = tour(h3(-.35, .35, .1), 1.42, r=-math.pi / 2 + .12); [cable('ha_f', [h3(1.2 + i * .25, .9, .2), h3(1.6, -.4 + i * .3, .5 + i * .1), h3(2.2, .8 - i * .5, .25)], .05, m) for i, m in enumerate((gris, noirp, orange))]; boite('ha_cl', h3(1.0, -1.5, .1), h3(2.4, -.9, 1.8), gris, .04, (.1, .25, 0))
lampe('ha_l1', 'AREA', h3(-5, -6, 9), 900, CHAUD, h3(0, 0, 1), 2.5); lampe('ha_l2', 'AREA', h3(7, 2, 7), 140, BLEU, h3(0, 0, 1), 3)
# --- l'interieur du frigo
I_ = plateau(3100); i3 = V3(I_); fb = W('frigoi', (.62, .66, .68), rug=.35); verre = W('verrefr', (.55, .72, .74), rug=.08); verre.node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value = .7
for a, b in (((-5, 3, -4), (5, 3.3, 5)), ((-5.3, -3, -4), (-5, 3.3, 5)), ((5, -3, -4), (5.3, 3.3, 5)), ((-5.3, -3, 5), (5.3, 3.3, 5.3)), ((-5.3, -3, -4.3), (5.3, 3.3, -4))): boite('fr_p', i3(*a), i3(*b), fb, .06)
for z in (-1.6, 1.7): boite('fr_e', i3(-5, -2.2, z - .08), i3(5, 3, z), verre, .02); boite('fr_b', i3(-5, -2.3, z - .14), i3(5, -2.15, z + .06), blancp, .03)
boite('fr_lu', i3(-1.4, 2.7, 4.5), i3(1.4, 3, 4.9), W('frled', (.85, .95, 1), emi=9), .05); lampe('fr_l1', 'AREA', i3(0, .6, 4.8), 330, (.85, .94, 1), i3(0, 0, -4), 3); lampe('fr_l2', 'AREA', i3(0, -6, 2.4), 110, (.85, .94, 1), i3(0, 2, 0), 3); lampe('fr_l3', 'AREA', i3(-4, -9, 3), 90, CHAUD, i3(0, 0, 0), 3)
for i, c in enumerate(((.75, .1, .12), (.1, .35, .7), (.75, .55, .1), (.2, .5, .2))): cyl('fr_y', i3(-4.1 + i * 1.05, .8 + .3 * (i % 2), 1.7), i3(-4.1 + i * 1.05, .8 + .3 * (i % 2), 2.75), .36, blancp, 32, .45); cyl('fr_y', i3(-4.1 + i * 1.05, .8 + .3 * (i % 2), 2.75), i3(-4.1 + i * 1.05, .8 + .3 * (i % 2), 2.79), .47, W(f'yao{i}', c, rug=.3, met=.4), 32)
boite('fr_l', i3(2.2, .6, 1.7), i3(3.5, 1.9, 4.2), blancp, .05); prisme('fr_lt', [(2.2, 4.2), (3.5, 4.2), (2.85, 4.8)], .6, 1.9, blancp) if 'prisme' in globals() else None; boite('fr_lb', i3(2.18, .58, 2.4), i3(3.52, .62, 3.4), W('lait', (.08, .25, .6), rug=.4)); texte('fr_lx', 'LAIT', i3(2.85, .55, 2.9), .5, (0, -1, 0), blancp)
boite('fr_bo', i3(1.8, -.4, -1.6), i3(4.3, 1.6, -.5), W('boitepl', (.10, .30, .34), rug=.3), .14); boite('fr_bc', i3(1.7, -.5, -.55), i3(4.4, 1.7, -.38), blancp, .06); panneau('fr_pt', i3(3.05, -.43, -1.05), 1.7, .75, (0, -1, 0), image('repas', 'repas', rug=.9), roul=.04)
cyl('fr_as', i3(-1.9, .2, -1.6), i3(-1.9, .2, -1.48), 1.5, blancp, 48, 1.75); [cyl('fr_c', i3(-4 + i * 1.3, .8, -3.4), i3(-3.3 + i * 1.3, -.6 + .2 * i, -3.4), .38, W('caro', (.8, .26, .04), rug=.5), 24, .12) for i in range(4)]; cyl('fr_sal', i3(3, .6, -3.1), i3(3, .6, -3.05), .01, blancp); ballon_s = None
def canette(c, r, h):
    P = [cyl('can', c, c + Vector((0, 0, h)), r, acier, 64), cyl('can', c + Vector((0, 0, h)), c + Vector((0, 0, h + .05)), r * 1.03, acier, 64), cyl('can', c, c + Vector((0, 0, .05)), r * 1.03, acier, 64), boite('can', c + Vector((-.09, -.28, h + .05)), c + Vector((.09, .05, h + .085)), acier, .015)]; n = 64; me = D.meshes.new('can'); A_ = [math.pi * 2 * i / n for i in range(n + 1)]; me.from_pydata([(r * 1.012 * math.sin(a), r * 1.012 * math.cos(a), z) for z in (.07, h - .03) for a in A_], [], [(i + 1, i, n + 1 + i, n + 2 + i) for i in range(n)]); u = me.uv_layers.new()
    for f in me.polygons:
        f.use_smooth = True
        for l in f.loop_indices: k = me.loops[l].vertex_index; u.data[l].uv = (1 - (k % (n + 1)) / n, k // (n + 1))
    o = lie(O.new('can', me), image('miaou', 'miaou', rug=.35)); o.location = c; return P + [o]
CANE = canette(i3(.62, -.1, -1.58), .56, 1.12)
MOUS = souris(i3(-1.9, .1, -1.47), 2.1, 2.2, [(-.3, 0, .1), (-.55, .25, .02), (-.2, .48, .02), (.45, .42, .02), (.62, -.1, .02), (.35, -.48, .0), (-.3, -.42, .0)])
# --- le casier
J_ = plateau(3200); j3 = V3(J_); cas = W('casi', (.07, .20, .26), rug=.4, met=.3); casd = W('casd', (.05, .13, .17), rug=.5, met=.3)
for a, b, m in (((-3, 3, -5.5), (3, 3.2, 5.5), casd), ((-3.2, -1.5, -5.5), (-3, 3.2, 5.5), cas), ((3, -1.5, -5.5), (3.2, 3.2, 5.5), cas), ((-3.2, -1.5, 5.3), (3.2, 3.2, 5.5), cas), ((-3.2, -1.5, -5.5), (3.2, 3.2, -5.3), cas), ((-3, -1.2, 2.2), (3, 3, 2.35), cas), ((-9.5, -1.7, -8), (-3.25, 3, 9), cas), ((-9.7, -1.72, -8), (-9.5, 3, 9), noirp), ((3.3, -7.4, -5.5), (3.5, -1.5, 5.5), cas)): boite('js', j3(*a), j3(*b), m, .04)
for i in range(3): boite('js_f', j3(3.27, -5.6, 3.4 + i * .5), j3(3.31, -3.2, 3.6 + i * .5), noirp)
for i, (c, h) in enumerate((((.32, .04, .03), 2.3), ((.03, .13, .28), 2.6), ((.05, .22, .10), 2.1), ((.5, .35, .05), 2.4))): boite('js_l', j3(-2.8 + i * .55, .2, 2.35), j3(-2.35 + i * .55, 2.6, 2.35 + h), W(f'jl{i}', c, rug=.5), .04)
cyl('js_cr', j3(.6, 2.9, 1.5), j3(.6, 2.0, 1.55), .07, acier, 16); boite('js_t', j3(-2.7, .4, -5.3), j3(-.3, 2.4, -4.5), blancp, .25); boite('js_t', j3(-2.5, .2, -5.3), j3(-.5, 2.2, -5.15), rouge, .05); boite('js_t', j3(-2.5, -.4, -5.2), j3(-1.5, 1.4, -4.2), W('basket', (.55, .55, .52), rug=.7), .3); panneau('js_p', j3(-1.6, 2.97, -.6), 1.7, 2.4, (0, -1, 0), image('jsp', 'affiche1'), roul=.06)
CABL = []
for i in range(6): a = i * .5; pts = [j3(.6 + (.95 + .07 * math.sin(i * 2.1)) * math.sin(t) * (1 + .05 * i), 1.95 - i * .13, .15 + 1.55 * math.cos(t) - .1 * i) for t in [a * .1 + k * math.pi / 6 for k in range(13)]]; CABL.append(cable('cbl', pts, .10, noirp))
CABL += [cable('cbl', [j3(1.3, 1.2, -1.4), j3(1.6, .9, -2.3), j3(1.2, .8, -3.0)], .10, noirp), cyl('cbl', j3(1.2, .8, -2.9), j3(1.12, .75, -3.7), .24, noirp, 24, .30), cable('cbl', [j3(-.1, 1.2, -1.3), j3(-.3, .8, -2.2), j3(0, .7, -2.7)], .10, noirp), boite('cbl', j3(-.28, .45, -3.5), j3(.30, .95, -2.6), noirp, .08)]
lampe('js_l1', 'AREA', j3(-3, -9, 7), 700, (.72, .86, 1), j3(0, 1, 0), 3); lampe('js_l2', 'POINT', j3(2, -4, -4), 60, VERT, taille=.8); lampe('js_l3', 'POINT', j3(1.6, -.2, 1.3), 45, (.85, .92, 1), taille=.4)
# casier entrouvert, dans le couloir
boite('casier_o', (100.9, 8.9, .5), (101.15, 11.4, 15.3), D.materials['R_cas1'], .08); cable('casier_c', [(99.8, 11.3, 3.4), (99.6, 10.3, 2.2), (100.1, 9.6, 1.0), (98.6, 9.0, .55), (97.2, 9.6, .55)], .13, noirp)
# --- le directeur : manteau, echarpe, lunettes, lampe torche.  1 unite = 1,80 m
mant = W('manteau', (.030, .032, .042), (.052, .055, .07), 3, .85); peau = W('peau', (.42, .25, .17), rug=.55); chev = W('cheveux', (.13, .125, .12), rug=.8); pant = W('pantalon', (.018, .018, .024), rug=.8)
def directeur(c, s, r, pas=0, feu=True):
    e = O.new('directeur', None); sc.collection.objects.link(e); P = []; B = lambda *a, **k: P.append(boite('di', *a, **k)); C = lambda *a, **k: P.append(cyl('di', *a, **k))
    def bras(a, b, d, m, r1, r2): C(a, b, r1, m, 20, (r1 + r2) / 2); C(b, d, (r1 + r2) / 2, m, 20, r2); P.append(boule(b, (r1 + r2) / 2, m)); P.append(boule(a, r1, m))
    def boule(p, r, m, e=(1, 1, 1)):
        me = D.meshes.new('di'); q = bmesh.new(); bmesh.ops.create_uvsphere(q, u_segments=28, v_segments=18, radius=r); q.to_mesh(me); q.free(); o = lie(O.new('di', me), m); o.location = p; o.scale = e
        for f in me.polygons: f.use_smooth = True
        return o
    for y, k in ((-.05, pas), (.05, -pas)): bras((0, y, .47), (.035 + .06 * abs(k) + k * .06, y, .25), (k * .13, y, .05), pant, .052, .036); P.append(boule((k * .13 + .035, y, .025), .04, noirp, (1.7, .85, .65)))
    C((0, 0, .34), (0, 0, .62), .128, mant, 40, .098); C((0, 0, .62), (0, 0, .80), .098, mant, 40, .112); P.append(boule((0, 0, .80), .112, mant, (.85, 1.12, .42)))
    P[-2].scale = P[-3].scale = (.78, 1.12, 1); C((0, 0, .80), (0, 0, .87), .038, peau); C((0, 0, .815), (.004, 0, .862), .062, W('echarpe', (.28, .03, .035), (.36, .06, .05), 14, .95), 30, .054); B((.082, .012, .60), (.106, .058, .84), D.materials['R_echarpe'], .008)
    P.append(boule((.008, 0, .928), .064, peau, (1, .86, 1.16))); P.append(boule((-.012, 0, .946), .067, chev, (.98, .95, 1.02))); P.append(boule((.070, 0, .918), .010, peau, (1.1, .8, 1.3))); [P.append(boule((.062, y, .899), .015, chev, (.6, 1.25, .5))) for y in (-.012, .012)]; [P.append(boule((.004, y, .925), .014, peau, (.9, .5, 1.4))) for y in (-.058, .058)]; [B((.050, y - .012, .9615), (.063, y + .012, .9655), chev, .0015) for y in (-.026, .026)]
    for y in (-.025, .025): P.append(anneau((.074, y, .938), .0175, .0022, 48, 12, noirp)); P[-1].rotation_euler = (0, math.pi / 2, 0); P.append(boule((.058, y, .938), .0075, noirp))
    B((.072, -.008, .937), (.076, .008, .940), noirp)
    for z in (.70, .60, .50): P.append(boule((.098, -.012, z), .007, laiton))
    bras((0, -.125, .785), (-.01 - .05 * pas, -.155, .63), (.03 - .09 * pas, -.15, .49), mant, .040, .030); P.append(boule((.034 - .1 * pas, -.15, .465), .026, peau, (1, .7, 1.3)))
    bras((0, .125, .785), (.01, .16, .64), (.13, .125, .60), mant, .040, .030); P.append(boule((.155, .12, .60), .026, peau, (1.2, .9, .9))); C((.14, .12, .605), (.235, .105, .60), .013, noirp, 20, .013); C((.235, .105, .60), (.262, .101, .599), .014, noirp, 24, .022); C((.2621, .101, .599), (.2635, .1008, .599), .019, W('torche', (1, .92, .75), emi=45) if feu else gris, 24)
    for p in P: p.parent = e
    e.location = c; e.scale = (s,) * 3; e.rotation_euler = (0, 0, r); return P
def lie2(m): o = bpy.context.object; o.data.materials.append(m); return o
def eclaire(c, s, r, vers, W_): d = Vector((math.cos(r) * .27 - math.sin(r) * .1, math.sin(r) * .27 + math.cos(r) * .1, .6)) * s; return lampe('di_t', 'SPOT', Vector(c) + d, W_, (1, .90, .70), vers, .15, 48, .5)
KS = 16.5; KD = {}   # le couloir : la meme personne a plusieurs distances (2 poses alternees), pour l'animation
for i, (x, y) in enumerate(((150, -9), (141, -10), (132, -10), (123, -11), (114, -11), (105, -12), (96, -12.5), (72, -10.5))):
    ps = 0 if i == 7 else (.9 if i % 2 else -.9); c = (x, y, .2); KD[i] = directeur(c, KS, math.pi - (.06 if i == 7 else 0), ps) + [eclaire(c, KS, math.pi, (x - 34, y - 3, 0) if i < 7 else (x - 22, y - 13, 0), 26000 if i < 7 else 15000)]
KL = lampe('di_f', 'AREA', (54, 2, 24), 1900, (.80, .88, 1), (72, -10.5, 11), 6)
def qui(i): cache(*[o for k, P in KD.items() for o in P], KL); cache(*(KD[i] if i is not None else []), *([KL] if i == 7 else []), v=False)
qui(None)
# la porte de la classe, ouverte sur le directeur
DP = directeur((PX + 1.5, -10.5, -.72), 5.0, math.pi / 2, 0, False) + [panneau('di_j', (PX + 1.45, -10.94, 2.3), 2.9, 6.05, (0, 1, 0), W('jourp', (.42, .56, .80), emi=.32)), lampe('di_a', 'AREA', (PX + 1.45, -10.7, 3.4), 60, (.85, .90, 1), (PX + 1.0, 0, 0), 2.6), lampe('di_b', 'AREA', (PX - 1.5, -5.5, 6), 90, (1, .86, .70), (PX + 1.5, -10.5, 2.5), 2)]; bt = boite('di_p', (0, -.12, 0), (2.9, .12, 6.02), D.materials['R_portecl'], .02); bt.location = (PX + 3.0, -9.55, 2.29); bt.rotation_euler = (0, 0, 1.45); DP.append(bt)
PORTE = [O[n] for n in ('porte', 'c_hublot', 'poignee1', 'poignee', 'c_plaq', 'c_trou')]
def entre(e): cache(*PORTE, v=e); cache(*DP, v=not e)
entre(False)
# ================================================================ LES AUTRES FINS : local d'entretien, coffre, morse, rideaux de fer
def montre_(L, e): cache(*L, v=not e)
def nouveaux(f):   # tout ce que f fabrique
    av = set(O.keys()); f(); return [o for o in O if o.name not in av]
# --- couloir : porte du local, plan d'evacuation
plocal = W('portelocal', (.30, .13, .05), rug=.45); boite('lo_cadre', (81.2, -40.3, 0), (91.8, -39.75, 19.8), gris, .1); PLOC = boite('lo_porte', (82, -40, .1), (91, -39.5, 19), plocal, .08); cyl('lo_p1', (83.2, -39.6, 8.6), (83.2, -38.9, 8.6), .22, acier); boite('lo_p2', (83.0, -39.1, 8.4), (85.4, -38.8, 8.85), acier, .1); boite('lo_pl', (82.7, -39.55, 6.6), (83.7, -39.42, 9.6), acier, .05); cyl('lo_tr', (83.2, -39.45, 7.3), (83.2, -39.38, 7.3), .2, noirp); boite('lo_bas', (82.3, -39.55, .4), (90.7, -39.44, 3.2), acier, .03)
PLAN = panneau('k_plan', (80.6, 15.08, 12.6), 5.4, 7.56, (0, -1, 0), image('plan', 'plan', emi=.12)); lampe('k_lpl', 'SPOT', (76, 2, 28), 2600, (.80, .90, 1), (80.6, 15, 12.6), 2, 40); lampe('k_llo', 'SPOT', (80, -24, 30), 4200, (.85, .92, 1), (86.5, -40, 11), 2, 50)
# --- outils communs : echelle, lampe torche
alu = W('alu', (.50, .51, .53), (.66, .67, .69), 2, .34, met=.85)
def echelle(a, b, l, n=11, r=.11):
    """a, b : pied et haut du milieu ; l : largeur, le long de x"""
    a, b = Vector(a), Vector(b); d = Vector((l / 2, 0, 0)); L = [cyl('ech', a + q * d, b + q * d, r, alu, 16) for q in (-1, 1)]; return L + [cyl('ech', a.lerp(b, (i + .6) / n) - d, a.lerp(b, (i + .6) / n) + d, r * .72, alu, 14) for i in range(n)]
tjau = W('torchej', (.80, .50, .02), rug=.35, coat=.3)
def torche(c, s, rot, allume=False):
    e = O.new('torche', None); sc.collection.objects.link(e); P = [cyl('tor', (-1.1, 0, 0), (.55, 0, 0), .24, tjau, 40), cyl('tor', (.55, 0, 0), (.85, 0, 0), .24, noirp, 40, .42), cyl('tor', (.85, 0, 0), (1.25, 0, 0), .42, noirp, 40), cyl('tor', (1.25, 0, 0), (1.27, 0, 0), .36, W('torvi', (1, .93, .75), emi=40) if allume else W('torve', (.62, .66, .68), rug=.08), 40), cyl('tor', (-1.2, 0, 0), (-1.1, 0, 0), .20, noirp, 40), boite('tor', (-.25, -.1, .2), (.15, .1, .29), noirp, .03)] + [cyl('tor', (-.95 + i * .14, 0, 0), (-.89 + i * .14, 0, 0), .255, noirp, 40) for i in range(4)]
    for p in P: p.parent = e
    e.location = c; e.scale = (s,) * 3; e.rotation_euler = rot; return P
# --- la cour : la lampe oubliee par le gardien, l'echelle posee contre la cloture
TORC = torche((-137.0, -334.2, 1.0), 1.15, (0, .05, 2.5)); ECHC = echelle((-141.4, -339.4, .5), (-143.6, -346.0, 9.6), 2.6, 9, .16)
# --- salle des profs : le petit coffre mural, le directeur
def coffre_mur():
    x, z = 143.2, 19.5; vc = W('coffrev', (.05, .10, .085), (.075, .14, .12), 1.2, .4, met=.4); boite('co', (x - 3.8, -485.5, z - 3.3), (x + 3.8, -484.4, z + 3.3), vc, .25); boite('co', (x - 3.2, -484.5, z - 2.7), (x + 3.2, -484.05, z + 2.7), vc, .15); boite('co', (x + .7, -484.1, z - 1.6), (x + 2.6, -483.85, z + 1.5), noirp, .08); boite('co', (x + .9, -483.9, z + .8), (x + 2.4, -483.8, z + 1.25), W('ecrv2', (.05, .5, .15), emi=2)); cyl('co', (x - 1.3, -484.1, z), (x - 1.3, -483.3, z), .28, acier); [cyl('co', (x - 1.3 - 1.0 * math.cos(a), -483.4, z - 1.0 * math.sin(a)), (x - 1.3 + 1.0 * math.cos(a), -483.4, z + 1.0 * math.sin(a)), .13, acier, 14) for a in (.4, .4 + math.pi / 3, .4 + 2 * math.pi / 3)]
COF = nouveaux(coffre_mur); lampe('co_l', 'SPOT', (150, -462, 33), 2600, CHAUD, (143, -485, 19), 1.5, 30)
rp_ = math.atan2(-436 + 455, 196 - 168); DPR = directeur((168, -457, 1.0), 16.5, rp_) + [eclaire((168, -457, 1.0), 16.5, rp_, (186, -443, 1), 9000), lampe('di_p', 'AREA', (186, -436, 26), 2400, (1, .88, .72), (168, -457, 12), 5)]
# --- couloir : le rideau de fer, a quatre hauteurs
RID = []; fer = W('ferrideau', (.24, .25, .27), (.34, .35, .37), .5, .42, met=.8)
def rideau(bas):
    P = [boite('rid', (97.0, -40, bas + i * .98), (97.55, 15.4, bas + i * .98 + .84), fer, .18) for i in range(int((33 - bas) / .98) + 1)] + [boite('rid', (96.8, -40, bas - .5), (97.8, 15.4, bas), noirp, .1), boite('rid', (96.4, 14.6, 0), (98.2, 15.4, 33), gris, .05), boite('rid', (96.4, -40.2, 0), (98.2, -39.4, 33), gris, .05)]; return P
RID = [rideau(z) for z in (26, 17, 8, .8)]; RIDL = [lampe('rid_r', 'POINT', (78, -12, 29), 4200, (1, .05, .03), taille=1.2), boite('rid_g', (77, -13, 30.6), (79, -11, 32), W('gyro', (1, .06, .04), emi=25), .3), lampe('rid_b', 'AREA', (58, -12, 31), 1500, (.8, .88, 1), (92, -12, 8), 8)]
# --- la rue : les pompiers, leur grande echelle
def pompiers():
    rp, bl = W('rougepomp', (.45, .02, .015), rug=.3, coat=.5), W('gyrob', (.05, .22, 1), emi=60); x, y = -26, 7.4
    boite('po', P3(x, y, 1.3), P3(x + 15, y + 4.4, 4.6), rp, .15); boite('po', P3(x + 15.2, y, 1.1), P3(x + 20, y + 4.4, 5.9), rp, .4); boite('po', P3(x + 16.3, y - .05, 3.6), P3(x + 19.2, y + 4.45, 5.3), verre, .1); boite('po', P3(x + .2, y - .04, 2.5), P3(x + 19.8, y + .02, 2.9), blancp)
    for i in range(4): boite('po', P3(x + 1 + i * 3.4, y - .06, 3.0), P3(x + 3.9 + i * 3.4, y + .02, 4.4), gris, .05)
    for a in (2.6, 5.4, 17.4): cyl('po', P3(x + a, y - .1, 1.15), P3(x + a, y + .8, 1.15), 1.15, pneu, 30); cyl('po', P3(x + a, y - .14, 1.15), P3(x + a, y + .1, 1.15), .6, acier, 14)
    for a in (15.8, 18.4): boite('po', P3(x + a, y + .5, 5.9), P3(x + a + 1.1, y + 3.8, 6.6), bl, .15); lampe('po_l', 'POINT', P3(x + a, y - 1.5, 8), 2600, (.12, .3, 1), taille=.6)
    t = P3(x + 7, y + 2.2, 5.2); h = P3(-18.2, 40.6, 15.6); u = (h - t).normalized(); w_ = u.cross(Vector((0, 0, 1))).normalized() * .75; [cyl('po', t + q * w_ - u * 3, h + q * w_, .16, alu, 12) for q in (-1, 1)]; n = 34; [cyl('po', t.lerp(h, i / n) - w_, t.lerp(h, i / n) + w_, .09, alu, 8) for i in range(n)]; cyl('po', P3(x + 7, y + 2.2, 4.6), P3(x + 7, y + 2.2, 5.6), 1.3, gris, 30)
    texte('po_t', '18', P3(x + 17.8, y - .08, 2.0), 1.3, (0, -1, 0), blancp, ep=.01); lampe('po_a', 'POINT', P3(4, 20, 10), 5200, (.12, .3, 1), taille=2)
POMP = nouveaux(pompiers)
# --- le local d'entretien
L_ = plateau(3300); l3 = V3(L_); mloc = W('murlocal', (.30, .31, .30), (.42, .43, .41), .5, .9, relief=.3)
boite('lc', l3(-7, -10, -.2), l3(7, 3.2, 0), beton); boite('lc', l3(-7, 3, 0), l3(7, 3.3, 9), mloc); boite('lc', l3(-7.3, -10, 0), l3(-7, 3.2, 9), mloc); boite('lc', l3(7, -10, 0), l3(7.3, 3.2, 9), mloc); boite('lc', l3(-7, -10, 8.4), l3(7, 3.2, 8.7), plafond); cable('lc_f', [l3(.2, -1, 8.4), l3(.2, -1, 7.7)], .03, noirp); LAMPL = cyl('lc_a', l3(.2, -1, 7.35), l3(.2, -1, 7.7), .17, ampoule, 24)
lampe('lc_1', 'POINT', l3(.2, -1.2, 7.0), 520, CHAUD, taille=.25); lampe('lc_2', 'AREA', l3(1, -9, 6), 170, (.72, .86, 1), l3(0, 2, 2.5), 3)
ECHL = echelle(l3(-4.4, 1.35, 0), l3(-4.4, 2.75, 7.6), 1.7, 12, .11)
def chaine(pts, r=.13, ep=.045):
    P = []; q = 0
    for a, b in zip(pts, pts[1:]):
        a, b = Vector(a), Vector(b); n = max(1, round((b - a).length / (r * 1.55))); u = (b - a).normalized()
        for i in range(n):
            o = anneau(a.lerp(b, (i + .5) / n), r, ep, 20, 8, acier); o.scale = (1.35, .8, 1); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = u.to_track_quat('X', 'Z') @ Matrix.Rotation(math.pi / 2 * (q % 2), 4, 'X').to_quaternion(); q += 1; P.append(o)
    return P
CHAI = chaine([l3(-6.2, 2.85, 3.5), l3(-5.4, 1.75, 3.1), l3(-4.4, 1.62, 2.75), l3(-3.45, 1.75, 3.1), l3(-2.7, 2.85, 3.5)]); [cyl('lc_an', l3(x, 3, 3.5), l3(x, 2.7, 3.5), .14, acier, 16) for x in (-6.2, -2.7)]
CADL = [boite('lc_c', l3(-4.85, 1.32, 2.0), l3(-3.95, 1.6, 2.6), W('cadbleu', (.03, .10, .30), rug=.35, met=.5), .06), boite('lc_c', l3(-4.75, 1.29, 2.2), l3(-4.05, 1.33, 2.42), blancp, .01), cable('lc_c', [l3(-4.65, 1.5, 2.55), l3(-4.6, 1.5, 2.85), l3(-4.2, 1.5, 2.85), l3(-4.15, 1.5, 2.55)], .05, acier)]
TABL = [boite('lt', l3(-1.5, 2.55, 2.7), l3(1.3, 3, 5.6), W('coffretgris', (.40, .42, .44), rug=.45), .06), boite('lt', l3(-1.3, 2.5, 3.5), l3(1.1, 2.57, 4.4), blancp, .02), panneau('lt', l3(-.1, 2.49, 4.95), 2.2, .36, (0, -1, 0), image('disjp', 'disjoncteurs'))] + [boite('lt', l3(-1.18 + i * .38, 2.42, 3.72), l3(-.90 + i * .38, 2.5, 4.1), noirp, .02) for i in range(6)]; [cable('lt_c', [l3(-.6 + i * .3, 2.8, 5.5), l3(-.6 + i * .3, 2.86, 7), l3(-.6 + i * .3, 2.86, 8.5)], .06, gris) for i in range(4)]; panneau('lt_d', l3(-.1, 2.96, 2.2), 1.5, .64, (0, -1, 0), image('dangl', 'interdit'))
for z in (1.3, 3.1, 4.9): boite('le', l3(2.6, 1.3, z - .1), l3(6.6, 3, z), W('etagere', (.34, .24, .14), (.44, .32, .20), 1.2, .7, etire=(1, 6, 6)), .02)
for x in (2.65, 6.5): [boite('le', l3(x - .06, y, 0), l3(x + .06, y + .12, 6.2), gris) for y in (1.3, 2.85)]
RL = random.Random(4)
for z, cs in ((1.3, ((.5, .08, .05), (.6, .5, .1), (.1, .25, .45))), (3.1, ((.62, .62, .60), (.08, .30, .22), (.62, .62, .60), (.55, .30, .05))), (4.9, ((.1, .25, .45), (.62, .62, .60), (.5, .08, .05)))):
    for i, c in enumerate(cs): x = 3.2 + i * (3.3 / len(cs)) + RL.uniform(-.1, .1); h = RL.uniform(.75, 1.2); r = RL.uniform(.32, .42); cyl('le_p', l3(x, 1.95, z), l3(x, 1.95, z + h), r, W(f'pot{z}{i}', c, rug=.4), 32); cyl('le_p', l3(x, 1.95, z + h), l3(x, 1.95, z + h + .06), r * 1.04, acier, 32); boite('le_e', l3(x - r * .6, 1.95 - r - .02, z + .2), l3(x + r * .6, 1.95 - r + .1, z + h - .2), blancp, .01)
cyl('ls', l3(4.2, .1, .02), l3(4.2, .1, 1.3), .55, W('seau', (.55, .05, .04), rug=.35), 36, .75); cyl('ls', l3(4.2, .1, 1.28), l3(4.2, .1, 1.31), .68, noirp, 36); cable('ls', [l3(3.5, .1, 1.2), l3(3.7, -.35, .75), l3(4.7, -.35, .75), l3(4.9, .1, 1.2)], .035, acier)
cyl('lb', l3(2.05, 1.5, .8), l3(1.95, 2.9, 6.2), .07, bois, 14); boite('lb', l3(1.55, 1.25, 0), l3(2.55, 1.6, .85), W('paille', (.42, .28, .08), (.58, .42, .16), 9, .95, etire=(6, 6, .5), relief=.6), .06); cyl('lb', l3(4.3, .1, .6), l3(6.6, 1.0, 5.6), .06, W('manchebleu', (.05, .2, .45), rug=.4), 14)
# --- le cadenas a fleches
K_ = plateau(3400); k3 = V3(K_); boite('kf', k3(-9, 1.6, -6), k3(9, 2, 6), mloc); [cyl('kf', k3(x, .95, -7), k3(x, .95, 7), .5, alu, 40) for x in (-5.0, 5.0)]; [cyl('kf', k3(-5, .95, z), k3(5, .95, z), .3, alu, 32) for z in (-3.4, 3.3)]; chaine([k3(-8.5, .1, 3.1), k3(-1.0, -.25, 2.25)], .42, .14); chaine([k3(1.0, -.25, 2.25), k3(8.5, .1, 3.1)], .42, .14)
cable('kc', [k3(*p) for p in ((-1.35, -.35, .9), (-1.3, -.35, 2.0), (0, -.35, 2.75), (1.3, -.35, 2.0), (1.35, -.35, .9))], .22, acier); boite('kc', k3(-2.75, -.95, -1.35), k3(2.75, .25, 1.15), W('cadbleu2', (.02, .08, .26), rug=.32, met=.6), .22); boite('kc', k3(-2.4, -1.0, -.72), k3(2.4, -.6, .62), noirp, .06); FLE = []
for i in range(5): x = -1.8 + i * .9; cyl('kc', k3(x - .33, -.55, -.05), k3(x + .33, -.55, -.05), .72, molm, 60); FLE.append(texte(f'k_f{i}', '\u2191', k3(x, -1.285, -.05), 1.08, (0, -1, 0), noirp, ep=.004))
panneau('kc_e', k3(0, -1.15, -2.0), 3.6, .61, (0, -1, 0), image('fleches', 'fleches', rug=.9), roul=.03); [cable('kc_f', [k3(x, -.6, -1.3), k3(x * .98, -1.0, -1.6), k3(x * .95, -1.13, -1.78)], .02, noirp) for x in (-1.5, 1.5)]
lampe('kc_1', 'AREA', k3(-5, -8, 6), 620, CHAUD, k3(0, 0, 0), 2.5); lampe('kc_2', 'AREA', k3(7, -5, 2), 170, (.72, .86, 1), k3(0, 0, 0), 3)
# --- le tableau electrique : 6 disjoncteurs
U_ = plateau(3450); u3 = V3(U_); boite('uf', u3(-9, .6, -6), u3(9, 1, 6), mloc); boite('uf', u3(-6.6, -.2, -3.6), u3(6.6, .7, 3.7), D.materials['R_coffretgris'], .15); boite('uf', u3(-6.0, -.3, -2.9), u3(6.0, -.15, 1.55), blancp, .06); panneau('uf_c', u3(0, -.24, 2.55), 9.2, 1.5, (0, -1, 0), image('disjc', 'disjoncteurs', rug=.7)); DISJ = [[], []]; AMP = (2, 6, 10, 16, 20, 32)
for i, (a, n) in enumerate(zip(AMP, ('Préau', 'Couloir', 'Classes', 'Cantine', 'Gymnase', 'Chauffage'))):
    x = -4.75 + i * 1.9; boite('ud', u3(x - .72, -.75, -1.75), u3(x + .72, -.2, 1.25), W('disj', (.56, .56, .54), rug=.4), .06); boite('ud', u3(x - .34, -.80, -.62), u3(x + .34, -.7, .62), noirp, .03); texte('ud_t', f'{a} A', u3(x, -.765, .93), .46, (0, -1, 0), noirp); texte('ud_n', n, u3(x, -.306, -2.3), .38, (0, -1, 0), noirp, font='arial')
    for e in (0, 1): z = .28 if e else -.28; DISJ[e] += [boite('ul', u3(x - .24, -1.15, z - .2), u3(x + .24, -.72, z + .2), gris, .06), boite('uv', u3(x - .3, -.79, -1.4), u3(x + .3, -.74, -1.05), W('vert_d', (.05, .75, .15), emi=2.2) if e else W('rouge_d', (.55, .03, .02), rug=.4), .02)]
lampe('uf_1', 'AREA', u3(-5, -10, 7), 900, CHAUD, u3(0, 0, 0), 2.5); lampe('uf_2', 'AREA', u3(7, -7, -2), 200, (.72, .86, 1), u3(0, 0, 0), 3)
# --- le coffre de pres : ferme, puis ouvert
S_ = plateau(3500); s3 = V3(S_); vc = D.materials['R_coffrev']; [boite('sf', s3(*a), s3(*b), D.materials['R_murprof']) for a, b in (((-12, .9, -8), (-5, 1.2, 8)), ((5, .9, -8), (12, 1.2, 8)), ((-5, .9, 4), (5, 1.2, 8)), ((-5, .9, -8), (5, 1.2, -4)))]; TCO = {}
[boite('sf', s3(*a), s3(*b), vc, .1) for a, b in (((-5.2, -.6, 3.6), (5.2, 1, 4.3)), ((-5.2, -.6, -4.3), (5.2, 1, -3.6)), ((-5.2, -.6, -4.3), (-4.5, 1, 4.3)), ((4.5, -.6, -4.3), (5.2, 1, 4.3)))]
def porte_coffre():
    boite('sp', s3(-4.45, -.8, -3.55), s3(4.45, -.2, 3.55), vc, .18); boite('sp', s3(-3.9, -.95, -3.0), s3(.5, -.75, 3.0), noirp, .12); boite('sp', s3(-3.5, -1.0, 1.95), s3(.1, -.9, 2.7), D.materials['R_ecrv'], .05); texte('sp', '_ _ _ _ _', s3(-1.7, -1.02, 2.28), .5, (0, -1, 0), D.materials['R_led'], font='consolab')
    for i, t in enumerate('123456789') : tc_(t, -2.95 + i % 3 * 1.25, 1.25 - i // 3 * 1.08)
    tc_('0', -2.95 + 1.25, -1.99); tc_('OK', -2.95 + 2.5, -1.99); cyl('sp', s3(2.45, -.8, 0), s3(2.45, -1.7, 0), .34, acier, 40); [cyl('sp', s3(2.45 - 1.35 * math.cos(a), -1.55, -1.35 * math.sin(a)), s3(2.45 + 1.35 * math.cos(a), -1.55, 1.35 * math.sin(a)), .13, acier, 20) for a in (.4, .4 + math.pi / 3, .4 + 2 * math.pi / 3)]; bpy.ops.mesh.primitive_torus_add(location=s3(2.45, -1.55, 0), major_radius=1.35, minor_radius=.13, rotation=(math.pi / 2, 0, 0)); lie2(acier); texte('sp', 'VERMISEL', s3(2.45, -.81, 2.6), .42, (0, -1, 0), laiton)
def tc_(t, x, z): TCO[t] = boite('tco', s3(x - .52, -1.15, z - .44), s3(x + .52, -.9, z + .44), D.materials['R_tok'] if t == 'OK' else tb, .09); texte('tco_t', t, s3(x, -1.155, z), .54 if t != 'OK' else .42, (0, -1, 0), noirp if t != 'OK' else blancp, ep=.003)
SPO = nouveaux(porte_coffre)
def dedans():
    ri = W('coffrei', (.13, .13, .14), rug=.6); [boite('si', s3(*a), s3(*b), ri, .02) for a, b in (((-4.5, 3.9, -3.6), (4.5, 4.1, 3.6)), ((-4.6, .2, -3.6), (-4.4, 4, 3.6)), ((4.4, .2, -3.6), (4.6, 4, 3.6)), ((-4.5, .2, 3.4), (4.5, 4, 3.6)), ((-4.5, -.4, -3.6), (4.5, 4, -3.4)))]
    o = boite('sd', (0, -.3, -3.55), (8.9, .3, 3.55), vc, .18); o.location = s3(-4.6, -.5, 0) + Vector((-.9, -4.2, 0)); o.rotation_euler = (0, 0, -1.78); lampe('si_l', 'AREA', s3(.5, .8, 3.2), 70, CHAUD, s3(0, 2, -3), 1.6)
SDE = nouveaux(dedans); SDE = [o for o in SDE]
DOS = [boite('sc', s3(-3.9, 1.05, -3.38), s3(.2, 1.25, 2.0), W('kraft', (.42, .30, .15), (.50, .37, .20), 1.2, .85), .03), panneau('sc', s3(-1.85, 1.03, -.72), 4.0, 5.3, (0, -1, 0), image('corr', 'corrige', rug=.85))]
for o in DOS: o.matrix_world = Matrix.Translation(s3(-1.85, 1.2, -3.4)) @ Matrix.Rotation(-.16, 4, 'X') @ Matrix.Rotation(-.03, 4, 'Y') @ Matrix.Translation(-s3(-1.85, 1.2, -3.4)) @ o.matrix_world
def cle2():
    c = s3(2.45, 2.2, .75); cyl('cl', c + Vector((0, 1.7, 1.45)), c + Vector((0, -.1, 1.4)), .09, acier, 16); T2 = lambda q, R1, r1, rot, m: (bpy.ops.mesh.primitive_torus_add(location=c + Vector(q), major_radius=R1, minor_radius=r1, rotation=rot), lie2(m)); T2((0, 0, 1.0), .42, .035, (math.pi / 2, 0, 0), acier); T2((-.12, -.05, .25), .40, .10, (math.pi / 2, 0, 0), laiton); cyl('cl', c + Vector((-.12, -.05, -.1)), c + Vector((-.2, -.05, -2.3)), .10, laiton, 20); [boite('cl', c + Vector((-.2, -.1, z)), c + Vector((.3, 0, z + .24)), laiton, .02) for z in (-2.2, -1.8)]
    o = boite('cl', c + Vector((.35, -.12, -1.0)), c + Vector((1.35, -.02, .45)), W('etiqb', (.05, .22, .50), rug=.4), .05); texte('cl', 'LOCAL', c + Vector((.85, -.135, -.28)), .27, (0, -1, 0), blancp); cable('cl', [c + Vector((.35, 0, .85)), c + Vector((.7, -.05, .7)), c + Vector((.85, -.07, .42))], .02, noirp)
CL2 = nouveaux(cle2)
lampe('sf_1', 'AREA', s3(5, -11, 7), 1000, CHAUD, s3(0, 0, 0), 2.5); lampe('sf_2', 'AREA', s3(-8, -8, 2), 200, BLEU, s3(0, 0, 0), 3)
def coffre_o(ouvert, cle): montre_(SPO, not ouvert); montre_(SDE + DOS, ouvert); montre_(CL2, ouvert and cle)
# --- le corrige, sur la table
Q_ = plateau(3550); q3 = V3(Q_); boite('qt', q3(-14, -10, -.3), q3(14, 10, 0), boisf); boite('qd', q3(-3.1, -4.15, 0), q3(3.1, 4.15, .16), D.materials['R_kraft'], .04, (0, 0, .07)); panneau('qi', q3(0, 0, .17), 6.1, 8.2, (0, 0, 1), D.materials['I_corr'], haut=(-.07, 1, 0)); cable('qa', [q3(-1.9, 4.4, .24), q3(-1.9, 3.3, .22), q3(-1.6, 3.1, .22), q3(-1.4, 3.3, .22), q3(-1.4, 4.2, .24), q3(-1.65, 4.4, .24)], .035, acier); cyl('qs', q3(4.6, -2.6, .14), q3(6.0, 2.4, .14), .13, rouge, 20); cyl('qs', q3(6.0, 2.4, .14), q3(6.12, 2.85, .14), .13, laiton, 20, .02)
lampe('qt_1', 'AREA', q3(-6, 4, 9), 900, CHAUD, q3(0, 0, 0), 2)
# --- la pendule de la classe, retournee
N_ = plateau(3600); n3 = V3(N_); boite('nt', n3(-14, -10, -.3), n3(14, 10, 0), bois); cyl('np', n3(0, 0, 0), n3(0, 0, .55), 3.7, W('pendule', (.10, .10, .11), rug=.45), 96); cyl('np', n3(0, 0, .55), n3(0, 0, .62), 3.4, W('pendule2', (.055, .055, .06), rug=.5), 96); boite('np', n3(-1.6, -1.25, .6), n3(1.6, 1.25, .95), W('pendule3', (.03, .03, .032), rug=.4), .08); boite('np', n3(-1.42, -1.05, .93), n3(1.42, 1.05, .965), W('bac', (.10, .10, .105), rug=.6)); boite('np', n3(-1.42, -.04, .95), n3(1.42, .04, 1.2), D.materials['R_pendule3']); cyl('np', n3(0, 2.4, .6), n3(0, 2.4, .66), .3, noirp, 30); texte('np_t', 'QUARTZ   2 x 1,5 V', n3(0, -1.85, .635), .34, (0, 0, 1), blancp, haut=(0, 1, 0)); cyl('np', n3(2.3, 1.2, .6), n3(2.3, 1.2, .85), .3, gris, 24)
PIL2 = [o for y, s_ in ((.53, 1), (-.53, -1)) for o in (cyl('pi', n3(-1.22 * s_, y, 1.3), n3(.55 * s_, y, 1.3), .40, noirp, 40), cyl('pi', n3(.55 * s_, y, 1.3), n3(1.16 * s_, y, 1.3), .40, W('cuivre', (.72, .30, .10), rug=.25, met=1), 40), cyl('pi', n3(1.16 * s_, y, 1.3), n3(1.30 * s_, y, 1.3), .14, acier, 24))]
lampe('np_1', 'AREA', n3(-6, 4, 9), 1050, CHAUD, n3(0, 0, 0), 2); lampe('np_2', 'AREA', n3(7, -4, 6), 160, BLEU, n3(0, 0, 0), 3)
# --- signaux par la fenetre : la lampe au premier plan, la voisine d'en face
TORS = torche((-9.45, 11.75, 3.62), .34, (0, .10, 1.72), True); VOIS = [boite('x_vois', (-41, 149.5, -14), (-36, 149.9, -8.5), W('voisine', (1, .72, .38), emi=5)), boite('x_voisb', (-38.7, 149.3, -14), (-38.4, 149.6, -8.5), noirp), boite('x_voisb', (-41, 149.3, -11.4), (-36, 149.6, -11.1), noirp)]
CACHES = [*TORS, *VOIS, *TORC, *ECHC, *DPR, *[o for r in RID for o in r], *RIDL, *POMP, *DISJ[1]]
def suite0():   # l'etat de depart de tout ce qui precede
    cache(*CACHES); cache(*TORC, *ECHL, *CHAI, *CADL, *DISJ[0], v=False); coffre_o(False, False)
suite0()
def rideaux(i): cache(*RID[i], *RIDL, v=False)

# ================================================================ LE LOCAL DE SPORT et son locataire
# --- couloir : la porte, a cote de celle de la cour
pspo = W('portesport', (.03, .17, .12), rug=.45); cache('large_fence_board_obj'); boite('so_fond', (107.0, -41.0, 0), (116.8, -40.6, 20), noirp); boite('so_cadre', (106.9, -40.35, 0), (116.8, -39.75, 19.9), gris, .1); PSPO = boite('so_porte', (107.7, -40, .1), (116.0, -39.5, 19.1), pspo, .08); cyl('so_p1', (108.8, -39.6, 8.6), (108.8, -38.9, 8.6), .22, acier); boite('so_p2', (108.6, -39.1, 8.4), (111.0, -38.8, 8.85), acier, .1); boite('so_pl', (108.3, -39.55, 6.6), (109.3, -39.42, 9.6), acier, .05); boite('so_bas', (108.0, -39.55, .4), (115.7, -39.44, 3.2), acier, .03)
[boite('so_gr', (109.9, -39.56, 13.4 + i * .55), (113.9, -39.42, 13.7 + i * .55), noirp, .04) for i in range(6)]; panneau('so_nom', (111.85, -39.3, 22.45), 8, 3.2, (0, 1, 0), image('sport', 'sport'))
# --- la piece : murs, petite fenetre a grille, et le mur troue
Y_ = plateau(3700); y3 = V3(Y_); RS = random.Random(18); mspo = W('mursport', (.34, .35, .31), (.47, .48, .43), .5, .9, relief=.3, split=2.7, bas=(.30, .50, .52)); briq = W('brique', (.20, .055, .03), (.38, .13, .075), 2.2, .95, relief=1)
FORME = [(.78, 0), (.82, .5), (.74, 1.1), (.57, 1.5), (.55, 1.62), (.76, 1.8), (.88, 2.15), (.85, 2.5), (1.02, 2.98), (.64, 2.84), (.55, 2.88), (.63, 3.36), (.73, 3.46), (.69, 3.62), (.55, 3.68), (.42, 3.60), (.41, 3.44), (.52, 3.36), (.42, 2.92), (.1, 2.98)]
def contour(x, z, s, jeu=.03, r=RS):
    P = FORME + [(-a, b) for a, b in FORME[::-1]]; L_ = []
    for a, b in zip(P, P[1:] + P[:1]):
        n = max(1, round(math.dist(a, b) / .12)) if a[1] + b[1] > 0 else 1; L_ += [(a[0] + (b[0] - a[0]) * i / n + (r.uniform(-jeu, jeu) if i or a[1] else 0), max(0, a[1] + (b[1] - a[1]) * i / n + (r.uniform(-jeu, jeu) if i or a[1] else 0))) for i in range(n)]
    return [(x + s * a, z + s * b) for a, b in L_]
def mur(n, x0, x1, z1, y, ep, trous, m, m2):
    """mur face a -y, avec des trous (contours fermes)"""
    B = bmesh.new(); E_ = []
    for c in [[(x0, -.02), (x1, -.02), (x1, z1), (x0, z1)], *trous]: q = [B.verts.new((a, 0, b)) for a, b in c]; E_ += [B.edges.new((q[i], q[(i + 1) % len(q)])) for i in range(len(q))]
    f = bmesh.ops.triangle_fill(B, use_beauty=True, use_dissolve=False, edges=E_)['geom']; f = [k for k in f if isinstance(k, bmesh.types.BMFace)]; g = bmesh.ops.extrude_face_region(B, geom=f)['geom']; bmesh.ops.translate(B, vec=(0, ep, 0), verts=[k for k in g if isinstance(k, bmesh.types.BMVert)]); bmesh.ops.recalc_face_normals(B, faces=B.faces)
    for k in B.faces: k.material_index = 0 if abs(k.normal.y) > .9 else 1
    me = D.meshes.new(n); B.to_mesh(me); B.free(); o = lie(O.new(n, me), m); me.materials.append(m2); o.location = y3(0, y, 0); return o
FE = [(-1.5, 5.6), (1.1, 5.6), (1.1, 7.2), (-1.5, 7.2)]; TX, TS = .15, 1.12
def salle_sport():
    boite('sq', y3(-7, -10.2, -.2), y3(7, 3.5, 0), W('solsport', (.10, .16, .15), (.15, .22, .20), 1.4, .45)); boite('sq', y3(-7.3, -10.2, 0), y3(-7, 3.5, 9), mspo); boite('sq', y3(7, -10.2, 0), y3(7.3, 3.5, 9), mspo); boite('sq', y3(-7.3, -10.2, 8.6), y3(7.3, 3.9, 8.9), plafond); boite('sq', y3(-7.3, -10.5, 0), y3(7.3, -10.2, 9), mspo)
    [boite('sq', y3(a, 3.2, b), y3(c, 3.52, d), gris, .03) for a, b, c, d in ((-1.65, 5.45, 1.25, 5.6), (-1.65, 7.2, 1.25, 7.35), (-1.65, 5.45, -1.5, 7.35), (1.1, 5.45, 1.25, 7.35))]; [cyl('sq', y3(-1.5 + i * .37, 3.3, 5.5), y3(-1.5 + i * .37, 3.3, 7.3), .045, W('ferforge', (.03, .03, .032), rug=.5, met=.8), 12) for i in range(1, 7)]; [cyl('sq', y3(-1.6, 3.26, z), y3(1.2, 3.26, z), .045, D.materials['R_ferforge'], 12) for z in (6.1, 6.7)]
    # tatamis : une pile, deux debout contre le mur
    ct = [W(f'tat{i}', c, tuple(k * 1.35 for k in c), 5, .75, relief=.15) for i, c in enumerate(((.03, .10, .36), (.42, .03, .025), (.03, .22, .11)))]
    for i in range(9): dx, dy = RS.uniform(-.09, .09), RS.uniform(-.07, .07); boite('sq', y3(-6.7 + dx, -.6 + dy, .02 + i * .27), y3(-3.0 + dx, 2.9 + dy, .27 + i * .27), ct[(0, 1, 0, 2, 1, 0, 0, 1, 2)[i]], .05, (0, 0, RS.uniform(-.02, .02)))
    for i, (y, k) in enumerate(((-1.5, 1), (-1.9, 0))): o = boite('sq', (-.14, -1.45, 0), (.14, 1.45, 4.4), ct[k], .05); o.location = y3(-6.05 + i * .34, y - .7, 2.25); o.rotation_euler = (0, .20, 0)
def tore(B, r1, r2, rot=(0, 0, 0), c=(0, 0, 0), n1=48, n2=6):
    M = Matrix.Translation(c) @ Matrix.Rotation(rot[1], 4, 'Y') @ Matrix.Rotation(rot[0], 4, 'X'); V_ = [[B.verts.new(M @ Vector(((r1 + r2 * math.cos(b)) * math.cos(a), (r1 + r2 * math.cos(b)) * math.sin(a), r2 * math.sin(b)))) for b in (k * 2 * math.pi / n2 for k in range(n2))] for a in (k * 2 * math.pi / n1 for k in range(n1))]
    return [B.faces.new((V_[a][b], V_[(a + 1) % n1][b], V_[(a + 1) % n1][(b + 1) % n2], V_[a][(b + 1) % n2])) for a in range(n1) for b in range(n2)]
def _ballon():
    me = D.meshes.new('ballonb'); B = bmesh.new(); bmesh.ops.create_uvsphere(B, u_segments=40, v_segments=24, radius=1)
    for rot in ((0, 0), (math.pi / 2, 0), (0, math.pi / 2)):
        for f in tore(B, 1, .022, rot): f.material_index = 1
    B.to_mesh(me); B.free(); [setattr(f, 'use_smooth', True) for f in me.polygons]; me.materials.append(W('basketb', (.50, .15, .03), (.62, .21, .05), 40, .55, relief=.5)); me.materials.append(noirp); return me
BASK = _ballon()
def ballon_b(p, r):
    o = lie(O.new('ballons', BASK)); o.location = p; o.scale = (r,) * 3; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (Matrix.Rotation(RS.uniform(0, 6), 4, 'Z') @ Matrix.Rotation(RS.uniform(0, 3), 4, 'X')).to_quaternion(); return o
def bac():   # le chariot de ballons
    X0, X1, Y0, Y1 = 3.4, 6.6, .4, 2.9; tu = W('tubebleu', (.03, .09, .30), rug=.35, met=.4)
    for x in (X0, X1): [cyl('sq', y3(x, y, .35), y3(x, y, 2.6), .06, tu, 14) for y in (Y0, Y1)]
    for z in (.55, 1.55, 2.6): [cyl('sq', y3(X0, y, z), y3(X1, y, z), .05, tu, 14) for y in (Y0, Y1)]; [cyl('sq', y3(x, Y0, z), y3(x, Y1, z), .05, tu, 14) for x in (X0, X1)]
    [cyl('sq', y3(X0 + i * .32, Y0, .55), y3(X0 + i * .32, Y0, 2.6), .02, tu, 8) for i in range(1, 10)]; [cyl('sq', y3(X0, Y0 + i * .31, .55), y3(X0, Y0 + i * .31, 2.6), .02, tu, 8) for i in range(1, 8)]; boite('sq', y3(X0, Y0, .5), y3(X1, Y1, .58), tu); [cyl('sq', y3(x, y - .06, .16), y3(x, y + .06, .16), .16, noirp, 20) for x in (X0, X1) for y in (Y0, Y1)]
    for z, L_ in ((1.02, [(a, b) for a in (3.9, 4.75, 5.6, 6.15) for b in (.88, 1.65, 2.42)]), (1.78, [(a, b) for a in (4.3, 5.15, 6.0) for b in (.95, 1.75, 2.4)]), (2.5, [(4.7, 1.1), (5.6, 1.3), (5.1, 2.0)])): [ballon_b(y3(a + RS.uniform(-.04, .04), b, z), .43) for a, b in L_]
def materiel():
    orp, blc = W('plot', (.72, .16, .015), rug=.45), D.materials['R_plastiqueblanc']
    def plot(x, y, z=0, s=1, base=True):
        if base: boite('sq', y3(x - .42 * s, y - .42 * s, z), y3(x + .42 * s, y + .42 * s, z + .07 * s), orp, .02)
        for a, b, m in ((0, .45, orp), (.45, .68, blc), (.68, .88, orp), (.88, 1.03, blc), (1.03, 1.3, orp)): cyl('sq', y3(x, y, z + .07 * s + a * s), y3(x, y, z + .07 * s + b * s), (.33 - .2 * a) * s, m, 32, (.33 - .2 * b) * s)
    [plot(-2.15, 2.5, i * .17, 1.15, i == 0) for i in range(6)]; plot(2.35, 2.35, 0, 1.15); plot(-3.6, -2.6, 0, 1.0); plot(3.05, -1.3, 0, 1.0); o = None
    for i, c in enumerate(((.65, .50, .02), (.55, .04, .03), (.03, .30, .55), (.10, .42, .08)) * 2): cyl('sq', y3(-2.75, -.9, .02 + i * .05), y3(-2.75, -.9, .07 + i * .05), .42, W(f'coup{i % 4}', c, rug=.4), 32, .2)
    # cerceaux, cordes, raquettes, chasubles
    for i, (c, x, z, r) in enumerate((((.60, .03, .05), -4.8, 5.6, 1.15), ((.03, .25, .60), -4.45, 5.45, 1.08), ((.62, .48, .02), -5.1, 5.35, 1.0))): me = D.meshes.new('sq'); B = bmesh.new(); tore(B, r, .05, (math.pi / 2, 0), n1=72, n2=12); B.to_mesh(me); B.free(); [setattr(f, 'use_smooth', True) for f in me.polygons]; lie(O.new('sq', me), W(f'cerc{i}', c, rug=.35)).location = y3(x, 3.38 - i * .07, z)
    cyl('sq', y3(-4.8, 3.5, 6.72), y3(-4.8, 3.1, 6.78), .05, acier, 12)
    for i, c in enumerate(((.62, .48, .02), (.05, .45, .12), (.60, .10, .02))):
        x = 2.2 + i * .85; cyl('sq', y3(x, 3.5, 5.2), y3(x, 3.2, 5.25), .04, acier, 10); o = boite('sq', y3(x - .36, 3.22, 3.9), y3(x + .36, 3.34, 5.18), W(f'chas{i}', c, tuple(k * .8 for k in c), 6, .9, relief=.8), .06, (0, 0, RS.uniform(-.05, .05))); [boite('sq', y3(x + s * .24 - .1, 3.2, 5.0), y3(x + s * .24 + .1, 3.36, 5.35), D.materials[f'R_chas{i}'], .04) for s in (-1, 1)]; texte('sq', str(RS.choice((7, 9, 4)) + i), y3(x, 3.2, 4.5), .55, (0, -1, 0), blc)
    et = D.materials['R_etagere']; boite('sq', y3(4.75, 2.3, 4.95), y3(6.95, 3.5, 5.07), et, .02); [ballon_b(y3(5.15 + i * .72, 2.9, 5.42), .35) for i in range(1)]; [cyl('sq', y3(5.8 + i * .5, 2.9, 5.07), y3(5.8 + i * .5, 2.9, 5.95), .2, W(f'gourde{i}', c, rug=.3), 24, .17) for i, c in enumerate(((.02, .20, .45), (.45, .05, .04)))]
    # le plinth (caisse de saut), un banc, un but de hockey... et une haie
    bp = bois
    for i in range(3): a = i * .09; boite('sq', y3(4.5 + a, -3.9 + a * .5, .05 + i * .62), y3(6.8, -1.2 - a * .5, .62 + i * .62), bp, .04); boite('sq', y3(4.46 + a, -3.0, .25 + i * .62), y3(4.6 + a, -2.1, .42 + i * .62), noirp, .03)
    boite('sq', y3(4.72, -3.8, 1.9), y3(6.8, -1.3, 2.3), W('cuirplinth', (.16, .06, .025), (.26, .11, .05), 6, .5, relief=.2), .14)
    for x in (-5.9, -4.0): [cyl('sq', y3(x, -5.0, .05), y3(x, -5.0, 1.75), .045, blc, 12), cyl('sq', y3(x, -5.0, .05), y3(x, -4.1, .05), .045, blc, 12)]
    boite('sq', y3(-6.05, -5.04, 1.6), y3(-3.85, -4.96, 1.95), rouge, .02); [boite('sq', y3(-5.7 + i * .65, -5.06, 1.6), y3(-5.4 + i * .65, -4.94, 1.95), blc) for i in range(3)]
    for p in ((1.9, 1.35, .43), (-1.7, .55, .43), (3.0, .1, .43)): SBAL.append(ballon_b(y3(*p), .43))
    panneau('sq', y3(3.05, 3.49, 6.45), 2.6, .95, (0, -1, 0), image('rangez', 'rangez')); panneau('sq', y3(-6.98, .9, 5.6), 2.2, 3.1, (1, 0, 0), image('spaf', 'affiche3'))
def dehors_sport():   # ce qu'on voit par le trou (la camera plonge : surtout le sol) : la rue, une palissade... et la suite du trajet
    boite('sq', y3(-60, 3.9, -.3), y3(60, 90, -.05), W('gazons', (.012, .026, .012), (.03, .055, .022), .8, .95, relief=.5)); boite('sq', y3(-60, 6.4, -.06), y3(60, 19, 0), W('ruesport', (.07, .08, .10), (.12, .13, .155), 1.4, .55, relief=.4)); boite('sq', y3(-60, 5.7, -.05), y3(60, 6.4, .14), beton); boite('sq', y3(-60, 19, -.05), y3(60, 21.8, .14), beton); [boite('sq', y3(x * 3.4 - .5, 12.6, 0), y3(x * 3.4 + 1.3, 13.0, .015), blancp) for x in range(-8, 9)]
    pal = W('palissade', (.20, .25, .29), (.30, .36, .40), 1.2, .8, relief=.4, etire=(4, 1, .4)); mur('sq', -16, 16, 3.4, 22, .2, [contour(.4, .14, .60, .015)], pal, pal); [boite('sq', y3(x * .8 - .02, 21.95, 0), y3(x * .8 + .02, 22.0, 3.4), noirp) for x in range(-20, 21) if abs(x * .8 - .4) > .66]
    cyl('sq', y3(4.6, 20.5, 0), y3(4.6, 20.5, 9), .12, gris, 14); boite('sq', y3(4.2, 17.5, 8.9), y3(5.0, 20.5, 9.1), D.materials['R_sod'], .04); lampe('sq', 'POINT', y3(3.2, 18.5, 8.3), 1500, SODIUM, taille=.5); lampe('sq', 'POINT', y3(.4, 26, 3), 2600, (1, .72, .36), taille=.6); lampe('sq', 'AREA', y3(-2, 9, 9), 420, BLEU, y3(0, 11, 0), 5)
    for x in range(-36, 37, 6): h = 3 + RS.uniform(-1, 1.5); me = D.meshes.new('sq'); B = bmesh.new(); bmesh.ops.create_icosphere(B, subdivisions=3, radius=h); [setattr(q, 'co', q.co * RS.uniform(.9, 1.1)) for q in B.verts]; B.to_mesh(me); B.free(); lie(O.new('sq', me), feuil).location = y3(x, 34, h * .6)
def gravats():
    for i in range(70): a = RS.uniform(-1.7, 1.9); s = RS.uniform(.04, .22) * (1.3 if i < 14 else .8); d = RS.uniform(2.2, 3.3) if i < 45 else RS.uniform(4, 7); boite('sg', y3(a - s, d - s, 0), y3(a + s, d + s * .8, s * 1.1), briq if i % 3 else mspo, s * .15, (RS.uniform(-.3, .3), RS.uniform(-.3, .3), RS.uniform(0, 3)))
SBAL = []; SPORT = nouveaux(salle_sport) + nouveaux(bac) + nouveaux(materiel) + nouveaux(dehors_sport); GRAV = nouveaux(gravats); MURP = mur('sm', -7, 7, 8.8, 3.5, .4, [FE], mspo, mspo); MURT = mur('sm', -7, 7, 8.8, 3.5, .4, [FE, contour(TX, 0, TS)], mspo, briq)
SPL = [lampe('sp_t', 'SPOT', y3(.9, -9.4, 3.6), 5200, (1, .93, .78), y3(-.05, 1.0, 1.9), .12, 62, .55), lampe('sp_r', 'AREA', y3(0, -8.6, 7.6), 60, (.85, .90, 1), y3(0, 1, 2), 5)]
# --- le chat : la tete vient de "Chat/glorp.blend" ; le corps d'origine etait une boule, celui-ci a des pattes, une taille et une queue
def vert_():
    m = mat('poil', (.13, .26, .045), (.36, .50, .15), 2.6, .8, relief=.35, etire=(1, 1, 1)); t = m.node_tree; g = next(n for n in t.nodes if n.type == 'NEW_GEOMETRY'); c = t.nodes.new('ShaderNodeTexCoord'); [t.links.new(c.outputs['Object'], l.to_socket) for l in list(g.outputs['Position'].links)]; b = t.nodes['Principled BSDF']; b.inputs['Sheen Weight'].default_value = .5; b.inputs['Sheen Tint'].default_value = (.7, 1, .4, 1); return m
POIL = vert_()
def visage():
    m = POIL.copy(); m.name = 'R_visage'; t = m.node_tree; N = t.nodes; L = t.links; b = N['Principled BSDF']; s = b.inputs['Base Color'].links[0].from_socket; i = N.new('ShaderNodeTexImage'); i.image = D.images.load(V3D + '/Chat/glorp_skin.jpg', check_existing=True); i.extension = 'EXTEND'; i.interpolation = 'Cubic'
    c = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Location'].default_value = (-.03 / .46, 1.0, .25 / .40); mp.inputs['Scale'].default_value = (1 / .46, 1.35, 1 / .40); L.new(c.outputs['Object'], mp.inputs[0]); g = N.new('ShaderNodeVectorMath'); g.operation = 'LENGTH'; L.new(mp.outputs[0], g.inputs[0])
    r = N.new('ShaderNodeValToRGB'); r.color_ramp.interpolation = 'EASE'; r.color_ramp.elements[0].position = .55; r.color_ramp.elements[0].color = (1, 1, 1, 1); r.color_ramp.elements[1].position = .95; r.color_ramp.elements[1].color = (0, 0, 0, 1); L.new(g.outputs['Value'], r.inputs[0]); x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; L.new(r.outputs[0], x.inputs[0]); L.new(s, x.inputs[6]); L.new(i.outputs[0], x.inputs[7]); L.new(x.outputs[2], b.inputs['Base Color']); return m
SKIN = visage(); OEIL = W('oeil', (.012, .035, .018), rug=.06, coat=1); LUEUR = W('lueur', (.20, 1, .05), emi=2.2)
def forme(n, os_, boules, m, vox=.028, lisse=9):
    """volume organique : os (a, b, r1, r2) et boules (c, rayons) fondus ensemble"""
    B = bmesh.new()
    for a, b, r1, r2 in os_:
        a, b = Vector(a), Vector(b); q = (b - a).to_track_quat('Z', 'Y').to_matrix().to_4x4(); bmesh.ops.create_cone(B, cap_ends=True, segments=24, radius1=r1, radius2=r2, depth=(b - a).length, matrix=Matrix.Translation((a + b) / 2) @ q); [bmesh.ops.create_uvsphere(B, u_segments=24, v_segments=14, radius=r, matrix=Matrix.Translation(p)) for p, r in ((a, r1), (b, r2))]
    for c, r in boules: bmesh.ops.create_uvsphere(B, u_segments=32, v_segments=20, radius=1, matrix=Matrix.Translation(c) @ Matrix.Diagonal((*r, 1)))
    me = D.meshes.new(n); B.to_mesh(me); B.free(); o = lie(O.new(n, me), m); k = o.modifiers.new('r', 'REMESH'); k.mode = 'VOXEL'; k.voxel_size = vox; k.use_smooth_shade = True; k = o.modifiers.new('s', 'SMOOTH'); k.factor = .5; k.iterations = lisse; return o
def fige(o):   # applique les modificateurs : les copies et l'animation sont plus rapides
    bpy.context.view_layer.update(); me = D.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = me; return o
def pelage(o, n, l, nu=()):
    """nu : (centre, rayon) sans poils"""
    o.modifiers.new('poils', 'PARTICLE_SYSTEM'); s = o.particle_systems[-1].settings; s.type = 'HAIR'; s.count = n; s.hair_length = l; s.hair_step = 3; s.render_step = s.display_step = 3; s.use_advanced_hair = True; s.child_type = 'INTERPOLATED'; s.rendered_child_count = 7; s.clump_factor = .25; s.roughness_2 = .012; s.normal_factor = .012; s.tangent_factor = .02; s.root_radius = .35; s.tip_radius = .05; s.radius_scale = .012; s.material = 1; g = o.vertex_groups.new(name='poils')
    for q in o.data.vertices: k = min([1] + [max(0, ((q.co - Vector(c)).length - a) / .10) for c, a in nu]); g.add([q.index], min(1, k), 'REPLACE')
    o.particle_systems[-1].vertex_group_density = o.particle_systems[-1].vertex_group_length = 'poils'
def chat_():
    X_ = lambda s: [((.50, s * .15, .98), (.54, s * .145, .12), .125, .078), ((-.60, s * .17, .95), (-.42, s * .175, .56), .19, .105), ((-.42, s * .175, .56), (-.70, s * .165, .32), .098, .068), ((-.70, s * .165, .32), (-.66, s * .16, .10), .066, .062)]
    q = [(-.80, 0, 1.12), (-1.08, .02, 1.22), (-1.22, .04, 1.50), (-1.20, .04, 1.82), (-1.06, .02, 2.05), (-1.10, 0, 2.28)]; T_ = [(a, b, .088 - i * .006, .082 - i * .006) for i, (a, b) in enumerate(zip(q, q[1:]))]
    co = fige(forme('cht', [((-.58, 0, 1.02), (.10, 0, 1.0), .245, .215), ((.10, 0, 1.0), (.48, 0, 1.06), .215, .27), ((.50, 0, 1.12), (.80, 0, 1.52), .235, .20), *X_(1), *X_(-1), *T_], [((.61, s * .145, .065), (.15, .095, .07)) for s in (1, -1)] + [((-.58, s * .16, .06), (.15, .09, .065)) for s in (1, -1)], POIL)); P = [co]
    with D.libraries.load(V3D + '/Chat/glorp.blend') as (a, b): b.objects = ['glorp']
    g = b.objects[0]; B = bmesh.new(); B.from_mesh(g.data); B.verts.ensure_lookup_table(); vu = set(); gard = None
    for v_ in B.verts:
        if v_ in vu: continue
        pile, part = [v_], []
        while pile:
            k = pile.pop()
            if k not in vu: vu.add(k); part.append(k); pile += [e.other_vert(k) for e in k.link_edges]
        if len(part) == 26 and max(k.co.y for k in part) < 1 and max(k.co.y for k in part) - min(k.co.y for k in part) > .5: gard = set(part)
    bmesh.ops.delete(B, geom=[k for k in B.verts if k not in gard], context='VERTS'); me = D.meshes.new('chh'); B.to_mesh(me); B.free(); h = lie(O.new('chh', me), SKIN); [setattr(f, 'use_smooth', True) for f in me.polygons]; k = h.modifiers.new('s', 'SUBSURF'); k.levels = k.render_levels = 3; fige(h); P.append(h)
    or_ = [cyl('cho', (s * .30, -.06, .14), (s * .46, -.05, .54), .215, m, 32, .015) for s in (1, -1) for m in (POIL, W('oreille', (.20, .20, .07), rug=.8))]
    for i, o in enumerate(or_): o.scale = (1, .42, 1) if i % 2 == 0 else (.68, .30, .82); o.location.y -= .055 * (i % 2)
    P += or_ + [cable('cha', [(s * .17, -.26, .26), (s * .20, -.30, .46), (s * .26, -.31, .66)], .022, POIL) for s in (1, -1)]
    def boule_(p, e, m): me = D.meshes.new('chb'); B = bmesh.new(); bmesh.ops.create_uvsphere(B, u_segments=28, v_segments=18, radius=1); B.to_mesh(me); B.free(); [setattr(f, 'use_smooth', True) for f in me.polygons]; o = lie(O.new('chb', me), m); o.location = p; o.scale = e; return o
    P += [boule_((s * .26, -.31, .69), (.055, .055, .055), POIL) for s in (1, -1)]; yeux = [boule_(p, (.082, .03, .046), OEIL) for p in ((-.172, -.672, -.18), (.225, -.655, -.18))]
    for o, a, r in zip(yeux, (-.33, .37), (.16, -.16)): o.rotation_euler = (-.25, r, a)
    P += yeux; pup = [boule_(p, (.013, .012, .038), noirp) for p in ((-.179, -.699, -.189), (.235, -.681, -.189))]; P += pup; nz = W('nez', (.085, .060, .020), rug=.4); P += [boule_((.032, -.752, -.335), (.050, .034, .030), nz)] + [cable('chm', [(.032, -.758, -.365), (.032 + s * .012, -.742, -.412), (.032 + s * .06, -.722, -.436), (.032 + s * .115, -.695, -.462)], .008, nz) for s in (1, -1)] + [cable('chm', [(.032 + s * .16, -.70, -.33 + k * .04), (.032 + s * .36, -.69, -.31 + k * .09), (.032 + s * .58, -.60, -.33 + k * .13)], .0024, D.materials['R_plastiqueblanc']) for s in (1, -1) for k in (-1, 0, 1)]; te = O.new('chtete', None); sc.collection.objects.link(te); ra = O.new('chat', None); sc.collection.objects.link(ra)
    for o in P[1:]: o.parent = te
    pelage(co, 9000, .075); pelage(h, 8000, .055, (((-.172, -.672, -.18), .10), ((.225, -.655, -.18), .10), ((.032, -.74, -.36), .07))); te.parent = ra; co.parent = ra; te.scale = (.84,) * 3; te.rotation_euler = (0, 0, math.pi / 2); te.location = (.84, 0, 1.86); return dict(tout=P, racine=ra, tete=te, yeux=yeux, pup=pup)
def clone(c):
    N_ = {o: o.copy() for o in (*c['tout'], c['racine'], c['tete'])}
    for o, n in N_.items(): sc.collection.objects.link(n); n.parent = N_.get(o.parent)
    return dict(tout=[N_[o] for o in c['tout']], racine=N_[c['racine']], tete=N_[c['tete']], yeux=[N_[o] for o in c['yeux']], pup=[N_[o] for o in c['pup']])
CHATS = [chat_()]; CHATS += [clone(CHATS[0]) for _ in range(4)]
def place(c, x, y, z=0, r=0, s=1.0, tx=0, ty=0, h=1.0, tete=(0, 0, 0)):
    """r : ou il regarde (0 = la camera) ; h : ecrasement vertical ; tx, ty : inclinaison"""
    e = c['racine']; e.location = y3(x, y, z); e.rotation_euler = (tx, ty, r - math.pi / 2); e.scale = (s / math.sqrt(h), s / math.sqrt(h), s * h); c['tete'].rotation_euler = (tete[0], tete[1], math.pi / 2 + tete[2])
CX, CY, CR, CS = .1, -1.0, .24, 1.25   # sa place au milieu du local
def local_sport(chat=False, lum=True, trou=False, noir=False):
    cache(*SPL, v=not lum); cache(MURP, v=trou); cache(MURT, *GRAV, v=not trou); [cache(*c['tout'], v=not (chat and i == 0)) for i, c in enumerate(CHATS)]; place(CHATS[0], CX, CY, r=CR, s=CS)
    cache(*SPORT, v=False)
    if noir: cache(*SPORT, MURP, *CHATS[0]['tout']); cache(*CHATS[0]['yeux'], *CHATS[0]['pup'], v=False)
    for o, p in zip(CHATS[0]['yeux'] + CHATS[0]['pup'], 'yypp'): o.scale = [(.100, .036, .056), (.015, .014, .046), (.125, .045, .082), (.020, .03, .072)][(p == 'p') + 2 * noir]; o.data.materials[0] = noirp if p == 'p' else LUEUR if noir else OEIL
    bg.inputs[1].default_value = 0 if noir else .9

# --- la boite de nuit : boule a facettes, projecteurs, chats en serie.  124 images, 4 par temps (150 a la minute)
def boite_de_nuit():
    me = D.meshes.new('dq'); B = bmesh.new(); bmesh.ops.create_uvsphere(B, u_segments=26, v_segments=16, radius=.62); B.to_mesh(me); B.free(); o = lie(O.new('dqb', me), W('facettes', (.9, .92, .95), rug=.08, met=1)); o.location = y3(0, -.4, 7.2); cyl('dq', y3(0, -.4, 7.8), y3(0, -.4, 8.6), .03, noirp, 8)
    l = lampe('dqp', 'POINT', y3(0, -.4, 6.4), 2600, (1, 1, 1), taille=.02); l.data.use_nodes = True; t = l.data.node_tree; e = t.nodes['Emission']; c = t.nodes.new('ShaderNodeTexCoord'); m = t.nodes.new('ShaderNodeMapping'); m.name = 'tourne'; q = t.nodes.new('ShaderNodeTexVoronoi'); q.inputs['Scale'].default_value = 7; q.inputs['Randomness'].default_value = .35; k = t.nodes.new('ShaderNodeMath'); k.operation = 'LESS_THAN'; k.inputs[1].default_value = .20; t.links.new(c.outputs['Normal'], m.inputs[0]); t.links.new(m.outputs[0], q.inputs['Vector']); t.links.new(q.outputs['Distance'], k.inputs[0]); t.links.new(k.outputs[0], e.inputs['Strength'])
    for i in range(6):
        m = D.materials.new(f'R_faisceau{i}'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); a, e, x, u = [t.nodes.new('ShaderNode' + n) for n in ('BsdfTransparent', 'Emission', 'AddShader', 'OutputMaterial')]; e.inputs[1].default_value = .032; t.links.new(a.outputs[0], x.inputs[0]); t.links.new(e.outputs[0], x.inputs[1]); t.links.new(x.outputs[0], u.inputs[0]); p = y3(-6 + i * 2.4, (2.9, -3)[i % 2], 8.3); lampe(f'dqs{i}', 'SPOT', p, 4200, (1, 1, 1), y3(0, 0, 0), .1, 26, .3); f = cyl(f'dqf{i}', (0, 0, 0), (0, 0, -11), .04, m, 28, 1.9); f.visible_shadow = False; bm = f.data; [setattr(q, 'co', q.co + Vector((0, 0, 0))) for q in bm.vertices]
    lampe('dql', 'AREA', y3(0, -8.5, 6.5), 260, (1, 1, 1), y3(0, 0, 1.5), 4); lampe('dqk', 'SPOT', y3(1.5, -9, 7.5), 2300, (1, .98, .86), y3(0, 0, 0), .3, 22, .5)
DISCO = nouveaux(boite_de_nuit); cache(*DISCO); FINDANSE = 124
def danse(f):
    """tout regler pour l'image f.  Epilepsie : ni eclair ni lumiere qui bat ; les couleurs glissent lentement et chaque cadrage dure 8 images"""
    H_ = lambda h, s=1, v_=1: colorsys.hsv_to_rgb(h % 1, s, v_); b = f / 4; te = int(b); club = f >= 8; sin, cos, pi = math.sin, math.cos, math.pi; K = CHATS; rnd = random.Random(f)
    local_sport(chat=True); cache(*DISCO, v=not club); cache(*SPL, v=club); bg.inputs[1].default_value = .4; ang = 3 * pi * (f / 8) ** 2 if f < 8 else 3 * pi + (f - 8) * 1.15
    if club:
        for i in range(6):
            c = H_(b * .11 + i * .17); l = O[f'dqs{i}']; l.data.color = c; cible = y3(4.2 * sin(b * 1.1 + i * 1.7), -.5 + 2.6 * cos(b * .9 + i * 2.3), 0); q = (cible - l.location).to_track_quat('-Z', 'Y'); l.rotation_quaternion = q; l.data.energy = 3000; fa = O[f'dqf{i}']; fa.rotation_quaternion = q; fa.location = l.location + q @ Vector((0, 0, -5.5)); D.materials[f'R_faisceau{i}'].node_tree.nodes['Emission'].inputs[0].default_value = (*c, 1)
        O['dqp'].data.node_tree.nodes['tourne'].inputs['Rotation'].default_value = (.2, .1, f * .11); O['dqp'].data.color = H_(b * .11 + .5, .35); O['dqb'].rotation_euler = (0, 0, f * .11); O['dql'].data.color = H_(b * .11 + .33, .75); O['dql'].data.energy = 125
    saut = abs(sin(pi * b)); h = 1 + .13 * cos(2 * pi * b) if club else 1
    for i, (o, p) in enumerate(zip(SBAL, SBAL0)): o.location = p + Vector((0, 0, (.9 + .3 * i) * abs(sin(pi * (b + i * .33))) if club else 0)); 
    vue = [(0, -9.9, 4.2), (.05, 2.5, 2.75), 24, 0]
    if f < 8: q = f / 8; vue = [(0, -9.9 + 2.6 * q, 4.2 - .9 * q), (.08, 2.5 - 2 * q, 2.75 - .6 * q), 24 + 4 * q, 0]; place(K[0], CX, CY, 0, CR + ang, CS)
    elif f < 32: place(K[0], CX, CY, .3 * saut, CR + ang, CS, h=h, tx=.10 * sin(pi * b)); vue = [(2.6 * sin(f * .13), -7.0, 2.7), (.1, -.8, 1.9), 26, .05 * sin(pi * b / 2)]
    elif f < 64:
        place(K[0], CX, CY, .22 * saut, CR + ang, CS, h=h, tete=(.18 * sin(pi * b), 0, 0)); k = (f - 32) // 8
        vue = [[(.1, -5.0, 2.7), (.1, -1, 2.15), 42, .16], [(-2.5, -3.9, .45), (.05, -.8, 1.9), 22, -.14], [(.1, -2.4, 7.6), (.1, -.8, 0), 22, f * .1], [(2.3, -4.3, 1.4), (.1, -1, 1.9), 28, .12]][k]
        if k == 0: place(K[0], CX, CY, .10 * saut, .55 * sin(pi * b * 2) + (2 * pi * (f % 4) / 4 if f % 8 > 3 else 0), CS, h=h, tete=(0, .30 * sin(pi * b), 0))
    elif f < 96:
        a = 2 * pi * (f - 64) / 16; x, y, z = .1 + 2.1 * cos(a), -1.6 + 1.6 * sin(a), 1.3 * saut
        if f >= 80: q = (f - 80) / 16; P = ((-1.6, -2.4, 0), (-4.8, 1.0, 2.45), (-4.8, 1.0, 2.45), (.2, .6, 0), (5.0, 1.6, 3.0), (5.0, 1.6, 3.0), (1.6, -2.6, 0), (CX, CY, 0)); i = min(6, int(q * 7)); u = q * 7 - i; x, y, z = (P[i][k] + (P[i + 1][k] - P[i][k]) * u for k in range(3)); z += 1.1 * sin(pi * u)
        place(K[0], x, y, z, ang, CS, h=h); vue = [(1.2 * sin(f * .1), -9.6, 4.6), (0, 0, 2.5), 22, .05 * sin(pi * b)]
    elif f < 112:
        for i, x in enumerate((-2.5, -1.2, .1, 1.4, 2.7)): cache(*K[i]['tout'], v=False); place(K[i], x, -1.3 + .5 * (i % 2), .5 * abs(sin(pi * (b + i * .25))), (1 if i % 2 else -1) * ang + i, 1.0, h=1 + .13 * cos(2 * pi * b + i))
        vue = [(-1.5 + 3 * (f - 96) / 16, -7.6, 2.5), (.1, -1, 1.8), 24, .06 * sin(pi * b)]
    else:
        q = min(1, (f - 112) / 6); y = CY - 2.0 * q; x = CX; z = .2 * saut; s = CS
        if f >= 118: u = (f - 117) / 6; y += (3.3 - y) * u ** 1.4; x += (TX - x) * u; z = .5 * sin(pi * u); s = CS * (1 + .15 * u)
        place(K[0], x, y, z, CR + ang * 1.7, s, tx=.25 * sin(ang)); g = rnd.uniform; vue = [(g(-.06, .06), -9.9, 4.2 + g(-.05, .05)), (.05, 2.5, 2.75), 24, g(-.02, .02)]
    p = Vector(K[0]['racine'].location) if not 96 <= f < 112 else y3(.1, -1.1, 0); k = O['dqk']; k.location = Vector((y3(*vue[0]).x + 1.2, y3(*vue[0]).y - .3, min(7.9, vue[0][2] + 3.2))); k.rotation_quaternion = (p + Vector((0, 0, 1.3)) - k.location).to_track_quat('-Z', 'Y'); k.data.spot_size = math.radians(48 if 96 <= f < 112 else 26); k.data.energy = 38 * (p - k.location).length_squared
    cam.location = y3(*vue[0]); cam.rotation_mode = 'QUATERNION'; cam.rotation_quaternion = (y3(*vue[1]) - y3(*vue[0])).to_track_quat('-Z', 'Y') @ Matrix.Rotation(vue[3], 4, 'Z').to_quaternion(); cam.data.lens = vue[2]; cam.data.dof.use_dof = False
SBAL0 = [o.location.copy() for o in SBAL]

# --- le petit matin
def ciel(jour):
    e = rp.color_ramp.elements; N_ = ((.030, .042, .075), (.015, .024, .052), (.004, .007, .019)); J__ = ((1.0, .50, .22), (.62, .44, .42), (.16, .26, .46))
    for k in range(3): e[k].color = (*(J__ if jour else N_)[k], 1)
    ad.inputs[0].default_value = 0 if jour else 1; bg.inputs[1].default_value = 1.15 if jour else .9; SOLEIL.data.color = (1, .62, .36) if jour else BLEU; cache(*LUNED, v=bool(jour))
MATIN = ('aube', 'salle_matin', 'banquette_jour', 'porte_dir'); JP = lampe('p_jour', 'AREA', (190, -440, 28), 26000, (1, .88, .74), (140, -470, 6), 14); cache(JP)

def montre(n): cache(*TAB.values()); cache(TAB[n], v=False); cache(*PHOTO, v=n not in ('charge', 'credits'))
coin = lambda x0, y0, x1, y1: [tuple(M_ + Vector((x0 / 120 - 10, -.02, 5.3 - y0 / 120))), tuple(M_ + Vector((x1 / 120 - 10, -.02, 5.3 - y1 / 120)))]

exec(compile(open(ICI + '/salles.py', encoding='utf8').read(), 'salles.py', 'exec'))   # les nouvelles salles

# ================================================================ VUES : position, cible, focale, zones cliquables, lune, exposition
v = Vector; Z = {}
def Vue(n, loc, cible, f, zones={}, avant=None, sun=((-.2, -.75, -.6), 1.1), expo=0, dof=None): Z[n] = (loc, cible, f, zones, avant, sun, expo, dof)
sal = ((-.25, -.85, -.55), 1.6)
Vue('bureau', (19.5, 4.4, 4.0), (15.0, 5.6, 1.0), 27, {'suite': [(-20, -11, 0), (0, 10, 6)]}, sun=sal, expo=.35)
Vue('salle', (19.75, 4.7, 3.35), (0, 2.2, .1), 18, {'porte': ['porte'], 'fenetre': [(4.77, 11.6, 1.6), (13, 11.6, 6.9)], 'telephone': [TEL], 'postit': [PIT], 'sac': SACP, 'horaires': [HOR], 'ecran': [ECR], 'pendule': ['c_horl']}, sun=sal, expo=.85)
Vue('porte', (-1.2, -3.6, 2.4), (-1.75, -11, 2.55), 26, {'poignee': ['porte'], 'horaires': [HOR]}, sun=sal, expo=.85)
lampe('c_hor', 'AREA', (PX - 1.2, -7.5, 5.4), 26, CHAUD, (PX - 2.1, -11.1, 2.8), 1)
Vue('horaires', (PX - 1.95, -6.7, 3.0), (PX - 2.1, -11.1, 2.95), 34, sun=sal, expo=.8)
Vue('postit', PC + nn * 1.25 + Vector((0, 0, .22)) - gd * .1, PC + Vector((0, 0, .04)), 50, sun=sal, expo=.85, dof=PIT)
Vue('telephone', (16.72, 5.45, 2.02), (15.68, 5.72, .99), 45, sun=sal, expo=.6, dof=TELE)
Vue('fenetre', (-9.6, 5.2, 4.2), (-9.3, 40, -3.2), 22, {'saut': [(-15.3, 11.6, 1.6), (-5.2, 11.6, 6.9)]}, sun=sal, expo=.9)
Vue('chute', (6, 74, 4), (6.5, 88, -30), 20, sun=((-.2, .3, -.9), .5), expo=1.0)
Vue('couloir', (44, -12, 15), (165, -11.5, 13.5), 21, {'cdi': ['Cube.309_Cube.337'], 'aile': PAIL, 'cour': ['Object004.001'], 'digicode': [DIGI, 'Cube.309_Cube.001'], 'casier': ['casier', 'casier.005', 'casier_o'], 'plan': [PLAN], 'local': [PLOC], 'sport': [PSPO], 'escalier': PVES[:2]}, sun=((-.1, .8, -.6), 0), expo=.2)
PROFZ = {'liege': ['p_liege'], 'coffre': COF, 'frigo': ['p_frigo'], 'carton': ['ca_et', 'ca'], 'banquette': ['p_matel']}; prof = dict(sun=((0, 0, -1), 0)); on = lambda e: (lambda: (cache(*C0, v=e), cache(*C1, VOY, *LM, v=not e)))
Vue('profs_off', (196, -436, 19), (166, -478, 9), 27, {'cafe': ['espresso_machine_Mesh'], 'prise': [MU, *C0[1:]], **PROFZ}, on(False), expo=.3, **prof)
Vue('profs_on', (196, -436, 19), (166, -478, 9), 27, {'cafe': ['espresso_machine_Mesh'], 'prise': [MU], **PROFZ}, on(True), expo=.3, **prof)
for n, e in (('off', False), ('on', True)): q = Z['profs_' + n]; Vue(f'profs_{n}_o', *q[:4], lambda e=e: (on(e)(), sorti(True)), *q[5:])
Vue('cafe_off', (171.5, -468.5, 14.5), (165.6, -482.5, 8.1), 36, {'tasse': ['objCup']}, on(False), expo=.35, **prof)
Vue('cafe_on', (171.5, -468.5, 14.5), (165.6, -482.5, 8.1), 36, {'tasse': ['objCup']}, on(True), expo=.35, **prof)
for n, e in (('off', False), ('on', True)): q = Z['cafe_' + n]; Vue(f'cafe_{n}_o', *q[:4], lambda e=e: (on(e)(), sorti(True)), *q[5:])
Vue('prise_off', (185.4, -469.5, 7.4), (184.4, -484, 3.5), 34, {'prise': [MU, *C0[1:]]}, on(False), expo=.9, **prof)
Vue('prise_on', (185.4, -469.5, 7.4), (184.4, -484, 3.5), 34, {'prise': [MU]}, on(True), expo=.9, **prof)
cour = dict(sun=((.55, .35, -.6), .55))
Vue('cour', (-84, -311, 7.2), (-135, -325.6, 6.2), 25, {'sac': ['tied'], 'ballons': ['soccer_ball', 'soccer_ball.001', 'soccer_ball.002', *GANTS], 'cloture': [(-151, -346, 0), (-138, -346, 4.5), (-135.5, -333.2, .6)], 'cantine': PCC_}, lambda: cache(*GANTS, v=False), expo=1.25, **cour)
loc, cib, fo, zo, _, su, ex, do = Z['cour']; Z['cour_vide'] = (loc, cib, fo, {k: z if k != 'ballons' else z[:3] for k, z in zo.items()}, lambda: cache(*GANTS), su, ex, do)
for n, g in (('gants', False), ('gants_vide', True)): Vue(n, (-102.6, -305.4, 5.0), (-109.0, -308.0, 1.0), 34, {'gants': GANTS}, (lambda g=g: cache(*GANTS, v=g)), expo=1.2, **cour)
Vue('cloture', (-127, -324, 5.6), (-148, -345, 3.6), 27, sun=((.55, .35, -.6), 1.0), expo=1.3)
nul = dict(sun=((0, 0, -1), 0))
Vue('cadenas', A + v((0, -10.5, .5)), A + v((0, 0, .35)), 42, {f'm{i}': [(A.x - 1.35 + i * .9 - .36, A.y - 1.27, -.62), (A.x - 1.35 + i * .9 + .36, A.y - 1.27, .52)] for i in range(4)}, **nul)
for n, g in (('cartable', False), ('cartable_vide', True)): Vue(n, B_ + v((.3, -4.6, 8.6)), B_ + v((0, -.1, -1)), 35, {'cle': CLE}, (lambda g=g: cache(*CLE, v=g)), **nul)
Vue('digicode', C_ + v((1.5, -13, .1)), C_ + v((1.5, 0, -.25)), 40, {'t' + t: [o] for t, o in TOU.items()}, **nul)
Vue('tasse', E_ + v((.3, -2.6, 9.4)), E_ + v((0, -.1, .5)), 48, **nul)
Vue('passage', G_ + v((0, -17, 4.6)), G_ + v((0, 5, 5.0)), 30, **nul)
Vue('rue', R_ + v((-4, -33, 6.5)), R_ + v((-4, 20, 9.9)), 21, sun=((-.35, -.8, -.5), .5), expo=.95)

Vue('pc', (19.0, 5.75, 3.15), (15.45, 6.72, 1.24), 35, {'prise': [(15.0, 5.9, .96), (16.4, 8.4, 2.3)]}, sun=sal, expo=.9)
Vue('pc_on', (19.0, 5.75, 3.15), (15.45, 6.72, 1.24), 35, {'ecran': [ECR2]}, lambda: ordi(True), sun=sal, expo=.9)
for n, g in (('carton', False), ('carton_vide', True)): Vue(n, h3(1.2, -9.2, 8.4), h3(.1, -.1, 1.1), 40, {'tour': TOURC}, (lambda g=g: cache(*TOURC, v=g)), **nul)
for n, g, k in (('frigo', False, False), ('frigo_vide', True, False), ('frigo_c', False, True), ('frigo_vide_c', True, True)): Vue(n, i3(-.4, -13.5, 1.6), i3(0, 0, .35), 36, {'souris': MOUS, 'canette': CANE}, (lambda g=g, k=k: (cache(*MOUS, v=g), cache(*CANE, v=k))), **nul)
for n, g in (('casier', False), ('casier_vide', True)): Vue(n, j3(-1.6, -13.2, 1.0), j3(.1, 1, -.2), 36, {'cable': CABL}, (lambda g=g: cache(*CABL, v=g)), **nul)
Vue('banquette', (158, -451, 17), (137.5, -468.5, 7.2), 31, {'lit': ['p_matel', 'p_couss']}, on(False), expo=.75, **prof)
Vue('banquette_jour', (158, -451, 17), (137.5, -468.5, 7.2), 31, {}, lambda: (on(False)(), cache(JP, v=False)), expo=.75, **prof)
for n in ('banquette', 'banquette_jour'): q = Z[n]; Vue(n + '_o', *q[:4], lambda f=q[4]: (f(), sorti(True)), *q[5:])
Vue('plafond_profs', (137.5, -470, 10.4), (147, -455, 34), 20, {}, on(True), expo=.9, **prof)
for i in range(8): Vue('directeur' if i == 7 else f'dir{i}', (44, -12, 15), (165, -11.5, 13.5), 21, {}, (lambda i=i: qui(i)), sun=((-.1, .8, -.6), 0), expo=.35)
Vue('porte_dir', (-1.2, -3.6, 2.4), (-1.35, -11, 2.45), 26, {}, lambda: entre(True), sun=((-.25, -.85, -.35), 2.4), expo=.35)
Vue('salle_matin', (19.75, 4.7, 3.35), (0, 2.2, .1), 18, {}, lambda: ordi(True), sun=((-.45, -.85, -.32), 4.5), expo=.1)
Vue('salle_nuit', (19.75, 4.7, 3.35), (0, 2.2, .1), 18, {}, lambda: ordi(True), sun=sal, expo=.85)
Vue('aube', R_ + v((-4, -33, 6.5)), R_ + v((-4, 20, 9.9)), 21, sun=((.55, .75, -.34), 2.6), expo=.1)

# les autres fins
Vue('pendule', n3(.6, -6.6, 10.6), n3(0, 0, .4), 40, {'piles': PIL2}, lambda: cache(*PIL2, v=False), **nul); Vue('pendule_vide', n3(.6, -6.6, 10.6), n3(0, 0, .4), 40, {'piles': PIL2}, lambda: cache(*PIL2), **nul)
cl = Z['cloture']
for a, t in (('', True), ('_vide', False)):
    for b, e in (('', False), ('_e', True)): Vue(f'cloture{a}{b}', cl[0], cl[1], cl[2], {'torche': TORC, 'echelle': ECHC}, (lambda t=t, e=e: (montre_(TORC, t), montre_(ECHC, e))), sun=cl[5], expo=cl[6])
Vue('signal', (-10.25, 8.9, 4.3), (-24, 150, -7), 30, {'voisine': VOIS[:1], 'lampe': TORS}, lambda: cache(*TORS, *VOIS, v=False), sun=sal, expo=.9)
Vue('pompiers', R_ + v((-6, -33, 6.5)), R_ + v((-9, 20, 9.9)), 23, {}, lambda: cache(*POMP, v=False), sun=((-.35, -.8, -.5), .5), expo=.8)
Vue('liege', (161, -459.5, 21), (161, -485, 21), 36, {k: [o for o in O if o.name.startswith('p_note') and o.data.materials[0].name == f'I_pn{i}'] for i, k in ((0, 'morse'), (2, 'ratio'), (4, 'rappel'), (6, 'perdu'), (8, 'cantine'))}, on(False), expo=.75, **prof)
for k, q in Z['liege'][3].items():
    if k in ('morse', 'ratio', 'rappel'): c_ = q[0].matrix_world.translation; Vue('note_' + k, c_ + v((-.4, 7.2, .1)), c_, 33, {}, on(False), expo=.9, **prof)
Vue('plan', (79.6, 1.8, 13.2), (80.6, 15.08, 12.6), 32, sun=((-.1, .8, -.6), 0), expo=.6)
Vue('local_porte', (80.5, -12, 13.5), (86.7, -39.5, 14.4), 26, {'porte': [PLOC]}, sun=((-.1, .8, -.6), 0), expo=.9)
for n, e in (('local', True), ('local_vide', False)): Vue(n, l3(.1, -9.6, 4.3), l3(0, 2.5, 3.5), 27, {'echelle': [*ECHL, *CADL], 'tableau': TABL[:1]}, (lambda e=e: montre_(ECHL + CHAI + CADL, e)), **nul)
Vue('fleches', k3(0, -12.0, .3), k3(0, 0, .15), 42, {f'm{i}': [(K_.x - 1.8 + i * .9 - .36, K_.y - 1.27, -.62), (K_.x - 1.8 + i * .9 + .36, K_.y - 1.27, .52)] for i in range(5)}, **nul)
for n, e in (('disj_off', 0), ('disj_on', 1)): Vue(n, u3(0, -14.5, .5), u3(0, 0, .15), 38, {f'd{i}': [(U_.x - 4.75 + i * 1.9 - .74, U_.y - .8, -1.78), (U_.x - 4.75 + i * 1.9 + .74, U_.y - .8, 1.28)] for i in range(6)}, (lambda e=e: (cache(*DISJ[1 - e]), cache(*DISJ[e], v=False))), **nul)
Vue('coffre', s3(-.2, -14.2, .4), s3(-.1, 0, 0), 42, {'t' + t: [o] for t, o in TCO.items()}, lambda: coffre_o(False, False), **nul)
for n, k in (('coffre_ouvert', True), ('coffre_vide', False)): Vue(n, s3(.9, -13.4, 1.3), s3(-.4, 0, -.1), 40, {'cle': CL2, 'dossier': DOS}, (lambda k=k: coffre_o(True, k)), **nul)
Vue('corrige', q3(.3, -6.4, 13.2), q3(.4, -.1, 0), 34, {'dossier': [(Q_.x - 3.3, Q_.y - 4.3, 0), (Q_.x + 3.3, Q_.y + 4.3, .2)]}, **nul)
q = Z['profs_off']; Vue('surpris', *q[:3], {}, lambda: (on(False)(), sorti(True), cache(*DPR, v=False)), *q[5:])
for i in range(4): Vue('rideaux' if i == 3 else f'rid{i}', (44, -12, 15), (165, -11.5, 13.5), 21, {}, (lambda i=i: rideaux(i)), sun=((-.1, .8, -.6), 0), expo=.45)

# le local de sport
NT = 14; ZT = (.36, .40, .69, 1.0)   # images du tour, et zone de l'ecran ou il se passe
spv = (y3(0, -9.9, 4.2), y3(.05, 2.5, 2.75), 24)
for n, k in (('sport', {}), ('sport_chat', dict(chat=True)), ('sport_yeux', dict(chat=True, lum=False, noir=True)), ('sport_tour', dict(chat=True)), ('sport_trou', dict(trou=True))): Vue(n, *spv, {'chat': CHATS[0]['tout']} if k.get('chat') else {'trou': [tuple(y3(TX - .95 * TS, 3.5, 0)), tuple(y3(TX + .95 * TS, 3.5, 3.6 * TS))]} if k else {}, (lambda k=k: local_sport(**k)), **nul)
for n in TAB: Vue('tableau_' + n, M_ + v((0, -21.8, .1)), M_ + v((0, 0, -.1)), 35, {'jouer': coin(130, 600, 810, 800), 'aide': coin(130, 812, 930, 922), 'parametres': coin(130, 936, 740, 1046), 'credits': coin(130, 1060, 560, 1170)} if n == 'menu' else {}, (lambda n=n: montre(n)), sun=((.36, .88, -.42), 2.6), expo=.35)
vues_salles()

# ================================================================ rendu
pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
for d in pr.devices: d.use = d.type == 'OPTIX'
sc.render.engine = 'CYCLES'; c = sc.cycles; c.device = 'GPU'; c.samples = 48 if BR else 160; c.use_denoising = True; c.sample_clamp_indirect = 4; c.max_bounces = 6; c.caustics_reflective = c.caustics_refractive = False
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080; sc.render.resolution_percentage = 33 if BR else 100; PC_ = sc.render.resolution_percentage; sc.render.image_settings.file_format = 'PNG'; sc.render.use_persistent_data = False
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; cam = sc.camera; cam.data.clip_start = .02; cam.data.clip_end = 3000; cam.data.sensor_width = 36
os.makedirs(OUT, exist_ok=True); fj = OUT + '/zones.json'; J = json.load(open(fj)) if os.path.exists(fj) else {}
CENTRE = {}
def coins(z):
    z = O[z] if isinstance(z, str) else z
    if isinstance(z, tuple): return [v(z)]
    return [z.matrix_world @ v(q) for q in z.bound_box]
def rend(nom, fichier=None):
    loc, cible, f, zones, avant, sun, expo, dof = Z[nom]; cam.rotation_mode = 'QUATERNION'; cam.location = loc; cam.rotation_quaternion = (v(cible) - v(loc)).to_track_quat('-Z', 'Y'); cam.data.lens = f; cam.data.dof.use_dof = bool(dof)
    if dof: cam.data.dof.focus_object = dof; cam.data.dof.aperture_fstop = 5.6 if nom != 'postit' else 8
    lune(*sun); sc.view_settings.exposure = expo
    ciel(nom in MATIN); ordi(False); qui(None); entre(False); cache(JP); on(False)(); sorti(False); suite0()
    if avant: avant()
    # n'afficher que ce qui est proche de la camera (plateaux separes)
    bpy.context.view_layer.update(); J[nom] = {}
    for k, zs in zones.items():
        P = [w2c(sc, cam, p) for z in zs for p in coins(z)]; P = [p for p in P if p.z > 0]
        x0, x1, y0, y1 = min(p.x for p in P), max(p.x for p in P), 1 - max(p.y for p in P), 1 - min(p.y for p in P); J[nom][k] = [round(max(0, x0), 4), round(max(0, y0), 4), round(min(1, x1), 4), round(min(1, y1), 4)]
    sc.render.resolution_percentage = 40 if nom[:3] in ('dir', 'rid') and nom[3:].isdigit() else PC_   # images d'animation
    sc.render.filepath = f'{OUT}/{fichier or nom}.png'; bpy.ops.render.render(write_still=True); print('VUE', nom, J[nom], flush=True)
for n in Z:
    if QUI and n not in QUI: continue
    if n == 'fleches':
        for i, ch in enumerate('\u2191\u2192\u2193\u2190'):
            for t in FLE: t.data.body = ch
            rend(n, f'fleches_{i}')
    elif n == 'cadenas':
        for ch in range(10):
            for t in MOL: t.data.body = str(ch)
            rend(n, f'cadenas_{ch}')
            if BR and ch: break
    elif n == 'meuble':   # la serrure a couleurs : une image par couleur
        for i in range(6): couleur(i); rend(n, f'meuble_{i}')
    elif n == 'sport_tour':   # le chat fait un tour sur lui-meme : seul le tour du chat est rendu
        r_ = sc.render; r_.use_border = True; r_.border_min_x, r_.border_max_x, r_.border_min_y, r_.border_max_y = ZT[0], ZT[2], 1 - ZT[3], 1 - ZT[1]
        for i in range(1, NT): cr = CR; CR = cr + 2 * math.pi * (1 - math.cos(math.pi * i / NT)) / 2; rend(n, f'tour_{i:02d}'); CR = cr
        r_.use_border = False
    else: rend(n)
if 'danse' in QUI or not QUI:   # "images=0-61" pour n'en faire qu'une partie
    im_ = next((a[7:].split('-') for a in ARG if a.startswith('images=')), (0, FINDANSE - 1)); GARDE = {*SPORT, *GRAV, MURP, MURT, *SPL, *DISCO, *[o for c in CHATS for o in (*c['tout'], c['racine'], c['tete'])], cam}; cache(*[o for o in O if o not in GARDE]); sc.render.resolution_percentage = 34; c.samples = 24 if BR else 56; sc.view_settings.exposure = .25; sc.render.use_persistent_data = True
    for f in range(int(im_[0]), int(im_[1]) + 1):
        if not BR or f % 9 == 0: danse(f); sc.render.filepath = f'{OUT}/danse_{f:03d}.png'; bpy.ops.render.render(write_still=True); print('DANSE', f, flush=True)
json.dump(J, open(fj, 'w'), indent=1)
