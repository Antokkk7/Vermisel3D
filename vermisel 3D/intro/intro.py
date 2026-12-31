"""L'introduction de Vermisel 3D, image par image.  python intro.py PERSONNAGES SORTIE [essai | t1-t2 | controle]
PERSONNAGES : images faites par persos.py ; SORTIE : dossier des images (30 par seconde), a assembler avec video.py.  essai : une planche de controle.
Ne montre aucune solution : ni l'heure de fin des cours, ni un code, ni un objet utile (l'echelle), meme dans les phrases.  Le bouton PASSER est en bas a droite (x > 1600, y > 950) : ne rien y ecrire."""
import sys, os, math, random, glob
import numpy as np
from functools import lru_cache
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops, ImageEnhance
P, OUT = sys.argv[1], sys.argv[2]; ICI = os.path.dirname(os.path.abspath(__file__)); SC = ICI + '/../../jeu/Scenes/'; W, H, IPS = 1920, 1080, 30
F = lru_cache(None)(lambda n, t: ImageFont.truetype(f'C:/Windows/Fonts/{n}.ttf', t)); NOIR = (0, 0, 0); CREME = (226, 220, 206); ORANGE = (236, 132, 34)
cl = lambda x, a=0., b=1.: max(a, min(b, x)); lisse = lambda x: cl(x) ** 2 * (3 - 2 * cl(x)); sort = lambda x: 1 - (1 - cl(x)) ** 4; mel = lambda a, b, q: a + (b - a) * q
# ---------------------------------------------------------------- images de base
def courbe(a, noir, blanc, g): return np.clip((a - noir) / (blanc - noir), 0, 1) ** g
@lru_cache(None)
def photo(n, style):
    """une photo du college, tres contrastee et presque sans couleur, comme surexposee mais sans jamais remplir l'ecran de blanc (epilepsie)"""
    f = P + '/' + n + '.png' if n.endswith('_') is False and os.path.exists(P + '/' + n + '.png') and style == 'soir' else SC + n + '.jpg'
    a = np.asarray(Image.open(f).convert('RGB').resize((W, H), Image.LANCZOS), np.float32) / 255; l = a @ np.array([.3, .59, .11], np.float32)
    n_, b_, g, sat, t = {'soir': (.05, .74, .85, .62, (1.04, .97, .86)), 'jour': (.04, .52, .80, .42, (1.03, .98, .88)), 'nuit': (.03, .80, 1.05, .55, (.86, .96, 1.10)), 'encre': (.05, .55, .95, .0, (1, 1, 1))}[style]
    c = courbe(l, n_, b_, g); c = c * .80; r = a / np.maximum(l, .02)[..., None]; o = c[..., None] * (1 + (np.clip(r, .3, 2.2) - 1) * sat) * np.array(t, np.float32)
    h = np.asarray(Image.fromarray((np.clip(c - .5, 0, 1) * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(34)), np.float32) / 255; o += h[..., None] * .35 * np.array(t, np.float32)
    return Image.fromarray((np.clip(o, 0, .86) * 255).astype('uint8'))
@lru_cache(None)
def dessin(n):
    """la meme photo en traits blancs sur noir"""
    a = np.asarray(Image.open(SC + n + '.jpg').convert('L').resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.6)), np.float32); a = np.sqrt(a / 255); gx = np.zeros_like(a); gy = gx.copy(); gx[:, 1:-1] = a[:, 2:] - a[:, :-2]; gy[1:-1] = a[2:] - a[:-2]
    return Image.fromarray((np.clip((np.hypot(gx, gy) - .016) * 22, 0, 1) * 225).astype('uint8')).filter(ImageFilter.GaussianBlur(.6))
@lru_cache(120)
def perso(n, haut):
    """(encre, contour) : le personnage en noir et blanc francs, et sa silhouette"""
    i = Image.open(f'{P}/{n}.png'); b = i.getbbox(); a = np.asarray(i, np.float32) / 255; l = a[..., 1] if n == 'camion' else a[..., :3] @ np.array([.3, .59, .11], np.float32); e = np.clip((l - .13) / .10, 0, 1) * .55 + np.clip((l - .42) / .12, 0, 1) * .38
    e = Image.fromarray((e * 236).astype('uint8')); m = i.getchannel('A'); k = haut / i.height; t = (round(i.width * k), haut); return e.resize(t, Image.LANCZOS), m.resize(t, Image.LANCZOS)
@lru_cache(None)
def grain(k): r = np.random.default_rng(k); return Image.fromarray(np.clip(128 + r.normal(0, 6, (H // 2, W // 2)), 0, 255).astype('uint8')).resize((W, H), Image.BICUBIC)
@lru_cache(None)
def vignette(): y, x = np.mgrid[0:H, 0:W]; d = np.hypot((x / W - .5) * 1.05, (y / H - .5)); return Image.fromarray((255 * (1 - .62 * np.clip((d - .30) / .42, 0, 1) ** 1.4)).astype('uint8'))
def camera(i, z, x=.5, y=.5, lum=1.):
    w, h = W / z, H / z; x0, y0 = (W - w) * x, (H - h) * y; o = i.resize((W, H), Image.BICUBIC, (x0, y0, x0 + w, y0 + h)); return o if lum == 1 else o.point(lambda v: int(v * lum))
# ---------------------------------------------------------------- textes et traits
def ecrit(d, p, s, f, c=CREME, q=1., esp=0, anc='la'):
    """un texte tape a la machine : q = la part deja tapee"""
    s = s[:round(len(s) * cl(q))]
    if not esp: d.text(p, s, font=f, fill=c, anchor=anc); return d.textlength(s, font=f)
    x, y = p
    for ch in s: d.text((x, y), ch, font=f, fill=c, anchor=anc); x += d.textlength(ch, font=f) + esp
    return x - p[0]
def legende(i, t, *lignes, x=150, y=820, c=CREME):
    """la phrase du plan : grosse machine a ecrire, sur un bandeau d'ombre, avec le curseur"""
    o = Image.new('L', (W, H)); ImageDraw.Draw(o).rectangle((0, y - 60, 1250, y + 66 * len(lignes) + 30), fill=170); i = Image.composite(Image.new('RGB', (W, H)), i, o.filter(ImageFilter.GaussianBlur(50))); d = ImageDraw.Draw(i); n = 0
    for k, s in enumerate(lignes):
        q = cl((t * 24 - n) / len(s)); n += len(s) + 6
        if q > 0: l = ecrit(d, (x, y + 66 * k), s, F('courbd', 50), c, q)
        if 0 < q and (q < 1 or k == len(lignes) - 1): d.rectangle((x + l + 8, y + 66 * k + 6, x + l + 12, y + 66 * k + 48), fill=ORANGE)
    return i
MICRO = 'collège vermisel . vendredi . salle b212 . '
def micro(d, t, y, k=0, v=26, c=(150, 146, 138)): d.text((-300 + (t * v * (1 if k % 2 else -1)) % 300 - 150, y), MICRO * 9, font=F('cour', 17), fill=c)
def regle(d, x, y, l, t, vert=False, c=(190, 186, 176)):
    """un trait gradue qui s'allonge, avec un petit cercle qui glisse dessus"""
    L = l * sort(t / 1.1); pt = lambda u, e: (x + e, y + u) if vert else (x + u, y + e); d.line([pt(0, 0), pt(L, 0)], fill=c, width=2)
    for k in range(int(L / 14) + 1): g = 9 if k % 5 == 0 else 4; d.line([pt(k * 14, -g), pt(k * 14, 0)], fill=c, width=1)
    u = L * (.5 + .38 * math.sin(t * .8 + x)); a, b = pt(u, 0); d.ellipse((a - 8, b - 8, a + 8, b + 8), outline=ORANGE, width=2); d.ellipse((a - 2, b - 2, a + 2, b + 2), fill=ORANGE)
def engrenage(d, x, y, r, n, a, c, trou=.35, bras=5):
    pt = []
    for k in range(n):
        for u, q in ((0, .86), (.16, 1), (.42, 1), (.58, .86)): b = a + (k + u) * 2 * math.pi / n; pt.append((x + r * q * math.cos(b), y + r * q * math.sin(b)))
    d.polygon(pt, fill=c); e = r * .66; d.ellipse((x - e, y - e, x + e, y + e), fill=0)
    for k in range(bras): b = a + k * 2 * math.pi / bras; d.line((x, y, x + r * .74 * math.cos(b), y + r * .74 * math.sin(b)), fill=c, width=max(3, int(r * .11)))
    e = r * trou * .8; d.ellipse((x - e, y - e, x + e, y + e), fill=c); e *= .45; d.ellipse((x - e, y - e, x + e, y + e), fill=0)
def rouages(t, L, coul, flou=0):
    """L : (x, y, rayon, dents, vitesse)"""
    m = Image.new('L', (W, H)); 
    for x, y, r, n, v in L: k = Image.new('L', (int(r * 2.1),) * 2); engrenage(ImageDraw.Draw(k), r * 1.05, r * 1.05, r, n, t * v, 255); m.paste(k, (int(x - r * 1.05), int(y - r * 1.05)), k)
    if flou: m = m.filter(ImageFilter.GaussianBlur(flou))
    o = Image.new('RGB', (W, H)); o.paste(coul, (0, 0), m); return o
def cadran(d, x, y, r, h, c, ep=2):
    d.ellipse((x - r, y - r, x + r, y + r), outline=c, width=ep)
    for k in range(60): a = k * math.pi / 30; q = .88 if k % 5 == 0 else .95; d.line((x + r * q * math.sin(a), y - r * q * math.cos(a), x + r * .985 * math.sin(a), y - r * .985 * math.cos(a)), fill=c, width=ep if k % 5 == 0 else 1)
    for a, q, e in ((h * math.pi / 6, .55, 3), (h * 2 * math.pi, .82, 2)): d.line((x, y, x + r * q * math.sin(a), y - r * q * math.cos(a)), fill=c, width=ep * e)
def titre(q, x=W // 2, y=500, k=1.):
    """Vermisel, en creme sur noir ; q : apparition"""
    o = Image.new('RGB', (W, H)); d = ImageDraw.Draw(o); f = F('georgiab', int(210 * k)); a = d.textlength('Vermisel', font=f); x0, x1 = x - a / 2, x + a / 2
    d.text((x0, y), 'Vermisel', font=f, fill=CREME, anchor='lm'); d.line((x0, y + 138 * k, mel(x0, x1, q), y + 138 * k), fill=CREME, width=max(2, int(3 * k)))
    if q >= 1: return o
    m = Image.new('L', (W, H)); r = random.Random(5); e = ImageDraw.Draw(m)
    for k_ in range(0, W, 12): e.rectangle((k_, 0, k_ + 11, H), fill=int(255 * lisse(q * 2.2 - r.random() * 1.2)))
    return Image.composite(o, Image.new('RGB', (W, H)), m)
# ---------------------------------------------------------------- les plans : t en secondes depuis le debut du plan, n = sa duree
def p_signature(t, n):
    i = Image.new('RGB', (W, H)); u = t - 1.1
    if u <= 0: return i
    d = ImageDraw.Draw(i); l = 640 * sort(u / 1.2); y = 548; d.line((W / 2 - l, y, W / 2 + l, y), fill=(120, 116, 108), width=2); q = sort((u - .3) / 1.3); m = Image.new('L', (W, H)); e = ImageDraw.Draw(m); f = F('georgiab', 84); s = 'ANTOK'; esp = mel(120, 34, q); w = sum(e.textlength(c, font=f) + esp for c in s) - esp; ecrit(e, (W / 2 - w / 2, 440), s, f, int(255 * q), 1, esp)
    fl = 26 * (1 - q); m = m.resize((W, H)).filter(ImageFilter.BoxBlur((fl * 2, fl * .2))) if fl > .3 else m; i.paste(CREME, (0, 0), m); d = ImageDraw.Draw(i); ecrit(d, (W / 2 - 150, 572), 'présente', F('cour', 34), (170, 165, 155), (u - 1.2) / .6, 14); return i
def plan(n_, style, z, x, y, texte, k=0):
    def f(t, n):
        u = t / n; i = camera(photo(n_, style), mel(*z, u), mel(*x, u), mel(*y, u)); i = legende(i, t - .35, *texte) if texte else i; d = ImageDraw.Draw(i); micro(d, t + k, 700 if texte else 840, k); regle(d, 150, 760, 620, t); return i
    return f
def p_sommeil(t, n):
    u = t / n; i = camera(photo('bureau', 'jour'), 1.06 + .05 * u, .4, .6); q = lisse((t - 1.5) / (n - 1.9)); m = Image.new('L', (W, H)); h = mel(H * 1.05, -30, q); c = H * .52
    if h > 0: ImageDraw.Draw(m).ellipse((-W * .25, c - h, W * 1.25, c + h), fill=255)
    return Image.composite(i, Image.new('RGB', (W, H)), m.filter(ImageFilter.GaussianBlur(46)))
def p_horloge(t, n):
    v = 1 - .75 * lisse(t / n); i = rouages(t * v, ((420, 330, 330, 26, .5), (858, 640, 230, 18, -.72), (1240, 380, 260, 20, .64), (1590, 760, 300, 24, -.55)), (74, 40, 12), 2); g = rouages(t * v, ((1000, 180, 96, 12, -1.3), (640, 900, 130, 14, 1.0)), (150, 82, 22)); i = ImageChops.screen(i, g); d = ImageDraw.Draw(i); q = sort(t / (n * 1.02)); h = mel(18, 23, q)
    cadran(d, W // 2, 520, 330, h, CREME, 3); s = int(h * 3600); ecrit(d, (150, 150), f'{s // 3600:02d}:{s // 60 % 60:02d}:{s % 60:02d}', F('courbd', 72), CREME); micro(d, t, 250, 1); regle(d, 150, 930, 1300, t); return i
def p_titre(t, n):
    i = rouages(t, ((1500, 330, 250, 20, .30), (1200, 195, 130, 13, -.55), (1768, 570, 170, 15, -.42)), (44, 43, 41)); i = i.point(lambda v: int(v * lisse(t / 1.2)))
    o = titre(sort((t - .2) / 1.7)); m = o.convert('L').point(lambda v: 255 if v > 40 else 0).filter(ImageFilter.MaxFilter(5)); return Image.composite(o, i, m)
def fiche(t, nom, sous, coul, x, k):
    d = lambda i: ImageDraw.Draw(i)
    def pose(i):
        e = d(i); regle(e, x, 640, 560, t); regle(e, x - 46, 230, 620, t + .3, True); g = Image.new('L', (900, 170)); ImageDraw.Draw(g).text((0, 0), nom, font=F('georgiab', 100), fill=34); i.paste(coul, (int(x - 60 + 26 * t), 250), g)
        ecrit(e, (x, 470), nom, F('georgiab', 78), coul, (t - .45) / .55, 6)
        for q, s in enumerate(sous): ecrit(e, (x, 672 + 50 * q), s, F('cour', 38), CREME, (t - 1.0 - .55 * q) / .55)
        micro(e, t, 905, k, 18, (92, 90, 86)); return i
    return pose
def panneau(i, pts, coul, ombre=True): d = ImageDraw.Draw(i); d.polygon(pts, fill=coul); return i
def pose_perso(i, n, haut, x, y, mode='encre', coul=None):
    e, m = perso(n, haut); X, Y = int(x - e.width / 2), int(y - haut)
    if mode == 'encre': b = m.filter(ImageFilter.MaxFilter(9)); i.paste(CREME, (X, Y), b); i.paste(Image.merge('RGB', (e,) * 3), (X, Y), m)
    else: i.paste(coul, (X, Y), m)
    return i
def p_toi(t, n):
    i = Image.new('RGB', (W, H)); b = dessin('bureau'); u = lisse(t / 2.0); m = Image.new('L', (W, H)); r = random.Random(3); e = ImageDraw.Draw(m)
    for y in range(0, H, 9): e.rectangle((0, y, max(0, int(W * (u * 1.5 - .5 * r.random()))), y + 8), fill=255)
    b = ImageChops.multiply(b, m.filter(ImageFilter.GaussianBlur(3))); i.paste((214, 210, 200), (int(330 - 22 * t), 0), b); g = Image.new('L', (W, H)); G = ImageDraw.Draw(g); q = sort((t - .5) / .9); G.rectangle((0, 0, 820, H), fill=0)
    ImageDraw.Draw(i).rectangle((0, 0, 330 + int(330 * (1 - q)), H), fill=NOIR); o = Image.new('L', (W, H)); ImageDraw.Draw(o).rectangle((0, 160, 860, 860), fill=235); i = Image.composite(Image.new('RGB', (W, H)), i, o.filter(ImageFilter.GaussianBlur(70))); d = ImageDraw.Draw(i); cadran(d, 1480, 330, int(190 * q) + 1, 22.3 + t * .15, (238, 186, 40), 3)
    return fiche(t, 'LE VACATAIRE', ("payé à l'heure", 'endormi depuis des heures'), (238, 186, 40), 170, 1)(i)
def p_directeur(t, n):
    i = Image.new('RGB', (W, H)); q = sort(t / .9); x = mel(W + 700, 1370, q); panneau(i, [(x - 330, -20), (x + 420, -20), (x + 250, H + 20), (x - 500, H + 20)], (168, 30, 26)); i2 = rouages(t, ((x + 210, 270, 210, 18, .35),), (92, 12, 12)); i = Image.composite(i2, i, i2.convert('L').point(lambda v: 255 if v > 8 else 0))
    pose_perso(i, f'dir_{int(cl(t / (n - .3)) * 35):02d}', 1180, x - 40 - 12 * t, H + 90); return fiche(t, 'LE DIRECTEUR', ('67 ans, ennuyant', 'et déteste croiser des gens'), (232, 62, 48), 170, 0)(i)
def p_livreur(t, n):
    i = Image.new('RGB', (W, H)); q = sort(t / .8); panneau(i, [(0, 560 - 250 * q), (W, 470 - 250 * q), (W, 500 + 330 * q), (0, 590 + 330 * q)], (206, 132, 20)); d = ImageDraw.Draw(i)
    for k in range(14): a = (k * 170 - t * 420) % 2380 - 230; d.polygon([(a, 838), (a + 90, 834), (a + 80, 850), (a - 10, 854)], fill=(236, 200, 120))
    e, m = perso('camion', 1500); X = int(mel(W + 200, -90, sort((t - .1) / 1.5)) - 46 * t); b = m.filter(ImageFilter.MaxFilter(9)); i.paste(CREME, (X, -186), b); i.paste(Image.merge('RGB', (e,) * 3), (X, -186), m)
    o = Image.new('RGB', (W, H)); o.paste(i); d = ImageDraw.Draw(o); ecrit(d, (170, 90), 'LE LIVREUR', F('georgiab', 78), (240, 170, 40), (t - .45) / .55, 6); regle(d, 170, 196, 620, t); ecrit(d, (900, 88), '51 ans, toujours pressé', F('cour', 38), CREME, (t - 1.0) / .6); ecrit(d, (900, 138), 'et ne dit jamais bonjour', F('cour', 38), CREME, (t - 1.6) / .6); return o
def p_chat(t, n):
    i = Image.new('RGB', (W, H)); q = sort(t / .9); x = 1330; h = 540 * q; panneau(i, [(x - 420, 540 - h), (x + 330, 540 - h), (x + 480, 540 + h), (x - 270, 540 + h)], (62, 150, 44)); d = ImageDraw.Draw(i)
    for k in range(9): r = 70 + 78 * k + (t * 26) % 78; d.ellipse((x - r, 540 - r, x + r, 540 + r), outline=(48, 122, 34), width=5)
    j = Image.new('L', (W, H)); ImageDraw.Draw(j).polygon([(x - 420, 540 - h), (x + 330, 540 - h), (x + 480, 540 + h), (x - 270, 540 + h)], fill=255); i = Image.composite(i, Image.new('RGB', (W, H)), j)
    k = int(cl(t / (n - .3)) * 35); pose_perso(i, f'chat_{k:02d}', 1120, x - 10, H + 60, 'ombre', (8, 12, 7)); return fiche(t, '? ? ?', ('????? ?? ?????, ????? ??????', '???? ???????? ?? ???????'), (120, 214, 84), 170, 3)(i)
def p_objets(t, n):
    """trois bandes qui coulissent, un mot a la fois ; (image, mot, zoom, x, y)"""
    i = Image.new('RGB', (W, H)); L = (('cadenas', 'Des codes.', 1, .5, .5), ('local_porte', 'Des clés.', 2, .68, 1), ('etage', 'Des portes.', 1, .5, .5)); d = ImageDraw.Draw(i)
    for k, (nm, mot, z, cx, cy) in enumerate(L):
        u = t - 1.25 * k; q = sort(u / .9)
        if u <= 0: continue
        a = camera(photo(nm, 'jour'), z + .02 * t, cx, cy, .85); w = 560; x = 105 + 580 * k; X = int(x); y0 = int(mel(H + 40 if k % 2 else -H, 90, q)); c = W // 2 - 398; b = a.crop((c, 0, c + 796, H)).resize((w, 760), Image.LANCZOS); i.paste(b, (X, y0)); d.rectangle((X, y0, X + w, y0 + 760), outline=(150, 146, 138), width=2); ecrit(d, (X, 875), mot, F('courbd', 46), CREME, (u - .5) / .5)
    micro(d, t, 40, 2); return i
def p_retour(t, n):
    """la nuit rembobinee : bandes de cassette, sans clignotement"""
    u = lisse(t / n); L = ('aile', 'cantine', 'cour', 'hall_rdc', 'couloir', 'etage', 'salle'); a = u * (len(L) - 1); k = min(len(L) - 2, int(a)); i = Image.blend(photo(L[k], 'nuit'), photo(L[k + 1], 'nuit'), lisse((a - k) * 1.6 - .3)); z = i.resize((W // 12, H), Image.BOX).resize((W, H), Image.BILINEAR); i = Image.blend(i, z, .55).point(lambda v: int(v * .55)); b = np.asarray(i).copy(); r = random.Random(int(t * 10))
    for y in range(6): q = int((y * 190 - t * 260) % (H + 80)) - 40; q0, q1 = max(0, q), max(0, min(H, q + 34)); b[q0:q1] = np.roll(b[q0:q1], 60 + 14 * y, 1) // 2 + 34
    i = Image.fromarray(b); d = ImageDraw.Draw(i); s = int(mel(23, 18, u) * 3600); ecrit(d, (150, 130), f'<< {s // 3600:02d}:{s // 60 % 60:02d}:{s % 60:02d}', F('courbd', 72), CREME); return i
def p_fin(t, n):
    i = titre(sort((t - .3) / 1.6), y=470, k=.8); d = ImageDraw.Draw(i); f = F('cour', 42); ecrit(d, ((W - d.textlength('Trouve la sortie.', font=f)) / 2, 640), 'Trouve la sortie.', f, CREME, (t - 1.7) / .8); return i.point(lambda v: int(v * (1 - lisse((t - n + 1.3) / 1.1))))
# (duree, fondu d'entree, plan)
PLANS = [(4.6, 0, p_signature), (4.2, .8, plan('rue', 'soir', (1.04, 1.16), (.5, .5), (.62, .66), ('Collège Vermisel.', 'Vendredi soir.'), 0)), (3.8, .7, plan('cour', 'soir', (1.14, 1.06), (.2, .55), (.6, .6), ('Tout le monde est rentré.',), 1)), (3.6, .7, plan('couloir', 'jour', (1.05, 1.22), (.5, .52), (.5, .45), ('Ou presque.',), 2)),
 (3.6, .7, plan('salle', 'jour', (1.18, 1.05), (.7, .4), (.5, .55), ('Salle B212.',), 3)), (4.0, .7, p_sommeil), (4.6, .5, p_horloge), (5.4, .6, p_titre), (4.4, .5, p_toi), (4.4, .45, p_directeur), (4.2, .45, p_livreur), (4.4, .45, p_chat), (5.0, .5, p_objets), (3.6, .6, p_retour),
 (4.0, .8, plan('rue', 'nuit', (1.16, 1.05), (.5, .5), (.6, .6), ('23h00.', 'Le collège est fermé.'), 1)), (4.2, .8, plan('fenetre', 'nuit', (1.05, 1.13), (.5, .5), (.4, .4), ("Et toi, tu dois t'en sortir.",), 2)), (5.4, 1.0, p_fin)]
DEB = []; t_ = 0
for n, f, _ in PLANS: DEB.append(t_ - f); t_ = t_ - f + n
DUREE = t_
def image(k):
    t = k / IPS; o = None
    for (n, f, p), a in zip(PLANS, DEB):
        if a <= t < a + n: i = p(t - a, n); o = i if o is None else Image.blend(o, i, lisse((t - a) / f)) if f else i
    o = o or Image.new('RGB', (W, H)); o = ImageChops.multiply(o, Image.merge('RGB', (vignette(),) * 3)); g = grain(k // 2 % 5); return ImageChops.add(o, Image.merge('RGB', (g,) * 3), 1, -128)
def fait(k): image(k).save(f'{OUT}/{k:05d}.jpg', quality=95, subsampling=0); return k
def lum(f): a = np.asarray(Image.open(f).convert('RGB').resize((96, 54), Image.BOX), np.float32) / 255; return np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4) @ np.array([.2126, .7152, .0722])
def controle(q):
    """regle WCAG 2.3.1 : pas plus de 3 flashs par seconde sur un quart de l'image ; et jamais d'ecran blanc.  Compare aussi chaque image a celle d'un dixieme de seconde plus tot"""
    L = q.map(lum, sorted(glob.glob(OUT + '/[0-9]*.jpg')), 32); assert len(L) == int(DUREE * IPS), 'images manquantes'
    for e in (1, 3):
        T = []
        for k in range(e, len(L)):
            d = L[k] - L[k - e]; v = (np.abs(d) >= .1) & (np.minimum(L[k], L[k - e]) < .8)
            for s in (1, -1):
                if (v & (d * s > 0)).mean() >= .25 and (not T or T[-1][1] != s): T.append((k, s))
        assert not [1 for a, b in zip(T, T[3:]) if b[0] - a[0] < IPS], T
    print('part la plus grande en blanc : %.3f' % max((l > .75).mean() for l in L), '; changements :', len(T)); assert max((l > .75).mean() for l in L) < .25; print('flashs ok')
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); N = int(DUREE * IPS); m = sys.argv[3] if len(sys.argv) > 3 else ''
    with Pool(max(2, min(12, os.cpu_count() - 4))) as q:
        if m == 'controle': controle(q); sys.exit()
        if m == 'essai': K = [int((a + n * u) * IPS) for (n, f, p), a in zip(PLANS, DEB) for u in (.35, .8)]; L = q.map(image, K, 1); s = Image.new('RGB', (6 * 480, 6 * 272)); [s.paste(i.resize((476, 268), Image.LANCZOS), (j % 6 * 480, j // 6 * 272)) for j, i in enumerate(L)]; s.save(OUT + '/essai.jpg', quality=90)
        else: a, b = [int(float(v) * IPS) for v in m.split('-')] if m else (0, N); [None for _ in q.imap_unordered(fait, range(a, min(b, N)), 8)]
    print(f'{DUREE:.1f} s, {N} images')
