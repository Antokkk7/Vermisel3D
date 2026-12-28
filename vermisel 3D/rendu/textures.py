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

if __name__ == '__main__':
    postit(); horaires(); telephone(); ecran(); ecran_ok(); etiq_carton(); repas(); affiches(); horloge()
    etiquette('sortie', 'SORTIE', 700, 240, (8, 120, 52), (235, 255, 240), 150)
    etiquette('profs', 'SALLE DES\nPROFESSEURS', 700, 300, (32, 44, 66), (235, 235, 235), 88)
    etiquette('cour', 'COUR', 500, 200, (32, 44, 66), (235, 235, 235), 120)
    etiquette('consigne', 'MOT DE PASSE EN HEXADÉCIMAL\n4 lettres = 8 chiffres', 1200, 240, (225, 215, 180), (35, 30, 28), 68)
    etiquette('danger', 'NE PAS TOUCHER\nSANS GANTS', 700, 300, (240, 196, 30), (20, 20, 20), 64)
