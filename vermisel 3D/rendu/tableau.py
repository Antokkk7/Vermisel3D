"""Textures du tableau noir : chargement, menu, aide, credits.  python tableau.py"""
import os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
ICI = os.path.dirname(os.path.abspath(__file__)); T = ICI + '/textures/'; W, H = 2400, 1272; rng = np.random.default_rng(5); random.seed(5)
F = lambda n, t: ImageFont.truetype(f'C:/Windows/Fonts/{n}.ttf', t)
BL, JA, RO, VE, BU = (236, 236, 226), (250, 222, 120), (244, 150, 140), (160, 224, 170), (160, 200, 240)
def nuage(k): return np.asarray(Image.fromarray(rng.random((H // k + 2, W // k + 2)).astype('float32')).resize((W, H), Image.BICUBIC))
def fond():
    n = nuage(260) * .55 + nuage(90) * .3 + nuage(30) * .15; tr = np.zeros((H, W), 'float32'); im = Image.new('L', (W, H)); d = ImageDraw.Draw(im)
    for _ in range(26): x, y, a = random.uniform(0, W), random.uniform(0, H), random.uniform(-.5, .5); l = random.uniform(200, 700); d.line((x, y, x + l * math.cos(a), y + l * math.sin(a)), fill=random.randint(20, 60), width=random.randint(50, 110))
    tr = np.asarray(im.filter(ImageFilter.GaussianBlur(28)), float) / 255; v = .75 + .5 * n + rng.normal(0, .03, (H, W)); a = np.array([26, 50, 40])[None, None] * v[..., None] + tr[..., None] * np.array([70, 78, 74]); return a
FOND = fond(); GR = np.clip(.35 + 1.1 * rng.random((H, W)) * (.55 + .9 * nuage(7)), 0, 1)
class Craie:
    def __init__(s): s.a = FOND.copy()
    def pose(s, m, c, force=1.0): m = np.asarray(m.filter(ImageFilter.GaussianBlur(1.3)), float) / 255; h = np.asarray(Image.fromarray((m * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(9)), float) / 255; k = np.clip(m * GR * 1.35 * force + h * .07, 0, 1)[..., None]; s.a = s.a * (1 - k) + np.array(c)[None, None] * k
    def texte(s, x, y, t, taille, c=BL, police='segoeprb', rot=0, ancre='la'):
        m = Image.new('L', (W, H)); d = ImageDraw.Draw(m); f = F(police, taille); d.text((x, y), t, font=f, fill=255, anchor=ancre); b = d.textbbox((x, y), t, font=f, anchor=ancre)
        if rot: m = m.rotate(rot, Image.BICUBIC, center=((b[0] + b[2]) / 2, (b[1] + b[3]) / 2))
        s.pose(m, c); return b
    def trait(s, P, c=BL, l=9):
        m = Image.new('L', (W, H)); d = ImageDraw.Draw(m); Q = []
        for a, b in zip(P, P[1:]):
            n = max(2, int(math.dist(a, b) / 14)); Q += [(a[0] + (b[0] - a[0]) * i / n + random.gauss(0, 1.2), a[1] + (b[1] - a[1]) * i / n + random.gauss(0, 1.2)) for i in range(n)]
        d.line(Q + [P[-1]], fill=255, width=l, joint='curve'); s.pose(m, c)
    def rond(s, x, y, r, c=BL, l=9, ry=None, a0=0, a1=365): ry = ry or r; s.trait([(x + r * math.cos(math.radians(a)), y + ry * math.sin(math.radians(a))) for a in range(a0, a1, 8)], c, l)
    def sauve(s, n): Image.fromarray(np.clip(s.a, 0, 255).astype('uint8')).save(f'{T}{n}.png')
def bonhomme(t, x, y, k=1.0, c=BL):
    p = lambda *q: [(x + a * k, y + b * k) for a, b in q]; t.rond(x, y, 42 * k, c); t.trait(p((-6, 42), (-26, 170)), c); t.trait(p((-10, 75), (60, 110), (105, 70)), c); t.trait(p((-10, 75), (-85, 95), (-115, 150)), c); t.trait(p((-26, 170), (50, 215), (30, 310), (62, 312)), c); t.trait(p((-26, 170), (-60, 250), (-150, 262), (-156, 236)), c)
    t.trait(p((-18, 58), (-80, 50), (-96, 130), (-36, 138)), c); [t.trait(p((-190 - 20 * i, 60 + 60 * i), (-270 - 26 * i, 60 + 60 * i)), c, 6) for i in range(3)]
def porte(t, x, y, k=1.0):
    p = lambda *q: [(x + a * k, y + b * k) for a, b in q]; t.trait(p((0, 0), (0, -420), (230, -420), (230, 0)), BL); t.trait(p((0, 0), (-110, 50), (-110, -390), (0, -420)), BL); t.rond(x - 88 * k, y - 165 * k, 10 * k, JA); t.trait(p((-150, 0), (-110, 0)), BL); t.trait(p((230, 0), (300, 0)), BL)
    t.trait(p((25, -545), (205, -545), (205, -460), (25, -460), (25, -545)), VE); t.texte(x + 115 * k, y - 503 * k, 'SORTIE', int(44 * k), VE, 'arialbd', ancre='mm')
def ciel(t, x, y):
    t.rond(x, y, 74, JA, a0=40, a1=325); t.rond(x + 46, y - 8, 58, JA, 8, a0=105, a1=262)
    for a, b, r in ((-190, 40, 16), (150, -40, 13), (190, 90, 18), (-120, -50, 11)): t.trait([(x + a - r, y + b), (x + a + r, y + b)], BL, 5); t.trait([(x + a, y + b - r), (x + a, y + b + r)], BL, 5)
if __name__ == '__main__':
    t = Craie(); t.texte(130, 60, 'Vermisel 3D', 250, BL); t.trait([(150, 455), (700, 440), (1420, 452)], JA, 12); t.texte(160, 470, 'Enfermé au collège un vendredi soir...', 66, BU, 'segoepr')
    t.trait([(1390, 1100), (2330, 1100)], BL, 7); bonhomme(t, 1640, 780, 1.0); ciel(t, 1850, 230)
    base = t.a.copy(); porte(t, 1990, 1100); t.texte(160, 590, 'Jouer', 150, JA); t.trait([(640, 710), (780, 705), (740, 672)], JA); t.trait([(780, 705), (740, 742)], JA); t.texte(160, 795, 'Comment jouer ?', 88); t.texte(160, 920, 'Paramètres', 88); t.texte(160, 1045, 'Crédits', 88); t.texte(2350, 1185, 'Quitter : touche Échap', 52, RO, 'segoepr', ancre='rm'); t.sauve('tableau_menu')
    t.a = base; t.texte(160, 700, 'Chargement...', 150, JA); t.texte(170, 940, 'Une production Antok', 62, BL, 'segoepr'); t.sauve('tableau_charge')
    t = Craie(); t.texte(130, 50, 'Comment jouer ?', 160, JA); t.trait([(150, 300), (1330, 290)], JA, 10)
    for i, (x, c) in enumerate((("Clique sur tout ce qui t'intrigue : objets, portes, papiers...", BL), ('Clique aussi pour faire avancer les textes.', BL), ("La flèche ramène à l'endroit précédent.", BL), ("L'ampoule, en haut à gauche, donne un indice quand elle s'allume.", JA), ("Une bêtise ? Pas grave, le jeu revient juste avant.", VE), ('Échap : quitter.  F11 : plein écran ou fenêtre.', RO))): t.rond(185, 402 + i * 132, 13, c, 12); t.texte(240, 358 + i * 132, x, 60, c, 'segoepr')
    t.sauve('tableau_aide')
    t = Craie(); t.texte(130, 50, 'Crédits', 160, JA); t.trait([(150, 300), (760, 290)], JA, 10)
    for i, (a, b) in enumerate((('Développement', 'Alexis'), ('Production', 'Antok'), ('Moteur', 'SEGMent - IUT Tarbes'), ('Musiques libres (CC0)', 'nene, Fupi, Cleyton Kauffman, iamoneabe,\nYoiyami, artisticdude, qubodup'))): t.texte(170, 370 + i * 190, a, 52, BU, 'segoepr'); t.texte(170, 435 + i * 190, b, 82 if i < 3 else 54)
    t.sauve('tableau_credits')
    t = Craie(); t.texte(130, 50, 'Paramètres', 160, JA); t.trait([(150, 300), (1010, 290)], JA, 10)   # les reglages sont dessines par le moteur : voir Parametres.cs
    t.texte(1200, 950, "La touche F11 passe du plein écran à la fenêtre.", 52, BU, 'segoepr', ancre='mm'); t.texte(1200, 1040, "En fenêtre, tire sur un bord pour changer la taille.", 52, BU, 'segoepr', ancre='mm'); t.sauve('tableau_parametres')
    o = Image.open(ICI + '/../originaux/UI/TitleLoading.png').convert('RGB').crop((1240, 440, 1560, 721)).resize((960, 843), Image.LANCZOS); p = Image.new('RGB', (1060, 1100), (238, 234, 222)); p.paste(o, (50, 50)); p.save(T + 'photo_equipe.png'); print('ok')
