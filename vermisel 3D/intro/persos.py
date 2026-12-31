"""Personnages detoures et decors au coucher du soleil pour l'introduction.
blender -b --disable-autoexec "../Classe/salle de classe.blend" -P persos.py -- SORTIE jour | dir | chat | camion      (un appel pour chacun)"""
import sys, os, math, time
A = sys.argv[sys.argv.index('--') + 1:]; OUTP, QUOI = A[0], A[1]; ICI_ = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(sys.argv[sys.argv.index('-P') + 1]))), 'rendu'); n0 = float(A[2]) if len(A) > 2 else 1
src = open(ICI_ + '/rendu.py', encoding='utf8').read(); k = "MATIN = ('aube',"; assert src.count(k) == 1; src = src.replace(k, "MATIN = ('cour', 'rue', 'fenetre', 'aube',")
sys.argv = sys.argv[:sys.argv.index('--') + 1] + [OUTP, 'cour,rue,fenetre' if QUOI == 'jour' else 'rien']; __file__ = ICI_ + '/rendu.py'; exec(compile(src, __file__, 'exec'))
if QUOI != 'jour':
    r = sc.render; r.film_transparent = True; r.image_settings.color_mode = 'RGBA'; r.resolution_x, r.resolution_y = 1100, 1080; r.resolution_percentage = int(100 * n0); r.use_persistent_data = True; c = sc.cycles; c.samples = 72; sc.view_settings.exposure = .3
    ciel(False); bg.inputs[1].default_value = .25; av = set(O); cam.data.dof.use_dof = False
    def vise(p, q, f): cam.location = p; cam.rotation_mode = 'QUATERNION'; cam.rotation_quaternion = (v(q) - v(p)).to_track_quat('-Z', 'Y'); cam.data.lens = f
    def tir(n): sc.render.filepath = f'{OUTP}/{n}.png'; bpy.ops.render.render(write_still=True); print('PERSO', n, flush=True)
    if QUOI == 'dir':
        X = v((9000, 0, 0)); P = directeur(X, 10, 0, 0, True); e = P[0].parent; L = [lampe('ip1', 'AREA', X + v((9, 9, 13)), 1500, (1, 1, 1), X + v((0, 0, 7)), 3), lampe('ip2', 'AREA', X + v((-8, -7, 12)), 2200, (1, 1, 1), X + v((0, 0, 8)), 4), lampe('ip3', 'AREA', X + v((10, -8, 3)), 120, (1, 1, 1), X + v((0, 0, 6)), 5)]
        cache(*[o for o in av if o is not cam])
        for i in range(36): e.rotation_euler[2] = -.55 + .85 * i / 35; vise(X + v((15, 0, 8.4)), X + v((0, 0, 7.55)), 58); tir(f'dir_{i:02d}')
        e.rotation_euler[2] = .15; vise(X + v((24, 0, 5)), X + v((0, 0, 4.8)), 50); tir('dir_pied')
    if QUOI == 'chat':
        K = CHATS[0]; L = [lampe('ip1', 'AREA', y3(-4, -6, 6), 900, (1, 1, 1), y3(0, -1, 1.5), 2.5), lampe('ip2', 'AREA', y3(4.5, 2.5, 5), 1500, (1, 1, 1), y3(0, -1, 1.6), 3), lampe('ip3', 'AREA', y3(3, -7, 1), 60, (1, 1, 1), y3(0, -1, 1.6), 4)]
        cache(*[o for o in av if o is not cam]); cache(*K['tout'], v=False)
        for o, p in zip(K['yeux'] + K['pup'], 'yypp'): o.scale = [(.100, .036, .056), (.015, .014, .046)][p == 'p']; o.data.materials[0] = noirp if p == 'p' else OEIL
        for i in range(36): place(K, CX, CY, 0, -.9 + 1.25 * i / 35, CS, tete=(0, 0, .25 * math.sin(i / 35 * math.pi))); vise(y3(.1, -8.4, 2.6), y3(.1, -1, 1.75), 44); tir(f'chat_{i:02d}')
    if QUOI == 'camion':
        L = [lampe('ip1', 'AREA', R_ + v((-20, -20, 22)), 9000, (1, 1, 1), R_ + v((-6, 8, 5)), 8)]; cache(*[o for o in av if o is not cam]); cache(*CAMI, v=False); vise(R_ + v((-6, -33, 6.5)), R_ + v((-7, 20, 7.5)), 26); r.resolution_x = 1920; tir('camion')
