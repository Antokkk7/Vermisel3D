"""Textures lisibles en jeu (indices, affiches). Usage : python textures.py"""
import os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ICI = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(ICI, 'textures')
F = lambda n, s: ImageFont.truetype(f'C:/Windows/Fonts/{n}.ttf', s)
random.seed(7)

def papier(w, h, c, grain=5):
    im = Image.new('RGB', (w, h), c)
    n = Image.effect_noise((w, h), grain * 4).convert('L')
    return Image.blend(im, Image.merge('RGB', [n] * 3), .06)

def postit():
    im = papier(700, 700, (250, 221, 92)); d = ImageDraw.Draw(im); f = F('segoeprb', 58); g = F('segoepr', 50)
    d.text((45, 40), 'Cadenas du sac :', font=f, fill=(30, 40, 90))
    for i, t in enumerate(['l\'heure de la', 'dernière sonnerie', 'du vendredi !']): d.text((45, 170 + i * 88), t, font=g, fill=(30, 40, 90))
    d.line((45, 500, 470, 492), fill=(180, 40, 40), width=7)
    d.text((45, 540), '(ne plus oublier...)', font=F('segoepr', 38), fill=(120, 60, 50)); im.save(f'{OUT}/postit.png')

def horaires():
    im = papier(1000, 1400, (240, 238, 228)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 1000, 170), fill=(28, 74, 110)); d.text((500, 85), 'HORAIRES DES SONNERIES', font=F('arialbd', 60), fill='white', anchor='mm')
    L = [('Jour', 'Début', 'Midi', 'Fin'), ('Lundi', '8h25', '12h00', '16h30'), ('Mardi', '8h25', '12h15', '17h25'), ('Mercredi', '8h25', '-', '12h30'), ('Jeudi', '9h20', '12h15', '16h45'), ('Vendredi', '8h25', '12h00', '17h35')]
    for i, r in enumerate(L):
        y = 215 + i * 165
        if i % 2: d.rectangle((40, y, 960, y + 165), fill=(219, 226, 228))
        for x, t in zip((60, 380, 580, 780), r): d.text((x, y + 82), t, font=F('arialbd' if i == 0 or x == 60 else 'arial', 56), fill=(25, 35, 50), anchor='lm')
    d.rectangle((40, 215, 960, 215 + 165 * 6), outline=(28, 74, 110), width=5)
    d.text((500, 1290), 'Le collège ferme ses portes à 19h.', font=F('arial', 42), fill=(150, 40, 40), anchor='mm'); im.save(f'{OUT}/horaires.png')

def telephone():
    im = Image.new('RGB', (540, 1140), (4, 5, 8)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((130, 440, 400, 570), 26, outline=(230, 230, 235), width=9); d.rounded_rectangle((406, 480, 422, 530), 6, fill=(230, 230, 235))
    d.rounded_rectangle((148, 458, 172, 552), 8, fill=(235, 40, 40)); d.text((270, 650), '0 %', font=F('arialbd', 84), fill=(235, 60, 60), anchor='mm')
    d.text((270, 760), 'Batterie vide', font=F('arial', 46), fill=(170, 175, 185), anchor='mm'); im.save(f'{OUT}/telephone.png')

def ecran():
    im = Image.new('RGB', (1280, 720), (6, 10, 18)); d = ImageDraw.Draw(im)
    d.text((640, 330), 'Aucun signal', font=F('arial', 64), fill=(90, 130, 170), anchor='mm'); d.text((640, 420), "vérifiez l'unité centrale", font=F('arial', 44), fill=(60, 90, 120), anchor='mm'); im.save(f'{OUT}/ecran.png')

def ecran_ok():
    im = Image.new('RGB', (1280, 720), (24, 66, 104)); d = ImageDraw.Draw(im)
    for y in range(720): d.line((0, y, 1280, y), fill=(20 + y // 26, 60 + y // 14, 98 + y // 9))
    d.rounded_rectangle((330, 190, 1220, 600), 14, fill=(238, 241, 245)); d.rectangle((330, 204, 1220, 262), fill=(36, 92, 150)); d.text((360, 233), 'Messagerie du collège', font=F('arialbd', 38), fill='white', anchor='lm')
    d.rounded_rectangle((370, 310, 1180, 400), 10, fill=(214, 226, 240)); d.text((400, 355), 'M. le Directeur          en ligne', font=F('arialbd', 40), fill=(30, 50, 80), anchor='lm'); d.ellipse((1120, 340, 1150, 370), fill=(40, 180, 80))
    d.rounded_rectangle((370, 440, 760, 540), 10, fill=(40, 140, 80)); d.text((565, 490), 'Écrire', font=F('arialbd', 44), fill='white', anchor='mm'); d.rectangle((0, 672, 1280, 720), fill=(16, 26, 40)); d.text((1250, 696), '23:52', font=F('arial', 32), fill='white', anchor='rm'); im.save(f'{OUT}/ecran_ok.png')

def etiq_carton():
    im = papier(1000, 500, (236, 232, 218)); d = ImageDraw.Draw(im); d.rectangle((14, 14, 986, 486), outline=(180, 40, 40), width=10)
    d.text((500, 150), 'SALLE INFO', font=F('impact', 150), fill=(30, 40, 70), anchor='mm'); d.text((500, 320), 'vieux PC', font=F('segoeprb', 66), fill=(30, 40, 90), anchor='mm'); im.save(f'{OUT}/carton.png')

def repas():
    im = papier(680, 300, (250, 221, 92)); d = ImageDraw.Draw(im); d.text((340, 90), 'Repas de M. Ratio', font=F('segoeprb', 56), fill=(30, 40, 90), anchor='mm'); d.text((340, 200), 'PAS TOUCHE !!', font=F('segoeprb', 64), fill=(180, 40, 40), anchor='mm'); im.save(f'{OUT}/repas.png')

def miaou():
    """etiquette de la canette, a enrouler : le devant est au milieu"""
    im = Image.new('RGB', (1800, 560), (226, 92, 120)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 1800, 60), fill=(250, 236, 214)); d.rectangle((0, 500, 1800, 560), fill=(250, 236, 214)); n = (52, 34, 60)
    for x in (0, 900, 1800):
        d.text((x, 150), 'MIAOU', font=F('impact', 150), fill=(255, 248, 232), anchor='mm', stroke_width=6, stroke_fill=n); d.ellipse((x - 105, 262, x + 105, 430), fill=n); [d.polygon([(x + s * 100, 330), (x + s * 92, 215), (x + s * 28, 270)], fill=n) for s in (-1, 1)]; [d.ellipse((x + s * 45 - 22, 318, x + s * 45 + 22, 356), fill=(170, 230, 90)) for s in (-1, 1)]; [d.ellipse((x + s * 45 - 5, 318, x + s * 45 + 5, 356), fill=n) for s in (-1, 1)]; d.polygon([(x - 12, 372), (x + 12, 372), (x, 388)], fill=(240, 150, 160)); d.text((x, 462), 'pour chat', font=F('segoeprb', 50), fill=(255, 248, 232), anchor='mm')
    im.save(f'{OUT}/miaou.png')

def etiquette(nom, txt, w, h, bg, fg, s, font='arialbd'):
    im = Image.new('RGB', (w, h), bg); d = ImageDraw.Draw(im); d.multiline_text((w / 2, h / 2), txt, font=F(font, s), fill=fg, anchor='mm', align='center', spacing=14); im.save(f'{OUT}/{nom}.png')

def affiches():
    P = [('CLUB\nDANSE', (190, 60, 90)), ('DON DU\nSANG', (200, 50, 45)), ('THÉÂTRE\nle 12 mai', (60, 70, 140)), ('TOURNOI\nDE FOOT', (40, 120, 70)), ('CLUB\nINFO', (30, 100, 120))]
    for i, (t, c) in enumerate(P):
        im = papier(500, 700, c); d = ImageDraw.Draw(im); d.multiline_text((250, 230), t, font=F('impact', 100), fill=(245, 240, 225), anchor='mm', align='center')
        for k in range(5): d.rectangle((70, 420 + k * 42, random.randint(260, 430), 434 + k * 42), fill=(235, 225, 210))
        im.save(f'{OUT}/affiche{i}.png')

def horloge():
    import math
    im = Image.new('RGB', (600, 600), (238, 236, 226)); d = ImageDraw.Draw(im)
    for h in range(12):
        a = math.radians(h * 30 - 90); d.text((300 + 230 * math.cos(a), 300 + 230 * math.sin(a)), str(h or 12), font=F('arialbd', 58), fill=(25, 25, 30), anchor='mm')
    for ang, l, w in ((22.3 * 30, 130, 16), (18 * 6, 200, 10)):
        a = math.radians(ang - 90); d.line((300, 300, 300 + l * math.cos(a), 300 + l * math.sin(a)), fill=(15, 15, 20), width=w)
    d.ellipse((286, 286, 314, 314), fill=(160, 30, 30)); im.save(f'{OUT}/horloge.png')

# ---------------------------------------------------------------- la suite : morse, coffre, plan d'evacuation, tableau electrique
MORSE = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ', '.- -... -.-. -.. . ..-. --. .... .. .--- -.- .-.. -- -. --- .--. --.- .-. ... - ..- ...- .-- -..- -.-- --..'.split()))
def morse():
    im = papier(900, 1200, (236, 232, 216)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 900, 190), fill=(24, 84, 104)); d.text((450, 66), 'CLUB RADIO', font=F('impact', 88), fill=(245, 240, 225), anchor='mm'); d.text((450, 148), "L'alphabet morse", font=F('arialbd', 44), fill=(245, 214, 120), anchor='mm')
    for i, (l, m) in enumerate(MORSE.items()):
        x, y = 50 + i // 9 * 285, 250 + i % 9 * 88; d.text((x, y), l, font=F('arialbd', 62), fill=(150, 40, 40), anchor='lm'); x += 78
        for c in m: k = 14 if c == '.' else 38; d.rounded_rectangle((x, y - 7, x + k, y + 7), 7, fill=(25, 30, 45)); x += k + 11
    d.line((40, 1050, 860, 1050), fill=(24, 84, 104), width=4); d.text((450, 1090), 'En danger ? Trois lettres suffisent,', font=F('segoeprb', 38), fill=(30, 40, 90), anchor='mm'); d.text((450, 1146), 'le monde entier les connaît.', font=F('segoeprb', 38), fill=(30, 40, 90), anchor='mm'); im.save(f'{OUT}/morse.png')
def ratio():
    im = papier(900, 1200, (250, 221, 92)); d = ImageDraw.Draw(im); e = (30, 40, 90); d.text((450, 100), 'CODE DU COFFRE', font=F('segoeprb', 82), fill=(180, 40, 40), anchor='mm'); d.text((450, 200), '(pour ceux qui savent compter)', font=F('segoepr', 42), fill=e, anchor='mm'); d.line((80, 262, 820, 254), fill=(180, 40, 40), width=6)
    for i, (a, b) in enumerate((('1.', 'les yaourts du frigo'), ('2.', 'les ballons de la cour'), ('3.', 'yaourts + ballons'), ('4.', 'yaourts × ballons'))): d.text((70, 370 + i * 135), a, font=F('segoeprb', 62), fill=(180, 40, 40), anchor='lm'); d.text((160, 370 + i * 135), b, font=F('segoeprb', 58), fill=e, anchor='lm')
    d.text((450, 935), 'Tout à la suite : 5 chiffres.', font=F('segoepr', 48), fill=e, anchor='mm'); d.text((820, 1085), 'M. Ratio, maths', font=F('segoeprb', 54), fill=e, anchor='rm'); im.save(f'{OUT}/ratio.png')
def rappel():
    im = papier(900, 1200, (238, 236, 228)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 900, 220), fill=(170, 34, 34)); d.text((450, 112), 'RAPPEL', font=F('impact', 150), fill=(250, 244, 230), anchor='mm'); n = (30, 34, 46)
    for t, y, f, s_, c in (('TABLEAU ÉLECTRIQUE', 320, 'arialbd', 66, n), ('du local d\'entretien', 392, 'arial', 50, n), ('NE TOUCHEZ À RIEN !', 520, 'arialbd', 74, (170, 34, 34)), ("L'an dernier, tous les rideaux", 660, 'arial', 52, n), ('de fer se sont baissés.', 728, 'arial', 52, n), ('Impossible de les rouvrir', 830, 'arial', 52, n), ('avant le lundi matin...', 898, 'arial', 52, n), ('La direction', 1070, 'segoeprb', 60, (30, 40, 110))): d.text((450, y), t, font=F(f, s_), fill=c, anchor='mm')
    im.save(f'{OUT}/rappel.png')
def perdu():
    im = papier(900, 1200, (224, 232, 236)); d = ImageDraw.Draw(im); d.text((450, 170), 'PERDU', font=F('impact', 210), fill=(30, 60, 110), anchor='mm')
    for i, t in enumerate(('mes gants,', 'ma lampe,', 'ma patience.')): d.text((450, 430 + i * 150), t, font=F('segoeprb', 92), fill=(30, 40, 90), anchor='mm')
    d.text((450, 960), 'Regarder dans la cour ?', font=F('segoepr', 56), fill=(120, 60, 50), anchor='mm'); d.text((820, 1100), 'Le gardien', font=F('segoeprb', 62), fill=(30, 40, 90), anchor='rm'); im.save(f'{OUT}/perdu.png')
def cantine():
    im = papier(900, 1200, (244, 240, 226)); d = ImageDraw.Draw(im); d.text((450, 130), 'CANTINE', font=F('impact', 170), fill=(40, 110, 70), anchor='mm')
    for i, t in enumerate(('Lundi : vermicelles', 'Mardi : vermicelles', 'Jeudi : vermicelles', 'Vendredi : surprise', '(vermicelles)')): d.text((450, 370 + i * 150), t, font=F('arialbd', 72), fill=(40, 44, 50), anchor='mm')
    im.save(f'{OUT}/cantine.png')
def plan():
    im = papier(1000, 1400, (240, 240, 234)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 1000, 170), fill=(8, 120, 52)); d.text((500, 85), "PLAN D'ÉVACUATION", font=F('arialbd', 78), fill='white', anchor='mm'); m = (52, 58, 70); v = (20, 160, 70)
    for x0, y0, x1, y1, t in ((70, 1000, 330, 1230, 'ESCALIER'), (400, 1130, 640, 1230, 'SPORT'), (70, 760, 270, 930, 'CDI'), (740, 830, 930, 1230, 'COUR'), (420, 560, 640, 760, 'CANTINE'), (70, 240, 270, 440, 'CHIMIE'), (70, 500, 270, 690, 'ARTS'), (420, 240, 640, 390, 'LOCAL')): d.rectangle((x0, y0, x1, y1), fill=(222, 226, 228), outline=m, width=8); d.text(((x0 + x1) / 2, (y0 + y1) / 2), t, font=F('arialbd', 38), fill=m, anchor='mm')
    d.rectangle((40, 210, 960, 1260), outline=m, width=14); P = [(250, 1065), (690, 1065), (690, 815), (345, 815), (345, 475), (900, 475)]; d.line(P, fill=v, width=26, joint='curve'); [d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=v) for x, y in P]
    d.ellipse((222, 1037, 278, 1093), fill=(200, 40, 40)); d.rectangle((845, 405, 980, 545), fill=(8, 120, 52)); d.text((912, 475), 'SORTIE', font=F('arialbd', 34), fill='white', anchor='mm')
    d.ellipse((70, 1296, 106, 1332), fill=(200, 40, 40)); d.text((124, 1314), 'Vous êtes ici', font=F('arial', 40), fill=m, anchor='lm'); d.line((480, 1314, 570, 1314), fill=v, width=20); d.text((590, 1314), 'Chemin à suivre', font=F('arial', 40), fill=m, anchor='lm'); im.save(f'{OUT}/plan.png')
def corrige():
    im = papier(1000, 1360, (206, 172, 112)); d = ImageDraw.Draw(im); d.rectangle((90, 200, 910, 640), fill=(240, 236, 222), outline=(90, 70, 40), width=5); d.text((500, 290), 'Contrôle de maths', font=F('segoeprb', 74), fill=(30, 40, 90), anchor='mm'); d.text((500, 400), 'de lundi', font=F('segoeprb', 74), fill=(30, 40, 90), anchor='mm'); d.text((500, 540), 'LE CORRIGÉ', font=F('arialbd', 96), fill=(30, 34, 46), anchor='mm')
    t = Image.new('RGBA', (900, 220)); q = ImageDraw.Draw(t); q.rounded_rectangle((8, 8, 892, 212), 20, outline=(180, 30, 30, 235), width=14); q.text((450, 110), 'CONFIDENTIEL', font=F('impact', 140), fill=(180, 30, 30, 235), anchor='mm'); t = t.rotate(13, Image.BICUBIC, expand=True); im.paste(t, (50, 790), t); im.save(f'{OUT}/corrige.png')
def disjoncteurs():
    im = Image.new('RGB', (1600, 260), (240, 196, 30)); d = ImageDraw.Draw(im); d.rectangle((10, 10, 1590, 250), outline=(20, 20, 20), width=8); d.text((800, 86), 'OUVERTURE GÉNÉRALE DES PORTES', font=F('arialbd', 80), fill=(20, 20, 20), anchor='mm'); d.text((800, 186), 'exactement 56 A, ni plus ni moins', font=F('arialbd', 62), fill=(150, 20, 20), anchor='mm'); im.save(f'{OUT}/disjoncteurs.png')

# ---------------------------------------------------------------- les nouvelles salles : hall, 2nd etage, CDI, chimie, arts plastiques, cantine
SYMB = """H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po At Rn
Fr Ra Ac Th Pa U Np Pu Am Cm Bk Cf Es Fm Md No Lr Rf Db Sg Bh Hs Mt Ds Rg Cn Nh Fl Mc Lv Ts Og""".split()
def periodique():
    """les 118 elements : colonnes et lignes calculees a partir du numero"""
    im = papier(2000, 1180, (240, 238, 228)); d = ImageDraw.Draw(im); n = (28, 32, 44); d.rectangle((0, 0, 2000, 120), fill=(40, 60, 96)); d.text((1000, 60), 'TABLEAU PÉRIODIQUE DES ÉLÉMENTS', font=F('arialbd', 68), fill='white', anchor='mm')
    def case(z):
        if z in (57, 89): return None
        if 58 <= z <= 71: return z - 55, 8.4
        if 90 <= z <= 103: return z - 87, 9.4
        for l, (a, b) in enumerate(((1, 2), (3, 10), (11, 18), (19, 36), (37, 54), (55, 86), (87, 118))):
            if a <= z <= b: k = z - a; c = k if k < (1 if l == 0 else 2) else 17 - (b - z); return c, l
    CO = {'alc': (238, 170, 150), 'ter': (240, 206, 140), 'tra': (196, 206, 224), 'pau': (186, 214, 190), 'non': (244, 232, 150), 'gaz': (206, 186, 226), 'lan': (226, 200, 206)}
    for z, s in enumerate(SYMB, 1):
        c = case(z) or (2, 5 if z == 57 else 6); x, y = 46 + c[0] * 106, 146 + c[1] * 98; g = 'lan' if 57 <= z <= 71 or 89 <= z <= 103 else 'gaz' if c[0] == 17 else 'non' if z in (1, 6, 7, 8, 9, 15, 16, 17, 34, 35, 53) else 'alc' if c[0] == 0 else 'ter' if c[0] == 1 else 'tra' if c[0] < 12 else 'pau'
        d.rectangle((x, y, x + 102, y + 94), fill=CO[g], outline=n, width=2); d.text((x + 7, y + 3), str(z), font=F('arialbd', 30), fill=(150, 30, 30)); d.text((x + 54, y + 62), s, font=F('arialbd', 48), fill=n, anchor='mm')
    d.rectangle((420, 158, 1230, 300), outline=n, width=3); d.rectangle((440, 176, 540, 282), fill=CO['non'], outline=n, width=2); d.text((447, 178), '6', font=F('arialbd', 32), fill=(150, 30, 30)); d.text((492, 240), 'C', font=F('arialbd', 54), fill=n, anchor='mm')
    d.text((566, 206), 'en rouge : le numéro atomique', font=F('arial', 42), fill=(150, 30, 30), anchor='lm'); d.text((566, 256), 'en noir : le symbole', font=F('arial', 42), fill=n, anchor='lm'); im.save(f'{OUT}/periodique.png')
def notes_salles():
    e = (30, 40, 90); ro = (180, 40, 40)
    def note(nom, w, h, fond, L):
        im = papier(w, h, fond); d = ImageDraw.Draw(im); [d.text((w / 2, y), t, font=F(f, s), fill=c, anchor='mm') for t, y, f, s, c in L]; im.save(f'{OUT}/{nom}.png')
    note('note_cafe', 900, 900, (250, 221, 92), (('Armoire à produits', 110, 'segoeprb', 72, ro), ('Le code ? Mon carburant', 260, 'segoepr', 58, e), ('du matin :', 340, 'segoepr', 58, e), ('Ca  Fe', 520, 'segoeprb', 170, ro), ('(regardez au mur...)', 690, 'segoepr', 50, e), ('Mme Bécher', 810, 'segoeprb', 56, e)))
    note('note_reserve', 900, 900, (250, 221, 92), (('Réserve du CDI', 110, 'segoeprb', 78, ro), ("Le code est la cote", 270, 'segoepr', 60, e), ("de mon auteur préféré.", 350, 'segoepr', 60, e), ('Son nom ? Demandez', 500, 'segoeprb', 60, e), ('au cuisinier :', 580, 'segoeprb', 60, e), ("il l'écrit dans ma soupe !", 670, 'segoeprb', 60, e), ('La documentaliste', 810, 'segoepr', 50, ro)))
    note('note_livraison', 900, 900, (238, 236, 228), (('LIVRAISONS', 110, 'impact', 130, (170, 34, 34)), ('Code : peint sur ma toile,', 280, 'arialbd', 62, (30, 34, 46)), ('en salle', 360, 'arialbd', 62, (30, 34, 46)), ("d'arts plastiques.", 440, 'arialbd', 62, (30, 34, 46)), ('Comptez les côtés,', 610, 'segoeprb', 68, e), ('de gauche à droite.', 700, 'segoeprb', 68, e), ('Le chef', 820, 'segoeprb', 52, e)))
    note('note_meuble', 1200, 260, (225, 215, 180), (('LES CONTRAIRES DU TABLEAU', 90, 'arialbd', 70, (35, 30, 28)), ('dans le même ordre', 185, 'segoeprb', 58, ro)))
    im = Image.new('RGB', (900, 560), (214, 220, 228)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 900, 130), fill=(32, 74, 130)); d.text((450, 66), 'COLLÈGE VERMISEL', font=F('arialbd', 68), fill='white', anchor='mm'); d.rectangle((50, 180, 290, 500), fill=(150, 170, 190)); d.ellipse((115, 220, 225, 340), fill=(90, 72, 60)); d.pieslice((70, 350, 270, 620), 180, 360, fill=(60, 80, 110)); d.rectangle((50, 500, 290, 560), fill=(214, 220, 228)); d.text((590, 230), 'M. RATIO', font=F('arialbd', 84), fill=(30, 38, 54), anchor='mm'); d.text((590, 330), 'Mathématiques', font=F('arial', 58), fill=(60, 70, 90), anchor='mm'); d.text((590, 450), 'SALLE DES PROFS', font=F('arialbd', 52), fill=(170, 40, 40), anchor='mm'); im.save(f'{OUT}/badge.png')
def catalogue():
    im = papier(1500, 1960, (240, 236, 222)); d = ImageDraw.Draw(im); n = (30, 34, 46); d.text((750, 120), 'CATALOGUE DU CDI', font=F('arialbd', 104), fill=(24, 84, 74), anchor='mm'); d.text((750, 220), 'Romans, classés par auteur', font=F('arial', 58), fill=(90, 96, 106), anchor='mm'); d.rectangle((90, 290, 1410, 390), fill=(24, 84, 74)); d.text((130, 340), 'AUTEUR', font=F('arialbd', 60), fill='white', anchor='lm'); d.text((1370, 340), 'COTE', font=F('arialbd', 60), fill='white', anchor='rm')
    for i, (a, b) in enumerate((('CAMUS', 2940), ('DUMAS', 3107), ('HUGO', 4482), ('LEBLANC', 5036), ('PERRAULT', 6215), ('SAND', 7390), ('VERNE', 8427), ('VOLTAIRE', 8853), ('ZOLA', 9164))):
        y = 400 + i * 160
        if i % 2: d.rectangle((90, y, 1410, y + 160), fill=(222, 226, 214))
        d.text((130, y + 80), a, font=F('arialbd', 84), fill=n, anchor='lm'); d.text((1370, y + 80), str(b), font=F('consolab', 96), fill=(150, 40, 40), anchor='rm')
    d.rectangle((90, 290, 1410, 1840), outline=(24, 84, 74), width=6); im.save(f'{OUT}/catalogue.png')
# le cercle chromatique : deux couleurs en face l'une de l'autre sont "contraires"
COULEURS = (('ROUGE', (200, 28, 24)), ('ORANGE', (236, 120, 16)), ('JAUNE', (246, 214, 30)), ('VERT', (36, 150, 60)), ('BLEU', (24, 74, 190)), ('VIOLET', (112, 40, 150)))
def cercle():
    import math
    im = papier(1200, 1400, (242, 240, 232)); d = ImageDraw.Draw(im); n = (30, 34, 46); d.text((600, 90), 'LE CERCLE DES COULEURS', font=F('arialbd', 76), fill=n, anchor='mm')
    for i, (t, c) in enumerate(COULEURS):
        a = -120 + i * 60; d.pieslice((110, 180, 1090, 1160), a, a + 60, fill=c, outline=(242, 240, 232), width=10); m = math.radians(a + 30); d.text((600 + 335 * math.cos(m), 670 + 335 * math.sin(m)), t, font=F('arialbd', 58), fill=n if t in ('JAUNE', 'ORANGE') else 'white', anchor='mm')
    d.ellipse((430, 500, 770, 840), fill=(242, 240, 232)); d.text((600, 1240), 'Deux couleurs face à face', font=F('segoeprb', 62), fill=(30, 40, 90), anchor='mm'); d.text((600, 1325), 'sont des couleurs contraires.', font=F('segoeprb', 62), fill=(30, 40, 90), anchor='mm'); im.save(f'{OUT}/cercle.png')
def peinture(im, r):   # coups de pinceau : petites touches de la couleur du dessous
    import math
    d = ImageDraw.Draw(im); px = im.copy().load(); w, h = im.size
    for _ in range(w * h // 90):
        x, y = r.randrange(w), r.randrange(h); k = r.randint(-14, 14); a = r.uniform(.2, .9); l = r.randint(8, 20); d.line((x, y, x + l * math.cos(a), y + l * math.sin(a)), fill=tuple(max(0, min(255, v + k)) for v in px[x, y]), width=r.randint(3, 6))
    return im.filter(ImageFilter.GaussianBlur(.8))
def nature():
    r = random.Random(11); im = Image.new('RGB', (1600, 1000), (112, 118, 122)); d = ImageDraw.Draw(im); [d.line((0, y, 1600, y), fill=(96 + y // 16, 102 + y // 16, 108 + y // 18)) for y in range(620)]; d.rectangle((0, 620, 1600, 1000), fill=(150, 136, 116)); d.rectangle((0, 612, 1600, 632), fill=(96, 84, 70))
    for x in (330, 800, 1270): d.ellipse((x - 220, 745, x + 250, 835), fill=(98, 88, 76))
    def fruit(x, y, a, b, c): [d.ellipse((x - a * q + a * .22 * (1 - q) * -1, y - b * q - b * .25 * (1 - q), x + a * q - a * .22 * (1 - q), y + b * q - b * .25 * (1 - q)), fill=tuple(min(255, int(v * (.62 + .55 * (1 - q)) + 40 * (1 - q) ** 2)) for v in c)) for q in [1 - i / 40 for i in range(38)]]
    fruit(330, 620, 200, 172, (225, 34, 26)); [d.polygon([(330, 470), (330 + a, 440 + b), (330 + a * .5, 486)], fill=(40, 110, 44)) for a, b in ((-110, 0), (-60, -46), (30, -58), (104, -20), (80, 40))]
    fruit(800, 640, 235, 150, (255, 222, 30)); d.polygon([(1015, 610), (1078, 640), (1015, 676)], fill=(226, 190, 26)); d.polygon([(585, 615), (548, 640), (585, 668)], fill=(210, 176, 24))
    fruit(1270, 620, 185, 182, (255, 126, 10)); d.ellipse((1252, 446, 1290, 470), fill=(70, 92, 30)); d.polygon([(1280, 452), (1400, 392), (1360, 470)], fill=(52, 124, 46)); im = peinture(im, r); d = ImageDraw.Draw(im)
    d.text((1560, 960), 'Vermi-Cézanne', font=F('segoeprb', 46), fill=(60, 44, 36), anchor='rm'); im.save(f'{OUT}/nature.png')
def toile():
    """ce que le revelateur fait apparaitre : 3, 6, 4 et 8 cotes"""
    import math
    im = Image.new('RGB', (1600, 1000), (228, 224, 212)); r = random.Random(4); d = ImageDraw.Draw(im); [d.ellipse((x - q, y - q * .7, x + q, y + q * .7), fill=(216, 214, 222)) for x, y, q in ((330, 480, 300), (800, 560, 340), (1290, 470, 310), (560, 700, 220), (1060, 320, 220))]; im = im.filter(ImageFilter.GaussianBlur(50)); d = ImageDraw.Draw(im)
    for i, n in enumerate((3, 6, 4, 8)):
        x, y = 230 + i * 380, 500 + (20 if n == 3 else 0); q = 160 if n != 3 else 185; a0 = {3: -90, 6: 0, 4: 45, 8: 22.5}[n]; P = [(x + q * math.cos(math.radians(a0 + 360 * k / n)), y + q * math.sin(math.radians(a0 + 360 * k / n))) for k in range(n)]; d.line(P + P[:2], fill=(74, 44, 150), width=30, joint='curve')
    for _ in range(26): x = r.randint(80, 1520); y = r.randint(640, 720); d.line((x, y, x, y + r.randint(40, 200)), fill=(170, 160, 204), width=r.randint(3, 7))
    im = im.filter(ImageFilter.GaussianBlur(1.6)); d = ImageDraw.Draw(im); im.save(f'{OUT}/toile.png')
def camion():
    im = Image.new('RGB', (2000, 700), (236, 226, 200)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 2000, 60), fill=(190, 40, 34)); d.rectangle((0, 640, 2000, 700), fill=(190, 40, 34)); d.text((1000, 260), 'VERMICELLES', font=F('impact', 270), fill=(190, 40, 34), anchor='mm'); d.text((1000, 500), 'EXPRESS   livraison de nuit', font=F('segoeprb', 100), fill=(60, 44, 36), anchor='mm'); im.save(f'{OUT}/camion.png')
def panneau_escalier():
    """le panneau suspendu du couloir : l'escalier est derriere le joueur (fleche de demi-tour)"""
    im = Image.new('RGB', (1200, 420), (32, 44, 66)); d = ImageDraw.Draw(im); c, j = (235, 235, 235), (245, 214, 120); d.rectangle((14, 14, 1185, 405), outline=c, width=8)
    d.arc((90, 80, 290, 280), 180, 360, fill=j, width=38); d.line((271, 178, 271, 340), fill=j, width=38); d.line((109, 178, 109, 262), fill=j, width=38); d.polygon([(40, 250), (178, 250), (109, 350)], fill=j)
    d.text((360, 140), 'ESCALIER', font=F('arialbd', 150), fill=c, anchor='lm'); d.text((364, 300), 'vers le 2nd étage', font=F('arialbd', 92), fill=j, anchor='lm'); im.save(f'{OUT}/versescalier.png')
def panneaux_salles():
    panneau_escalier(); etiquette('versrdc', 'REZ-DE-CHAUSSÉE \u25bc', 1100, 240, (32, 44, 66), (235, 235, 235), 90)
    m, c = (32, 44, 66), (235, 235, 235); j, n = (240, 196, 30), (20, 20, 20)
    etiquette('cdi', 'CDI', 700, 300, m, c, 170); etiquette('chimie', 'CHIMIE', 700, 260, m, c, 130); etiquette('arts', 'ARTS\nPLASTIQUES', 700, 300, m, c, 96); etiquette('cantinep', 'CANTINE', 700, 260, m, c, 120); [etiquette(b, b.upper(), 500, 200, m, c, 120) for b in ('b210', 'b211', 'b212')]; etiquette('escalier', 'ESCALIER', 700, 240, m, c, 110)
    etiquette('aile', 'CHIMIE - ARTS\nCANTINE', 800, 300, m, c, 96); etiquette('panne', 'EN PANNE', 700, 420, j, n, 130); etiquette('badgeobl', 'BADGE\nOBLIGATOIRE', 700, 300, j, n, 86); etiquette('revelateur', 'RÉVÉLATEUR\nencre invisible', 700, 400, (238, 236, 246), (74, 44, 150), 82); etiquette('interdit2', 'NE RIEN\nMÉLANGER !', 700, 300, j, n, 96)
    im = Image.new('RGB', (900, 1000), m); d = ImageDraw.Draw(im); d.text((450, 90), 'COLLÈGE VERMISEL', font=F('arialbd', 70), fill=c, anchor='mm')
    for y, a, L in ((190, '2', ('Salles B201 ~ B212', 'Salle des professeurs')), (450, '1', ('Salles B101 ~ B108', '')), (710, '0', ('Scolarité, labo, CDI,', 'cour, cantine'))): d.rectangle((50, y, 850, y + 236), fill=(46, 62, 90)); d.text((130, y + 118), a, font=F('arialbd', 170), fill=(245, 214, 120), anchor='mm'); [d.text((230, y + 118 + (i - (len(L) - 1) / 2) * 80), t, font=F('arialbd', 54), fill=c, anchor='lm') for i, t in enumerate(L)]
    t = Image.new('RGBA', (380, 108), (240, 196, 30, 255)); q = ImageDraw.Draw(t); q.rectangle((6, 6, 373, 101), outline=n, width=5); q.text((190, 54), 'TRAVAUX', font=F('arialbd', 66), fill=n, anchor='mm'); t = t.rotate(9, Image.BICUBIC, expand=True); im.paste(t, (430, 562), t)   # l'etiquette collee sur le 1er etage
    im.save(f'{OUT}/etages.png')

if __name__ == '__main__':
    postit(); horaires(); telephone(); ecran(); ecran_ok(); etiq_carton(); repas(); miaou(); affiches(); horloge()
    etiquette('sortie', 'SORTIE', 700, 240, (8, 120, 52), (235, 255, 240), 150)
    etiquette('profs', 'SALLE DES\nPROFESSEURS', 700, 300, (32, 44, 66), (235, 235, 235), 88)
    etiquette('cour', 'COUR', 500, 200, (32, 44, 66), (235, 235, 235), 120)
    etiquette('consigne', 'MOT DE PASSE EN HEXADÉCIMAL\n4 lettres = 8 chiffres', 1200, 240, (225, 215, 180), (35, 30, 28), 68)
    etiquette('danger', 'NE PAS TOUCHER\nSANS GANTS', 700, 300, (240, 196, 30), (20, 20, 20), 64)
    morse(); ratio(); rappel(); perdu(); cantine(); plan(); corrige(); disjoncteurs()
    etiquette('local', "LOCAL\nD'ENTRETIEN", 700, 300, (32, 44, 66), (235, 235, 235), 92)
    etiquette('sport', 'LOCAL\nSPORT', 500, 200, (32, 44, 66), (235, 235, 235), 78); etiquette('rangez', 'RANGEZ LE MATÉRIEL !', 1000, 360, (240, 196, 30), (20, 20, 20), 82)
    etiquette('interdit', 'NE TOUCHEZ\nÀ RIEN !', 700, 300, (240, 196, 30), (20, 20, 20), 96)
    etiquette('fleches', '5 FLÈCHES : SUIS LE PLAN !', 1000, 170, (225, 215, 180), (35, 30, 28), 66)
    periodique(); notes_salles(); catalogue(); cercle(); nature(); toile(); camion(); panneaux_salles()
