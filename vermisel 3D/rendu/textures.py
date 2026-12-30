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
    for x0, y0, x1, y1, t in ((70, 1000, 330, 1230, 'B12'), (400, 1130, 640, 1230, 'B11'), (70, 760, 270, 930, 'WC'), (740, 830, 930, 1230, 'COUR'), (420, 560, 640, 760, 'PROFS'), (70, 240, 270, 690, 'CDI'), (420, 240, 640, 390, 'LOCAL')): d.rectangle((x0, y0, x1, y1), fill=(222, 226, 228), outline=m, width=8); d.text(((x0 + x1) / 2, (y0 + y1) / 2), t, font=F('arialbd', 46), fill=m, anchor='mm')
    d.rectangle((40, 210, 960, 1260), outline=m, width=14); P = [(250, 1065), (690, 1065), (690, 815), (345, 815), (345, 475), (900, 475)]; d.line(P, fill=v, width=26, joint='curve'); [d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=v) for x, y in P]
    d.ellipse((222, 1037, 278, 1093), fill=(200, 40, 40)); d.rectangle((845, 405, 980, 545), fill=(8, 120, 52)); d.text((912, 475), 'SORTIE', font=F('arialbd', 34), fill='white', anchor='mm')
    d.ellipse((70, 1296, 106, 1332), fill=(200, 40, 40)); d.text((124, 1314), 'Vous êtes ici', font=F('arial', 40), fill=m, anchor='lm'); d.line((480, 1314, 570, 1314), fill=v, width=20); d.text((590, 1314), 'Chemin à suivre', font=F('arial', 40), fill=m, anchor='lm'); im.save(f'{OUT}/plan.png')
def corrige():
    im = papier(1000, 1360, (206, 172, 112)); d = ImageDraw.Draw(im); d.rectangle((90, 200, 910, 640), fill=(240, 236, 222), outline=(90, 70, 40), width=5); d.text((500, 290), 'Contrôle de maths', font=F('segoeprb', 74), fill=(30, 40, 90), anchor='mm'); d.text((500, 400), 'de lundi', font=F('segoeprb', 74), fill=(30, 40, 90), anchor='mm'); d.text((500, 540), 'LE CORRIGÉ', font=F('arialbd', 96), fill=(30, 34, 46), anchor='mm')
    t = Image.new('RGBA', (900, 220)); q = ImageDraw.Draw(t); q.rounded_rectangle((8, 8, 892, 212), 20, outline=(180, 30, 30, 235), width=14); q.text((450, 110), 'CONFIDENTIEL', font=F('impact', 140), fill=(180, 30, 30, 235), anchor='mm'); t = t.rotate(13, Image.BICUBIC, expand=True); im.paste(t, (50, 790), t); im.save(f'{OUT}/corrige.png')
def disjoncteurs():
    im = Image.new('RGB', (1600, 260), (240, 196, 30)); d = ImageDraw.Draw(im); d.rectangle((10, 10, 1590, 250), outline=(20, 20, 20), width=8); d.text((800, 86), 'OUVERTURE GÉNÉRALE DES PORTES', font=F('arialbd', 80), fill=(20, 20, 20), anchor='mm'); d.text((800, 186), 'exactement 56 A, ni plus ni moins', font=F('arialbd', 62), fill=(150, 20, 20), anchor='mm'); im.save(f'{OUT}/disjoncteurs.png')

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
