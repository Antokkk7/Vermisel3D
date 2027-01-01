"""Etalonnage des rendus, images 2D, GIF et sons.  python images.py RENDUS JEU"""
import sys, os, re, json, math, random, wave
import numpy as np
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
R, JEU = sys.argv[1], sys.argv[2]; ICI = os.path.dirname(os.path.abspath(__file__)); W, H = 1920, 1080; SEUL = sys.argv[3:] 
SC, OB, SO = (JEU + '/' + d for d in ('Scenes', 'Objects', 'Sounds')); [os.makedirs(d, exist_ok=True) for d in (SC, OB, SO)]
rng = np.random.default_rng(7); random.seed(7)
F = lambda n, t: ImageFont.truetype(f'C:/Windows/Fonts/{n}.ttf', t)
yy, xx = np.mgrid[0:H, 0:W]; VIG = 1 - .42 * np.clip(((xx / W - .5) ** 2 + (yy / H - .5) ** 2) * 2, 0, 1) ** 1.2
def etalonne(im, bloom=.35, grain=2.2, sat=1.12):
    a = np.asarray(im.convert('RGB'), np.float32); l = a.max(2, keepdims=True); h = Image.fromarray((a * np.clip((l - 185) / 70, 0, 1)).astype('uint8'))
    g = sum(np.asarray(h.filter(ImageFilter.GaussianBlur(r)), np.float32) for r in (8, 28, 70)); a = 255 - (255 - a) * (255 - np.clip(g * bloom, 0, 255)) / 255
    m = a.mean(2, keepdims=True); a = (m + (a - m) * sat) * VIG[..., None]; a += rng.normal(0, grain, (H, W, 1)); return Image.fromarray(np.clip(a, 0, 255).astype('uint8'))
src = lambda n: Image.open(f'{R}/{n}.png').convert('RGB').resize((W, H), Image.LANCZOS)
def sauve(im, n): im.convert('RGB').save(f'{SC}/{n}.jpg', quality=91, subsampling=0)

# ---------------------------------------------------------------- vues 3D
VUES = 'bureau palier salle porte horaires postit telephone fenetre couloir profs_off profs_on cafe_off cafe_on prise_off prise_on cour cour_vide gants gants_vide cloture cartable cartable_vide digicode tasse rue pc pc_on carton carton_vide frigo frigo_vide casier casier_vide banquette directeur porte_dir profs_off_o profs_on_o cafe_off_o cafe_on_o banquette_o pendule pendule_vide cloture_vide cloture_e cloture_vide_e signal pompiers liege note_morse note_ratio note_rappel plan local_porte local local_vide coffre coffre_ouvert coffre_vide corrige surpris rideaux frigo_c frigo_vide_c sport sport_chat sport_trou hall_rdc ascenseur etage lecteur aile cdi catalogue reserve reserve_ouverte reserve_vide chimie periodique armoire armoire_ouverte armoire_vide arts nature cercle toile toile_code cantine soupe livraison livreur'.split()
def vue(n): sauve(etalonne(src(n)), n)
def vues():
    with Pool(4) as q: q.map(vue, [n for n in VUES if os.path.exists(f'{R}/{n}.png')])
    if not os.path.exists(f'{R}/rue.png'): return
    f = etalonne(src('rue'), grain=0).filter(ImageFilter.GaussianBlur(9)).point(lambda v: int(v * .45)); d = ImageDraw.Draw(f); d.text((W / 2, 400), 'FIN', font=F('impact', 230), fill=(244, 236, 210), anchor='mm'); sauve(f, 'fin')
# ---------------------------------------------------------------- cadenas : fond + 4 molettes de 10 images
def gif(nom, imgs, ms, couleurs=64, boucle=True):
    n = len(imgs); w, h = imgs[0].size; mos = Image.new('RGB', (w, h * n)); [mos.paste(i, (0, h * k)) for k, i in enumerate(imgs)]
    a = np.asarray(mos).reshape(-1, 3); v = a[(a.max(1).astype(int) - a.min(1)) > 95]   # les petites couleurs vives comptent autant que le decor
    if len(v) > 50: v = np.resize(rng.permutation(v), (len(a) // 3 // w * w, 3)).reshape(-1, w, 3); mos = Image.fromarray(np.vstack([np.asarray(mos), v]))
    pal = mos.quantize(couleurs, method=Image.MEDIANCUT, kmeans=1); fr = [i.convert('RGB').quantize(palette=pal, dither=Image.Dither.FLOYDSTEINBERG if couleurs > 32 else Image.Dither.NONE) for i in imgs]
    fr[0].save(f'{SC}/{nom}.gif', save_all=True, append_images=fr[1:], duration=ms, disposal=1, optimize=False, **({'loop': 0} if boucle else {}))
def cadenas():
    Z = json.load(open(R + '/zones.json'))['cadenas']; ims = [etalonne(src(f'cadenas_{c}'), grain=0) for c in range(10)]; sauve(ims[0], 'cadenas'); z = {}
    for i in range(4):
        x0, y0, x1, y1 = Z[f'm{i}']; b = (round(x0 * W), round(y0 * H), round(x1 * W), round(y1 * H)); z[f'g{i}'] = [b[0] / W, b[1] / H, b[2] / W, b[3] / H]; gif(f'molette{i + 1}', [m.crop(b) for m in ims], 200, 128)
    json.dump(z, open(R + '/zones2.json', 'w'))
# ---------------------------------------------------------------- interieur du sac d'eleve (montages d'origine detoures)
def tissu(c):
    n = np.zeros((H, W))
    for k, p in ((9, 1.), (20, .6), (60, .35)): n += p * np.asarray(Image.fromarray(rng.random((H // (H // k) + 2, W // (H // k) + 2)).astype('float32')).resize((W, H), Image.BICUBIC))
    tr = ((np.sin(xx * 1.15) + np.sin(yy * 1.15)) * .5 * .07 + rng.normal(0, .035, (H, W))); r = np.hypot((xx - W / 2) / W, (yy - H / 2) / H); l = (.50 + .13 * (n - n.mean()) + tr * 1.5 + .05 * np.sin(xx / 37 + 5 * n)) * np.clip(1.75 - 2.1 * r, .12, 2)
    return Image.fromarray(np.clip(np.array(c)[None, None] * l[..., None] * 2, 0, 255).astype('uint8'))
def sac():
    f = tissu((30, 40, 74)); d = ImageDraw.Draw(f); P = [(W / 2 + 905 * math.copysign(abs(math.cos(t)) ** .35, math.cos(t)), H / 2 + 500 * math.copysign(abs(math.sin(t)) ** .35, math.sin(t))) for t in np.linspace(0, 2 * math.pi, 900)]
    m = Image.new('L', (W, H), 255); ImageDraw.Draw(m).polygon(P, fill=0); bord = tissu((12, 17, 40)); f.paste(bord, (0, 0), m); om = m.filter(ImageFilter.GaussianBlur(45)); f = Image.composite(Image.new('RGB', (W, H)), f, ImageChops.multiply(om, ImageChops.invert(m)).point(lambda v: int(v * .9)))
    d = ImageDraw.Draw(f); d.line(P + P[:2], fill=(18, 18, 22), width=26); acc = 0; q = P[0]
    for p in P[1:]:
        acc += math.dist(p, q); q = p
        if acc > 11: acc = 0; a = math.atan2(p[1] - H / 2, p[0] - W / 2); d.ellipse((p[0] - 4, p[1] - 4, p[0] + 4, p[1] + 4), fill=(176, 160, 110))
    CON = [(274, 360), (285, 342), (300, 340), (695, 340), (709, 352), (711, 551), (711, 572), (731, 697), (729, 729), (714, 741), (281, 741), (259, 726), (253, 704), (275, 572), (275, 551)]
    PHO = [(600, 288), (987, 287), (940, 564), (690, 571), (595, 339)]; CAH = [(1389, 578), (1690, 560), (1594, 974), (1097, 974)]; LU = [(1132, 616), (1150, 624), (1161, 620), (1335, 667), (1387, 578), (1260, 760), (1178, 860), (1101, 839), (1096, 829), (1075, 827)]
    LU = [(1132, 616), (1150, 624), (1161, 620), (1325, 664), (1178, 860), (1101, 839), (1096, 829), (1075, 827)]
    PHOV = [(600, 288), (987, 287), (940, 564), (709, 571), (709, 352), (695, 340), (596, 340)]
    def piece(im, poly, ech, pos, rot=0, cle=None):
        x0, y0, x1, y1 = min(p[0] for p in poly), min(p[1] for p in poly), max(p[0] for p in poly), max(p[1] for p in poly); c = im.crop((x0, y0, x1, y1)).convert('RGB'); k = Image.new('L', ((x1 - x0) * 4, (y1 - y0) * 4)); ImageDraw.Draw(k).polygon([((a - x0) * 4, (b - y0) * 4) for a, b in poly], fill=255); k = k.resize(c.size, Image.LANCZOS)
        if cle: a = np.asarray(c, int); k = Image.fromarray(((a[..., 0] * 1.05 >= a[..., 2]) * 255).astype('uint8')).filter(ImageFilter.MedianFilter(3))
        c.putalpha(k); c = c.resize((round(c.width * ech), round(c.height * ech)), Image.LANCZOS).rotate(rot, Image.BICUBIC, expand=True); return c, pos
    z = {}
    for lu in (1, 0):
        for cr in (0, 1):
            im = Image.open(f"{ICI}/../originaux/Scenes/intérieur sac {'avec' if lu else 'sans'} LU et pokemon{' crash' if cr else ''}.png").convert('RGB'); ph = im.copy(); d = ImageDraw.Draw(ph); d.polygon([(712, 527), (945, 521), (938, 562), (712, 569)], fill=(246, 244, 238)); d.text((735, 524), 'c h', font=F('segoeprb', 30), fill=(20, 24, 60)); d.text((868, 530), '1 / 2', font=F('segoeprb', 20), fill=(170, 30, 30)); g = f.copy()
            L = [('photo', piece(ph, PHOV, 1.36, (200 + round((596 - 253) * 1.36), 209 - round((340 - 287) * 1.36)))), ('console', piece(im, CON, 1.36, (200, 209))), ('marteaux', piece(im, [(1320, 295), (1515, 295), (1515, 415), (1320, 415)], 1.25, (1330, 180), 0, 1))] + ([('lu', piece(im, LU, 1.22, (960, 640), 4))] if lu else []) + [('cahier', piece(im, CAH, 1.12, (1080, 440), 2))]
            for n, (o, p) in L:
                s = Image.new('L', (W, H)); s.paste(o.getchannel('A'), (p[0] + 14, p[1] + 20)); s = s.filter(ImageFilter.GaussianBlur(16)).point(lambda v: int(v * .75)); g = Image.composite(Image.new('RGB', (W, H), (2, 3, 10)), g, s); b = Image.new('RGB', o.size); b.paste(o.convert('RGB')); g.paste(b.point(lambda v: int(v * .92)), p, o); z[n] = [p[0] / W, p[1] / H, (p[0] + o.width) / W, (p[1] + o.height) / H]
            sauve(etalonne(g, .08), f"sac_{'lu' if lu else 'vide'}_{'crash' if cr else 'ok'}")
    # la page du cahier
    p = Image.new('RGB', (W, H), (238, 234, 220)); d = ImageDraw.Draw(p)
    for y in range(-20, H, 27): d.line((0, y, W, y), fill=(200, 206, 224) if (y + 20) % 108 else (150, 140, 190), width=2)
    for x in range(330, W, 108): d.line((x, 0, x, H), fill=(214, 206, 224), width=1)
    d.line((320, 0, 320, H), fill=(214, 90, 100), width=3); e = (28, 40, 120); ro = (190, 30, 40)
    d.text((430, 52), 'TECHNO : le code secret des ordinateurs', font=F('segoeprb', 50), fill=ro); d.line((430, 138, 1500, 132), fill=ro, width=4)
    for t, y, f_, c in (('Pour une machine, chaque lettre est un nombre', 165, 40, e), ('écrit en hexadécimal (2 chiffres par lettre) :', 220, 40, e), ('a = 61      b = 62      c = . .      d = 64', 330, 56, e), ('e = . .      f = 66      g = . .      h = . .', 430, 56, e), ('Exemple :  « bad »  ->  62 61 64', 580, 46, (30, 110, 60)), ('Exercice : complète le tableau.', 690, 40, e), ('(on suit simplement l\'ordre de l\'alphabet)', 745, 34, (100, 100, 120)), ('Toujours en minuscules !!', 850, 44, ro)): d.text((430, y), t, font=F('segoepr', f_), fill=c)
    d.text((1300, 880), 'pas fait...', font=F('segoeprb', 38), fill=ro); d.arc((1230, 850, 1560, 970), 0, 350, fill=ro, width=4)
    a = np.asarray(p, float) * (1 - .22 * np.clip((xx / W - .12) * -9 + 1, 0, 1))[..., None] * np.array([1, .95, .84]); sauve(etalonne(Image.fromarray(np.clip(a * .86, 0, 255).astype('uint8')).rotate(1.2, Image.BICUBIC, fillcolor=(60, 52, 42)), .02), 'cahier'); json.dump(z, open(R + '/zones3.json', 'w'))
# ---------------------------------------------------------------- le marcheur
def marcheur(im, x, sol, t, phase, sens=1, c=(4, 5, 9), reflet=0):
    """silhouette articulee : x, sol en px, t = taille, phase 0..1"""
    K = 3; b = Image.new('L', (int(t * 1.2) * K, int(t * 1.1) * K)); d = ImageDraw.Draw(b); ox, oy, u = b.width / 2, t * 1.05 * K, t * K; P = 2 * math.pi * phase
    bob = .012 * math.cos(2 * P); hx, hy = ox, oy - (.50 + bob) * u; ex, ey = hx + .035 * u, hy - .30 * u
    def os_(a, b_, r1, r2): 
        for i in range(25): q = i / 24; r = (r1 + (r2 - r1) * q) * u; X, Y = a[0] + (b_[0] - a[0]) * q, a[1] + (b_[1] - a[1]) * q; d.ellipse((X - r, Y - r, X + r, Y + r), fill=255)
    for s in (0, math.pi):
        an = .46 * math.sin(P + s); fl = .10 + .62 * max(0, math.cos(P + s)) ; kn = (hx + math.sin(an) * .25 * u, hy + math.cos(an) * .25 * u); ch = an - fl; pi_ = (kn[0] + math.sin(ch) * .235 * u, min(kn[1] + math.cos(ch) * .235 * u, oy - .025 * u)); os_((hx, hy), kn, .062, .046); os_(kn, pi_, .044, .028); os_(pi_, (pi_[0] + .085 * u, pi_[1] + .012 * u), .026, .018)
        ab = -.42 * math.sin(P + s); co = (ex + math.sin(ab) * .16 * u, ey + .02 * u + math.cos(ab) * .16 * u); av = ab + .45; os_((ex, ey + .02 * u), co, .036, .030); os_(co, (co[0] + math.sin(av) * .15 * u, co[1] + math.cos(av) * .15 * u), .029, .022)
    os_((hx, hy), (ex, ey), .072, .078); os_((ex, ey), (ex + .02 * u, ey - .08 * u), .034, .032); d.ellipse((ex - .035 * u, ey - .195 * u, ex + .085 * u, ey - .055 * u), fill=255); os_((ex + .0 * u, ey - .15 * u), (ex - .02 * u, ey - .11 * u), .05, .045); os_((ex - .10 * u, ey + .03 * u), (ex - .105 * u, ey + .17 * u), .055, .06)
    b = b.resize((b.width // K, b.height // K), Image.LANCZOS); b = b if sens > 0 else b.transpose(Image.FLIP_LEFT_RIGHT); p = (round(x - b.width / 2), round(sol - t * 1.05)); im = im.copy()
    if reflet: r = b.transpose(Image.FLIP_TOP_BOTTOM).filter(ImageFilter.GaussianBlur(3)).point(lambda v: int(v * reflet)); im.paste(Image.new('RGB', b.size, c), (p[0], round(sol - t * .05)), r)
    im.paste(Image.new('RGB', b.size, c), p, b); return im
LG = (768, 432)   # le moteur decode les GIF lentement : au-dela, le jeu se fige trop longtemps
def marcheurs(l, n):
    h = l * 9 // 16; V = {0: .25, 1: .65, n - 3: .7, n - 2: .3, n - 1: 0}   # le moteur ne sait faire que des fondus blancs
    return l / 960, (lambda s: etalonne(src(s), grain=0).resize((l, h), Image.LANCZOS)), (lambda L: [i.point(lambda v, c=V.get(k, 1): int(v * c)) for k, i in enumerate(L)])
def marche_cour(l=LG[0], n=14):
    k, E, noir = marcheurs(l, n); f = E('cour'); gif('marche_cour', noir([marcheur(f, (1010 - i * 620 / (n - 1)) * k, (560 - i * 8) * k, (430 - i * 15) * k, i / 6, -1) for i in range(n)]), 120, 128)
def marches(l=LG[0], n=14):
    k, E, noir = marcheurs(l, n)
    f = E('passage'); gif('marche_couloir', noir([marcheur(f, (-90 + i * 1140 / (n - 1)) * k, 505 * k, 400 * k, i / 6, 1, reflet=.35) for i in range(n)]), 120, 128)
    marche_cour(l, n)
    f = E('rue'); gif('marche_rue', noir([marcheur(f, (490 + i * 360 / (n - 1)) * k, 466 * k, 118 * k, i / 6, 1, reflet=.3) for i in range(n)]), 130, 128)
# ---------------------------------------------------------------- les deux "mauvaises idees"
def eclair(d, a, b, n, w, c):
    P = [a] + [(a[0] + (b[0] - a[0]) * i / n + random.gauss(0, 26), a[1] + (b[1] - a[1]) * i / n + random.gauss(0, 26)) for i in range(1, n)] + [b]; d.line(P, fill=c, width=w, joint='curve')
def decharge(f, cx, cy, n=8):
    """des arcs electriques qui bougent sur une image de plus en plus sombre.  Epilepsie : jamais de negatif, d'ecran blanc ni de clignotement"""
    k = f.width / 960; h = Image.new('L', f.size); ImageDraw.Draw(h).ellipse((cx - 300 * k, cy - 260 * k, cx + 300 * k, cy + 260 * k), fill=150); h = h.filter(ImageFilter.GaussianBlur(90 * k)); L = [f]
    for i in range(n):
        q = min(1, (i + 1) / 4); b = f.point(lambda v: int(v * (1 - .55 * q))); g = Image.new('RGB', f.size); g.paste((20, 40, 96), (0, 0), h.point(lambda v: int(v * q))); a_ = Image.new('RGB', f.size); d = ImageDraw.Draw(a_)
        for m in range(5): a = m * 1.257 + i * .21; eclair(d, (cx, cy), (cx + math.cos(a) * random.uniform(190, 420) * k, cy + math.sin(a) * random.uniform(120, 300) * k), 9, max(2, round(3 * k)), (96, 140, 215))
        L.append(ImageChops.screen(b, ImageChops.screen(g, ImageChops.screen(a_.filter(ImageFilter.GaussianBlur(5 * k)), a_))))
    return L + [L[-1].point(lambda v: int(v * .55)), L[-1].point(lambda v: int(v * .25))]
MS_DECH = [350] + [130] * 8 + [140, 140, 900]   # 12 images : NDECH dans construire.py
def electrocution():
    s = (960, 540); f = etalonne(src('prise_off'), grain=0).resize(s, Image.LANCZOS); z = json.load(open(R + '/zones.json'))['prise_on']['prise']; fr = decharge(f, (z[0] + z[2]) / 2 * 960, (z[1] + z[3]) / 2 * 540)
    noir = Image.new('RGB', s, (6, 6, 9)); d = ImageDraw.Draw(noir); d.text((480, 240), 'Bzzzt...', font=F('segoeprb', 92), fill=(150, 190, 255), anchor='mm'); fr.append(noir); sauve(noir.resize((W, H), Image.LANCZOS), 'mort_prise'); gif('electrocution', [i.resize(LG, Image.LANCZOS) for i in fr], MS_DECH, 128)
def morts():
    electrocution(); s = (960, 540)
    c = etalonne(src('chute'), grain=0); fr = [etalonne(src('fenetre'), grain=0).resize(s, Image.LANCZOS)]
    for i in range(7): e = 1.45 + i * i * .12; g = c.resize((round(960 * e), round(540 * e)), Image.BILINEAR).rotate(i * 7, Image.BILINEAR); x, y = (g.width - 960) // 2, (g.height - 540) // 2; g = g.crop((x, y, x + 960, y + 540)); fr.append(Image.blend(g, g.filter(ImageFilter.BoxBlur(2 + i * 2)), .6))
    noir = Image.new('RGB', s, (6, 6, 9)); d = ImageDraw.Draw(noir); d.text((480, 240), 'SPLATCH', font=F('impact', 110), fill=(150, 20, 24), anchor='mm'); fr.append(noir); sauve(noir.resize((W, H), Image.LANCZOS), 'mort_chute'); gif('chute', [i.resize(LG, Image.LANCZOS) for i in fr], [350] + [100] * 7 + [900], 128)
# ---------------------------------------------------------------- les fins de la version longue : nuit au college, directeur
def paupieres(im, o):
    """o = 1 yeux ouverts, 0 yeux fermes"""
    w, h = im.size; m = Image.new('L', (w, h), 0); a = h * .62 * o
    if o > 0: ImageDraw.Draw(m).ellipse((-w * .25, h / 2 - a, w * 1.25, h / 2 + a), fill=255); m = m.filter(ImageFilter.GaussianBlur(14)) if o < 1 else Image.new('L', (w, h), 255)
    return Image.composite(im, Image.new('RGB', (w, h), (4, 3, 5)), m)
def titre(fond, grand, petit, c, n, coul=(244, 236, 210)):
    f = fond.filter(ImageFilter.GaussianBlur(9)).point(lambda v: int(v * c)); d = ImageDraw.Draw(f); d.text((W / 2, 370), grand, font=F('impact', 230 if len(grand) < 6 else 170), fill=coul, anchor='mm'); d.text((W / 2, 560), petit, font=F('segoeprb', 64), fill=(226, 222, 212), anchor='mm'); sauve(f, n)
def horloge(im, t, c=(255, 214, 140)):
    im = im.copy(); d = ImageDraw.Draw(im); d.text((im.width / 2, im.height * .5), t, font=F('consolab', im.height // 5), fill=c, anchor='mm', stroke_width=3, stroke_fill=(10, 8, 6)); return im
def directeur_vient(): E = lambda s: etalonne(src(s), grain=0).resize(LG, Image.LANCZOS); gif('directeur_vient', [E('couloir')] + [E(f'dir{i}') for i in range(7)], [900] + [330] * 7, 128)
def fins():
    E = lambda s: etalonne(src(s), grain=0); P = lambda i: i.resize(LG, Image.LANCZOS)
    pl = E('plafond_profs').point(lambda v: min(255, int(v * 1.25))); ba, jo, sa, ma, au = E('banquette'), E('banquette_jour'), E('salle'), E('salle_matin'), E('aube')
    gif('dodo', [paupieres(P(pl), o) for o in (1, 1, .55, .9, .35, .6, .12, 0)], [700, 500, 260, 420, 300, 420, 500, 1100], 96)
    gif('nuit_blanche', [horloge(paupieres(P(pl), o), t) for t, o in (('23:58', 1), ('00:47', 1), ('01:36', .5), ('01:37', 1), ('02:58', 1), ('04:12', .6), ('04:13', 1), ('05:31', 1), ('06:45', 1))], [700] * 8 + [1300], 96)
    titre(jo, 'MAUVAISE FIN', 'Endormi au collège', .5, 'fin_dodo', (214, 70, 60)); titre(E('banquette_jour_o'), 'MAUVAISE FIN', 'Endormi au collège', .5, 'fin_dodo_o', (214, 70, 60)); titre(pl, 'MAUVAISE FIN', 'Une nuit blanche au collège', .8, 'fin_cafe', (214, 70, 60)); titre(au, 'FIN', '06h45 : ramené par le directeur', .62, 'fin_directeur'); titre(ma, 'FIN', '06h45 : sauvé par un message', .62, 'fin_message')
    directeur_vient()
    fr = []
    for i, t in enumerate(('23:55', '01:10', '02:30', '03:50', '05:05', '06:00', '06:30', '06:45')): q = max(0, (i - 3) / 4); fr.append(horloge(P(Image.blend(sa_on(E), ma, q)), t))
    gif('attente', fr, [700] * 7 + [1300], 128)
    electrocution_pc()
def electrocution_pc():
    f = etalonne(src('pc'), grain=0).resize(LG, Image.LANCZOS); gif('electrocution_pc', decharge(f, .55 * LG[0], .74 * LG[1]) + [Image.open(f'{SC}/mort_prise.jpg').convert('RGB').resize(LG, Image.LANCZOS)], MS_DECH, 128)
def sa_on(E):   # la salle de nuit, avec l'ordinateur allume
    return E('salle_matin').point(lambda v: int(v * .28)) if not os.path.exists(f'{R}/salle_nuit.png') else E('salle_nuit')
def courrier():
    im = Image.new('RGB', (W, H), (226, 231, 238)); d = ImageDraw.Draw(im); d.rectangle((0, 0, W, 92), fill=(36, 92, 150)); d.text((48, 46), 'Messagerie du collège', font=F('arialbd', 46), fill='white', anchor='lm'); d.text((W - 48, 46), 'vendredi 23:52', font=F('arial', 38), fill=(214, 228, 244), anchor='rm')
    d.rectangle((0, 92, 400, H), fill=(206, 214, 226))
    for i, t in enumerate(('Boîte de réception', 'Envoyés', 'Brouillons', 'Corbeille')): d.text((48, 160 + i * 74), t, font=F('arialbd' if i == 0 else 'arial', 36), fill=(50, 66, 92), anchor='lm')
    d.rounded_rectangle((440, 132, W - 40, 830), 16, fill='white'); g = (120, 130, 146); n = (30, 38, 54)
    for y, a, b in ((180, 'À :', 'M. le Directeur'), (250, 'Objet :', 'ENFERMÉ AU COLLÈGE !!!')): d.text((480, y), a, font=F('arial', 38), fill=g, anchor='lm'); d.text((640, y), b, font=F('arialbd', 38), fill=n, anchor='lm'); d.line((470, y + 36, W - 70, y + 36), fill=(218, 224, 232), width=3)
    for i, t in enumerate(('Bonjour Monsieur,', '', "Je me suis endormi en classe et tout le monde est parti.", "Je suis enfermé dans le collège, salle B212, au 2nd étage.", "Mon téléphone n'a plus de batterie. Venez vite, s'il vous plaît !", '', "PS : désolé pour l'ordinateur, je l'ai un peu bricolé.")): d.text((480, 340 + i * 64), t, font=F('arial', 42), fill=n, anchor='lm')
    d.rounded_rectangle((1380, 870, 1860, 1000), 20, fill=(40, 140, 80)); d.text((1620, 935), 'ENVOYER', font=F('arialbd', 60), fill='white', anchor='mm'); a = np.asarray(im, np.float32) * .86; a[::3] *= .95; sauve(etalonne(Image.fromarray(a.astype('uint8')), .02, 1), 'courrier')
def horloges(n=60):
    """image invisible qui fait un tour en 40 s (39,6 s + le temps de recharger la scene) : c'est l'horloge du jeu (voir construire.py)"""
    im = [Image.new('P', (8, 8), 0) for _ in range(n)]
    for i, x in enumerate(im): x.putpalette([0, 0, 0, 1, 1, 1] + [0] * 762); x.putpixel((i % 8, i // 8), 1)
    im[0].save(f'{SC}/horloge.gif', save_all=True, append_images=im[1:], duration=39600 // n, loop=0, disposal=2, transparency=0, optimize=False)
def menus():
    for n in ('menu', 'aide', 'credits', 'parametres'): sauve(etalonne(src('tableau_' + n)), n)
    os.makedirs(JEU + '/UI', exist_ok=True); etalonne(src('tableau_charge'), grain=0).save(JEU + '/UI/TitleLoading.png', optimize=True)
def fleche():
    sauve(Image.new('RGB', (W, H), (0, 0, 0)), 'noir')
    n = 512; b = Image.new('L', (n * 2, n * 2)); ImageDraw.Draw(b).line([(780, 250), (780, 560), (330, 560)], fill=255, width=96, joint='curve'); d = ImageDraw.Draw(b); d.ellipse((732, 202, 828, 298), fill=255); d.polygon([(130, 560), (420, 370), (420, 750)], fill=255); b = b.resize((n, n), Image.LANCZOS); o = Image.new('RGBA', (n, n)); s = b.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(7))
    o.paste((0, 0, 0, 255), (0, 0), s); o.putalpha(s.point(lambda v: int(v * .75))); w = Image.new('RGBA', (n, n), (244, 240, 226, 255)); w.putalpha(b); o.alpha_composite(w); o.save(OB + '/Retour.png', optimize=True)
# ---------------------------------------------------------------- sons
def wav(n, a, v=.5):
    a = a / max(1e-9, np.abs(a).max()) * v; w = wave.open(f'{SO}/{n}.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(22050); w.writeframes((a * 32767).astype('<i2').tobytes()); w.close()
def sons():
    sr = 22050; T = lambda s: np.arange(int(sr * s)) / sr
    def bruit(n, a, b): f = np.fft.rfft(rng.normal(0, 1, n)); q = np.fft.rfftfreq(n, 1 / sr); f[(q < a) | (q > b)] = 0; return np.fft.irfft(f / np.sqrt(np.maximum(q, 20)), n)
    t = T(24); per = lambda k: np.sin(2 * np.pi * k * t / 24); vent = bruit(len(t), 60, 420); vent /= vent.std(); wav('nuit', vent * (.55 + .3 * per(2) + .15 * per(5)) + .22 * np.sin(2 * np.pi * 100 * t) * (1 + .3 * per(3)) + .3 * np.sin(2 * np.pi * 55 * t), .30)
    hum = bruit(len(t), 80, 260); hum /= hum.std(); wav('neons', .30 * hum + sum(np.sin(2 * np.pi * f * t) / k for k, f in ((1.2, 100), (3, 200), (6, 400), (9, 600))) * (1 + .12 * per(7)), .16)
    t = T(.09); wav('molette', np.sin(2 * np.pi * 2300 * t) * np.exp(-t * 90) + bruit(len(t), 1500, 8000) * 60 * np.exp(-t * 140), .5)
    t = T(.55); wav('cadenas', sum(np.where(t > d, np.exp(-(t - d) * 38) * (np.sin(2 * np.pi * 1700 * t) + .6 * np.sin(2 * np.pi * 3100 * t)), 0) for d in (.02, .16)), .6)
    t = T(1.3); wav('bzzt', np.sign(np.sin(2 * np.pi * 100 * t)) * (rng.random(len(t)) * .6 + .4) * (np.sin(2 * np.pi * 9 * t) > -.55) * np.exp(-t * .9), .45)
    t = T(1.1); pas = np.zeros(len(t))
    for d in (0, .52): k = int(d * sr); m = np.arange(len(t) - k) / sr; pas[k:] += np.sin(2 * np.pi * 85 * m) * np.exp(-m * 38) + bruit(len(m), 200, 1800) * 14 * np.exp(-m * 55)
    wav('pas', pas, .5)
# ---------------------------------------------------------------- les autres fins : cadenas a fleches, disjoncteurs, morse, rideaux
def roues(nom, prefixe, bords, ims, ms):
    z = {}
    for i, (x0, y0, x1, y1) in enumerate(bords): b = (round(x0 * W), round(y0 * H), round(x1 * W), round(y1 * H)); z[f'g{i}'] = [b[0] / W, b[1] / H, b[2] / W, b[3] / H]; gif(f'{prefixe}{i + 1}', [m.crop(b) for m in ims], ms, 128)
    return z
def boutons(im, i):
    """les neuf signaux du SOS : i deja envoyes ; deux boutons"""
    a = im.convert('RGBA'); o = Image.new('RGBA', a.size); d = ImageDraw.Draw(o); d.rounded_rectangle((520, 60, 1400, 170), 30, fill=(6, 9, 18, 190), outline=(150, 160, 185, 150), width=3)
    for k in range(9):
        x = 610 + k * 78 + k // 3 * 38
        if k < i: [d.ellipse((x - r, 115 - r, x + r, 115 + r), fill=(255, 214, 110, q)) for r, q in ((40, 40), (32, 80), (23, 255))]
        else: d.ellipse((x - 23, 92, x + 23, 138), outline=(150, 160, 185, 220), width=5)
    for x0, x1, t, l in ((*BOUT['court'], 'COURT', 26), (*BOUT['long'], 'LONG', 130)): c = (x0 + x1) / 2; d.rounded_rectangle((x0, 840, x1, 1020), 30, fill=(28, 34, 52, 235), outline=(255, 214, 110, 255), width=6); d.rounded_rectangle((c - l / 2, 872, c + l / 2, 898), 13, fill=(255, 214, 110, 255)); d.text((c, 962), t, font=F('arialbd', 62), fill=(244, 238, 222, 255), anchor='mm')
    a.alpha_composite(o); return a.convert('RGB')
BOUT = {'court': (470, 850), 'long': (900, 1280)}
def enigmes():
    E = lambda s: etalonne(src(s), grain=0); Z = json.load(open(R + '/zones.json')); z = {}
    im = [E(f'fleches_{i}') for i in range(4)]; sauve(im[0], 'fleches'); z['fleches_gif'] = roues('fleches', 'fleche', [Z['fleches'][f'm{i}'] for i in range(5)], im, 200); im = [E('disj_off'), E('disj_on')]; sauve(im[0], 'disj_off'); z['disj_gif'] = roues('disj', 'disj', [Z['disj_off'][f'd{i}'] for i in range(6)], im, 200)
    s = etalonne(src('signal')); [sauve(boutons(s, i), f'sos{i}') for i in range(10)]; z['sos'] = {k: [a / W, 840 / H, b / W, 1020 / H] for k, (a, b) in BOUT.items()}; json.dump(z, open(R + '/zones4.json', 'w'))
def rideaux():
    E = lambda s: etalonne(src(s), grain=0); P = lambda i: i.resize(LG, Image.LANCZOS)
    co = P(E('couloir')); L = [P(E(k)) for k in ('rid0', 'rid1', 'rid2', 'rideaux')]; so = lambda i, q: i.point(lambda v: int(v * q)); gif('rideaux', [co, so(co, .8), so(co, .6), so(co, .45), L[0], L[1], L[2], L[3]], [600, 260, 260, 400, 450, 450, 450, 1200], 128)
    titre(E('rideaux'), 'MAUVAISE FIN', "Enfermé jusqu'à lundi", .5, 'fin_rideaux', (240, 200, 190))
def autresfins():
    E = lambda s: etalonne(src(s), grain=0); P = lambda i: i.resize(LG, Image.LANCZOS); Z = json.load(open(R + '/zones.json')); l, h = LG
    # la voisine repond, puis les gyrophares
    s = E('signal'); x0, y0, x1, y1 = Z['signal']['voisine']; b = (int(x0 * W) - 6, int(y0 * H) - 6, int(x1 * W) + 6, int(y1 * H) + 6); et = s.copy(); et.paste(s.crop((b[0], b[1] + 95, b[2], b[1] + 97)).resize((b[2] - b[0], b[3] - b[1])).point(lambda v: min(v, 20)), b[:2]); et = Image.composite(et, s, (lambda m: (ImageDraw.Draw(m).rectangle(b, fill=255), m.filter(ImageFilter.GaussianBlur(3)))[1])(Image.new('L', (W, H))))
    cx, cy = (x0 + x1) / 2 * W, (y0 + y1) / 2 * H; c = lambda i, q: P(i.crop((int(max(0, cx - W * q / 2)), int(cy - H * q * .5), int(max(0, cx - W * q / 2)) + int(W * q), int(cy - H * q * .5) + int(H * q))))
    def bleu(i, f, cote): a = np.asarray(i, np.float32); X = np.linspace(0, 1, l)[None, :, None]; g = np.clip(1.15 - np.abs(X - cote) * 1.5, 0, 1); return Image.fromarray(np.clip(a * (1 - .35 * f * g) + f * g * np.array([20, 60, 190]), 0, 255).astype('uint8'))
    fr = [c(s, .8), c(et, .62), c(s, .5), c(et, .5), c(s, .5), c(et, .5), c(s, .5)] + [bleu(c(s, .62 + .05 * i), (.25, .4, .5, .55, .6)[i], i % 2) for i in range(5)]; gif('voisine', fr, [700, 500, 260, 220, 700, 220, 900, 480, 450, 450, 450, 800], 128)
    # l'alarme du coffre
    f = P(E('corrige')); ro = lambda i, q: Image.fromarray(np.clip(np.asarray(i, np.float32) * np.array([1 + q, 1 - .6 * q, 1 - .6 * q]) + np.array([90, 0, 0]) * q, 0, 255).astype('uint8')); n = Image.new('RGB', LG, (6, 6, 9)); ImageDraw.Draw(n).text((l / 2, h * .45), 'Bip. Bip. Bip.', font=F('segoeprb', 64), fill=(235, 70, 60), anchor='mm'); gif('alarme', [f] + [ro(f, .34 if i % 2 == 0 else .06) for i in range(5)] + [n], [450] + [420] * 5 + [1100], 128)
    # les rideaux de fer descendent
    rideaux()
    # l'escalade : la silhouette marche jusqu'a l'echelle, grimpe, disparait
    f = P(E('cloture_vide_e')); x0, y0, x1, y1 = Z['cloture_vide_e']['echelle']; bas, haut = (x0 + (x1 - x0) * .80, y1 - .02), (x0 + (x1 - x0) * .20, y0 + .20); fr = [marcheur(f, (.92 - i * (.92 - bas[0]) / 5) * l, (.90 - i * (.90 - bas[1]) / 5) * h, (200 - 12 * i) * l / 960 * 1.2, i / 6, -1) for i in range(5)]
    fr += [marcheur(f, (bas[0] + (haut[0] - bas[0]) * q) * l, (bas[1] + (haut[1] - bas[1]) * q) * h, 150 * l / 960 * 1.1, .30 if i % 2 else .55, -1) for i, q in enumerate((.08, .26, .44, .62, .80, .96))]; n = f.point(lambda v: int(v * .7)); fr += [f, n, n.point(lambda v: int(v * .35))]; gif('escalade', fr, [150] * 5 + [230] * 6 + [350, 250, 500], 128)
    titre(E('pompiers'), 'FIN', 'Un SOS dans la nuit', .62, 'fin_sos'); titre(E('cloture_vide_e'), 'FIN', 'Par-dessus la clôture', .75, 'fin_echelle'); titre(E('surpris'), 'MAUVAISE FIN', 'Pris la main dans le coffre', .5, 'fin_corrige', (214, 70, 60))
def sons2():
    sr = 22050; t = np.arange(int(sr * .14)) / sr; b = lambda d: (lambda t: np.sin(2 * np.pi * 700 * t) * np.clip(t * 200, 0, 1) * np.clip((d - t) * 200, 0, 1))(np.arange(int(sr * d)) / sr); wav('signal_court', b(.12), .35); wav('signal_long', b(.38), .35)
    t = np.arange(int(sr * 2.2)) / sr; wav('alarme', np.sign(np.sin(2 * np.pi * 950 * t)) * (np.sin(2 * np.pi * 2.2 * t) > 0), .22)
    t = np.arange(int(sr * 2.9)) / sr; g = np.random.default_rng(9); r = np.convolve(g.normal(0, 1, len(t)), np.ones(14) / 14, 'same') * (.5 + .5 * np.abs(np.sin(2 * np.pi * 9 * t))) * np.clip(t * 8, 0, 1); r[t > 2.25] *= np.exp(-(t[t > 2.25] - 2.25) * 30); k = t > 2.25; r[k] += 1.6 * np.sin(2 * np.pi * 62 * (t[k] - 2.25)) * np.exp(-(t[k] - 2.25) * 9); wav('rideau', r, .55)
# ---------------------------------------------------------------- le local de sport et le chat
ZT = (.36, .40, .69, 1.0)   # comme dans rendu.py
PAROLES = ('u i i a - u i i a - u i a - u a'.split(), 'o i i a i o o - o i i a i o i a'.split())   # comme dans chanson.py : une syllabe par image
def yeux():
    a = np.asarray(src('sport_yeux'), np.float32); f = Image.fromarray(a.astype('uint8')); g = sum(np.asarray(f.filter(ImageFilter.GaussianBlur(r)), np.float32) * k for r, k in ((6, .8), (22, 1.1), (60, 1.2))); g *= np.array([.45, 1, .35]); im = Image.fromarray(np.clip(a + g, 0, 255).astype('uint8')); sauve(im, 'sport_yeux')
    y, x = np.where(a.max(2) > 60); b = (x.min() - 90, y.min() - 70, x.max() + 90, y.max() + 70); c = im.crop(b); w, h = c.size; my = (y.min() + y.max()) / 2 - b[1]; e = lambda q: Image.fromarray(np.asarray(c, np.float32)[np.clip((np.arange(h) - my) / q + my, 0, h - 1).astype(int)].astype('uint8')) if q else Image.new('RGB', c.size)
    gif('yeux', [e(q) for q in (1, .45, 0, .45, 1, .4, 0, .5)], [2600, 60, 110, 60, 420, 60, 110, 60], 64); return [b[0] / W, b[1] / H, b[2] / W, b[3] / H]
def tour():
    '''un tour du chat : seuls les pixels qui changent sont opaques.  Les coins le sont toujours : sinon Pillow rogne les images et le moteur peint le bord'''
    n = max(i for i in range(99) if os.path.exists(f'{R}/tour_{i:02d}.png')); s = src('sport_chat'); b = [round(ZT[0] * W) + 6, round(ZT[1] * H) + 6, round(ZT[2] * W) - 6, H]; T = (round((b[2] - b[0]) * .75), round((b[3] - b[1]) * .75)); f0 = np.asarray(etalonne(s, grain=0).crop(b), int); fr = []; dif = lambda x, k: Image.fromarray((np.abs(np.asarray(x, int) - f0).max(2) > 7).astype('uint8') * 255).filter(ImageFilter.MedianFilter(3)).filter(ImageFilter.MaxFilter(k))
    m0 = dif(etalonne(src('sport'), grain=0).crop(b), 13)   # la ou se tient le chat au repos : toujours recouvert
    for i in range(1, n + 2):
        g = s.copy(); i <= n and g.paste(src(f'tour_{i:02d}').crop(b), b[:2]); g = etalonne(g, grain=0).crop(b); d = ImageChops.lighter(dif(g, 9), m0) if i <= n else Image.new('L', g.size); d = np.array(d.resize(T, Image.NEAREST)); d[:2, :2] = d[:2, -2:] = d[-2:, :2] = d[-2:, -2:] = 255
        q = g.resize(T, Image.LANCZOS).quantize(200, method=Image.MEDIANCUT); a = np.array(q); a[d == 0] = 255; o = Image.fromarray(a, 'P'); o.putpalette((q.getpalette()[:600] + [0] * 768)[:768]); fr.append(o)
    fr[0].save(f'{SC}/tour.gif', save_all=True, append_images=fr[1:], duration=[50] * n + [120], disposal=2, transparency=255, optimize=False, loop=0); print('tour', len(fr), T); return [b[0] / W, b[1] / H, b[2] / W, b[3] / H]
LD = (576, 324)
def _danse(f):
    w, h = LD; rd = random.Random(f)
    if f < 124:
        a = np.asarray(Image.open(f'{R}/danse_{f:03d}.png').convert('RGB').resize(LD, Image.LANCZOS), np.float32); i = Image.fromarray(a.astype('uint8')); l = a.max(2, keepdims=True); g = np.asarray(Image.fromarray((a * np.clip((l - 170) / 70, 0, 1)).astype('uint8')).filter(ImageFilter.GaussianBlur(7)), np.float32); a = 255 - (255 - a) * (255 - np.clip(g * .9, 0, 255)) / 255; m = a.mean(2, keepdims=True); a = (m + (a - m) * (1.25 if f >= 8 else 1.1)) * (1.12 if f >= 8 else 1)
        i = Image.fromarray(np.clip(a, 0, 255).astype('uint8')); s = PAROLES[f // 16 % 2][f % 16]
        if s != '-' and (f < 8 or 32 <= f < 112):
            import colorsys
            t = Image.new('RGBA', (260, 220)); d = ImageDraw.Draw(t); d.text((130, 110), s.upper(), font=F('impact', 120 if f % 4 == 0 else 100), fill=tuple(int(255 * k) for k in colorsys.hsv_to_rgb(f * .13 % 1, .55, 1)), anchor='mm', stroke_width=7, stroke_fill=(12, 8, 24)); t = t.rotate(rd.uniform(-16, 16), Image.BICUBIC); i.paste(t, (round(w * (.14 + .72 * (f % 4) / 3) - 130), round(h * .78 - 110 - 14 * (f % 2))), t)
        return i
    # le choc : un nuage de poussiere sombre, puis le trou (pas d'eclair : epilepsie)
    k = f - 124; t = np.asarray(etalonne(src('sport_trou'), grain=0).resize(LD, Image.LANCZOS), np.float32)
    q = max(0, 1 - k / 9); dx, dy = (rd.randint(-7, 7), rd.randint(-6, 6)) if k < 5 else (0, 0); t = np.roll(t, (dy, dx), (0, 1)); r = np.random.default_rng(3); n = sum(np.asarray(Image.fromarray(r.random((9 * z // 2 + 1, 16 * z // 2 + 1)).astype('float32')).resize(LD, Image.BICUBIC)) / z for z in (1, 2, 4)); n = (n - n.min()) / (n.max() - n.min()); Y, X = np.mgrid[0:h, 0:w]; c = np.exp(-(((X / w - .505) / (.16 + .035 * k)) ** 2 + ((Y / h - .62) / (.22 + .03 * k)) ** 2)); d = np.clip((n * .8 + .5) * np.maximum(c, .75 * (1 - k / 4) if k < 4 else 0) * 1.6 * q ** .8, 0, 1)[..., None]
    return Image.fromarray(np.clip(t * (1 - d) + np.array([92, 86, 76]) * d, 0, 255).astype('uint8'))
def calme(L, pas=.16):
    """lisse la lumiere, zone par zone, pour qu'aucune partie de l'image ne clignote (les images restent les memes, seule leur luminosite suit doucement)"""
    B_ = [np.asarray(Image.fromarray(np.asarray(i, np.float32).max(2).astype('uint8')).filter(ImageFilter.GaussianBlur(26)), np.float32) + 6 for i in L]; m = B_[0].copy(); fr = []
    for i, b in zip(L, B_):
        m += (b - m) * pas; g = np.clip(m / b, .35, 1.5)[..., None]; a = np.asarray(i, np.float32) * g; fr.append(Image.fromarray(np.clip(a, 0, 226).astype('uint8')))
    return fr
def danse():   # deux GIF : la danse, puis le choc (une scene a part, pour que le bruit tombe pile dessus)
    with Pool(4) as q: L = q.map(_danse, range(134))
    L[:124] = calme(L[:124]); sauve(L[124].resize((W, H), Image.LANCZOS), 'poussiere')
    for n, a, b, c in (('danse', 0, 124, 256), ('choc', 124, 134, 256)): fr = [i.quantize(c, method=Image.MEDIANCUT) for i in L[a:b]]; fr = [i.quantize(palette=q_, dither=Image.Dither.FLOYDSTEINBERG) for i, q_ in zip(L[a:b], fr)] if n == 'choc' else fr; fr[0].save(f'{SC}/{n}.gif', save_all=True, append_images=fr[1:], duration=[DUREE] * (b - a), disposal=1, optimize=False, loop=0); print(n, os.path.getsize(f'{SC}/{n}.gif') >> 10, 'ko')
DUREE = 80   # le moteur ajoute une a deux images d'ecran a chaque duree : 80 -> environ 100 ms
def chat():
    json.dump({'chat': {'yeux': yeux(), 'tour': tour()}}, open(R + '/zones5.json', 'w')); titre(etalonne(src('sport_trou'), grain=0), 'FIN', 'Incompréhension', .62, 'fin_chat', (170, 226, 96)); danse()
# ---------------------------------------------------------------- les nouvelles salles
def salles():
    E = lambda s: etalonne(src(s), grain=0); Z = json.load(open(R + '/zones.json')); im = [E(f'meuble_{i}') for i in range(6)]; sauve(im[0], 'meuble'); json.dump({'meuble_gif': roues('meuble', 'couleur', [Z['meuble'][f'm{i}'] for i in range(3)], im, 200)}, open(R + '/zones6.json', 'w'))
    explosion()
    titre(E('livreur'), 'FIN', 'Livré avec les vermicelles', .62, 'fin_livraison')
def explosion():
    # ne rien melanger : la fumee verte monte, envahit tout, puis s'eteint (pas d'eclair : epilepsie)
    E = lambda s: etalonne(src(s), grain=0); Z = json.load(open(R + '/zones.json'))
    f = E('chimie').resize(LG, Image.LANCZOS); a = np.asarray(f, np.float32); l, h = LG; z = Z['chimie']['fioles']; cx, cy = (z[0] + z[2]) / 2, (z[1] + z[3]) / 2; Y, X = np.mgrid[0:h, 0:l]; g = np.random.default_rng(6); n = sum(np.asarray(Image.fromarray(g.random((9 * q // 2 + 1, 16 * q // 2 + 1)).astype('float32')).resize(LG, Image.BICUBIC)) / q for q in (1, 2, 4)); n = (n - n.min()) / (n.max() - n.min()); L = [f]
    for i in range(1, 9): q = i / 5; d = np.clip((n * .9 + .35) * np.exp(-(((X / l - cx) / (.08 + .22 * q)) ** 2 + ((Y / h - cy + .18 * q) / (.12 + .34 * q)) ** 2)) * 1.7, 0, 1)[..., None]; L.append(Image.fromarray(np.clip(a * (1 - d) + np.array([62, 122, 54]) * d, 0, 255).astype('uint8')))
    L += [L[-1].point(lambda v, q=q: int(v * q)) for q in (.7, .42, .2)]; noir = Image.new('RGB', (W, H), (6, 6, 9)); d = ImageDraw.Draw(noir); d.text((W / 2, 480), 'BOUM !', font=F('impact', 230), fill=(130, 226, 96), anchor='mm'); sauve(noir, 'mort_chimie'); gif('boum', L + [noir.resize(LG, Image.LANCZOS)], [350] + [140] * 8 + [130] * 3 + [900], 128)   # 13 images
# ---------------------------------------------------------------- epilepsie : aucun GIF ne doit clignoter
def _flash(n):
    """regle WCAG 2.3.1 : pas plus de 3 flashs par seconde (aller-retour de luminance >= 10 % sur un quart de l'image) ; et ici, jamais d'ecran blanc"""
    g = Image.open(n); t = 0; T = []; p = None; mal = []
    for k in range(g.n_frames):
        g.seek(k); a = np.asarray(g.convert('RGB').resize((96, 54), Image.BOX), np.float32) / 255; l = np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4) @ np.array([.2126, .7152, .0722])
        if (l > .75).mean() > .25: mal.append(f'ecran clair a {t} ms')
        if p is not None:
            d = l - p; v = (np.abs(d) >= .1) & (np.minimum(l, p) < .8)
            for s in (1, -1):
                if (v & (d * s > 0)).mean() >= .25 and (not T or T[-1][1] != s): T.append((t, s))
        p = l; t += g.info.get('duration', 0)
    mal += [f'clignotement a {T[i][0]} ms' for i in range(len(T) - 3) if T[i + 3][0] - T[i][0] < 1000]; return os.path.basename(n), mal
def flashs():
    import glob
    with Pool(4) as q: mal = [(n, m) for n, m in q.map(_flash, sorted(n for n in glob.glob(SC + '/*.gif') if not re.match(r'(couleur|molette|fleche|disj)\d', os.path.basename(n)))) if m]   # les molettes n'avancent qu'au clic
    assert not mal, mal
if __name__ == '__main__':
    for f in SEUL or 'vues cadenas sac marches morts fleche sons menus fins courrier horloges enigmes autresfins sons2 chat salles flashs'.split(): globals()[f](); print(f, 'ok', flush=True)
