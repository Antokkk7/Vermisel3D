"""Genere Game.segment : scenes, enigmes, indices, transitions.  python construire.py RENDUS MODELE.segment SORTIE.segment
Le moteur coupe les 80 premiers et 68 derniers caracteres : ils sont recopies tels quels, avec des fins de ligne LF."""
import sys, json
R, MOD, OUT = sys.argv[1:4]; W, H = 1920, 1080; t = open(MOD, encoding='utf8', newline='').read(); proc = json.loads(t[80:-68]); assert '\r' not in t
Z = json.load(open(R + '/zones.json')); Z['cadenas_gif'] = json.load(open(R + '/zones2.json')); Z['sac'] = json.load(open(R + '/zones3.json')); P0 = '/SEGMentDocument.1/SEGMentProcess.0'
meta = lambda l='': {'Color': 'Base1', 'Comment': '', 'Label': l, 'ScriptingName': ''}
son = lambda p='', rep=False, v=.7: {'Path': f'Sounds/{p}' if p else '', 'Range': 0, 'Repeat': rep, 'Volume': v}
S, T, ID = {}, [], {}
CHAISE, PORTE, SAC, PIECE = 'Pulling out a chair sound effect.ogg', 'cadenas.wav', 'WoW bag sound effects.ogg', 'Coin Pickup Sound.ogg'; MANGE, BOIT, MORT, ERREUR, PAS = 'Manger dans Minecraft [bruitage].ogg', 'Minecraft Drinking Sound Effect.ogg', 'Mario Death - Sound Effect (HD).ogg', 'Windows 10 Error Sound.ogg', 'FOOTSTEPS SOUND EFFECT (HD).ogg'
def scene(nom, img, texte='', amb='nuit.wav', typ=0, rep=False, indices=None, oter=(), vol=.5, xy=(0, 0)):
    i = ID[nom] = len(ID) + 1
    S[nom] = {'Ambience': son(amb, True, vol), 'BackClickAreas': [], 'ClickAreas': [], 'Components': [], 'Cue': [{'Key': k, 'Values': v} for k, v in (indices or {}).items()], 'CuesToRemove': list(oter), 'Gifs': [], 'Image': f'Scenes/{img}.jpg', 'ImageSize': [W, H], 'Journal': '', 'JournalBlink': False, 'Metadata': meta(nom), 'ObjectName': 'Scene', 'Objects': [], 'Path': f'{P0}/Scene.{i}', 'Rect': [xy[0] * 520, xy[1] * 520, 400, 400], 'RepeatText': rep, 'SceneType': typ, 'Sonar': False, 'StartText': texte, 'TextAreas': [], 'id': i}
def boite(z, m=.012):
    x0, y0, x1, y1 = max(0, z[0] - m), max(0, z[1] - m), min(1, z[2] + m), min(1, z[3] + m); return {'Pos': [round(x0, 5), round(y0, 5)], 'Size': [round(x1 - x0, 5), round((y1 - y0) * H / W, 5)]}
def element(s, liste, genre, z, m=.012, snd='', **k):
    n = sum(len(S[s][l]) for l in ('ClickAreas', 'Objects', 'Gifs', 'TextAreas')) + 1; e = {'Components': [], 'Metadata': meta(), 'ObjectName': genre, 'Path': f"{S[s]['Path']}/{genre}.{n}", **boite(z, m), 'Sound': son(snd), 'Z': 1, 'id': n, **k}; S[s][liste].append(e); return e['Path']
# Fade = 0 partout : le fondu du moteur est blanc et ignore Color ; les fondus au noir sont dans les GIF
def lien(quoi, de, vers, si=(), plus=(), moins=(), fondu=0, snd='', **k):
    T.append({'Color': [0, 0, 0, 255], 'Components': [], 'EventsRequired': list(si), 'EventsToAdd': list(plus), 'EventsToRemove': list(moins), 'Fade': fondu, 'Metadata': meta(), 'ObjectName': 'Transition', 'Sound': son(snd), 'Transition': {quoi: {'From': de, 'Source': 1, 'Target': 1, 'To': (P0 + f'/Scene.{ID[vers]}'), **k}, 'Which': quoi}, 'Unique': False, 'Video': '', 'VideoEachTime': False, 'id': len(T) + 1})
FILE = []
def zone(s, z, *routes, m=.012): FILE.append(('z', s, z, m, routes))
def retour(s, *routes): FILE.append(('r', s, None, 0, routes))
def r(vers, si='', plus='', fondu=0, snd=''): return dict(vers=vers, si=si.split(), plus=plus.split(), fondu=fondu, snd=snd)
def film(nom, img, gif, n, vers, snd='', plus='', amb='nuit.wav', texte='', xy=(0, 0)):
    scene(nom, img, texte, amb, xy=xy); element(nom, 'Gifs', 'Gif', (0, 0, 1, 1), 0, snd, Image=f'Scenes/{gif}.gif', Frames=[0] * (n - 1) + [2]); FILE.append(('g', nom, None, 0, (r(vers, '', plus),)))
TOUT = (0, 0, 1, 1); A = lambda v, k: Z[v][k]

# ================================================================ 0. le menu
scene('menu', 'menu', typ=1, xy=(-1, 0)); scene('aide', 'aide', xy=(-1, 1)); scene('credits', 'credits', xy=(-1, 2))
for k, v in (('jouer', 'bureau'), ('aide', 'aide'), ('credits', 'credits')): zone('menu', A('tableau_menu', k), r(v, snd='molette.wav'))
retour('aide', r('menu')); retour('credits', r('menu'))
# ================================================================ 1. la salle de classe
scene('bureau', 'bureau', "Hum...\nHein ?...\nJe me suis endormi ?\nQuelle heure est-il !?", xy=(0, 0)); zone('bureau', TOUT, r('salle', snd=CHAISE))
scene('salle', 'salle', "Plus personne... et tout est éteint.\nIl faut que je sorte d'ici.", indices={'cle': ["Le prof a laissé un mot, collé sur son écran.", "Le cadenas attend une heure, en quatre chiffres.\n8h25 s'écrirait 0825.", "Les horaires des sonneries sont affichés à côté de la porte.\nÀ quelle heure finissent les cours le vendredi ?"]}, xy=(1, 0))
p, h = A('salle', 'porte'), A('salle', 'horaires'); zone('salle', (p[0], p[1], h[2], p[3]), r('porte')); zone('salle', A('salle', 'fenetre'), r('fenetre'), m=.03); zone('salle', A('salle', 'telephone'), r('telephone')); zone('salle', A('salle', 'postit'), r('postit')); zone('salle', A('salle', 'sac'), r('cadenas', '!ouvert'), r('cartable', 'ouvert !cle', snd=SAC), r('cartable_vide', 'cle', snd=SAC))
for n, tx in (('porte', "La porte de la salle.\nPourvu qu'elle soit ouverte..."), ('porte_fermee', "La porte est fermée ?!\nJe suis enfermé et c'est vendredi soir ?!")): scene(n, 'porte', tx, rep=n != 'porte', xy=(2, 0 if n == 'porte' else 1)); zone(n, A('porte', 'poignee'), r('porte_fermee', '!cle', fondu=0, snd='molette.wav'), r('marche1', 'cle', snd=PORTE), m=0); zone(n, A('porte', 'horaires'), r('horaires')); retour(n, r('salle'))
scene('horaires', 'horaires', "Les horaires des sonneries.", xy=(3, 0)); retour('horaires', r('porte'))
scene('telephone', 'telephone', "Plus de batterie...", rep=True, xy=(1, 1)); retour('telephone', r('salle')); scene('postit', 'postit', xy=(1, 2)); retour('postit', r('salle'))
scene('fenetre', 'fenetre', "Il fait déjà nuit noire...\nIl est au minimum 22h.\nC'est haut, quand même.", xy=(0, 1)); zone('fenetre', A('fenetre', 'saut'), r('chute')); retour('fenetre', r('salle'))
film('chute', 'fenetre', 'chute', 9, 'mort_chute', MORT, xy=(0, 2)); scene('mort_chute', 'mort_chute', "Sauter par la fenêtre : mauvaise idée.\n(Clique pour revenir en arrière.)", rep=True, xy=(0, 3)); zone('mort_chute', TOUT, r('salle'))
scene('cadenas', 'cadenas', "Le sac du prof ! Fermé par un cadenas à quatre chiffres.", xy=(3, 1)); CODE = '1735'
for i, c in enumerate(CODE): element('cadenas', 'Gifs', 'Gif', Z['cadenas_gif'][f'g{i}'], 0, 'molette.wav', Image=f'Scenes/molette{i + 1}.gif', Frames=[2 if str(k) == c else 1 for k in range(10)])
FILE.append(('g', 'cadenas', None, 0, (r('cartable', '', 'ouvert', snd='cadenas.wav'),))); retour('cadenas', r('salle'))
scene('cartable', 'cartable', "Clic ! Des copies, des livres...\net une clé !", xy=(4, 1)); zone('cartable', A('cartable', 'cle'), r('cartable_vide', '', 'cle', 0, PIECE)); retour('cartable', r('salle')); scene('cartable_vide', 'cartable_vide', "+ Clé de la salle B12", oter=['cle'], xy=(5, 1)); retour('cartable_vide', r('salle'))
film('marche1', 'noir', 'marche_couloir', 14, 'couloir', 'pas.wav', amb='neons.wav', xy=(4, 0))
# ================================================================ 2. le couloir
scene('couloir', 'couloir', "Il n'y a plus personne dans le collège...", 'neons.wav', indices={'mot': ["Le mot de passe de la sortie est coupé en deux.\nIl y a un morceau dans la cour, l'autre en salle des profs.", "La machine à café est débranchée.\nToucher cette prise à mains nues serait une très mauvaise idée.", "Le gardien a oublié ses gants dans la cour, près des ballons.", "Le premier morceau est sur une photo, dans le sac bleu.\nLe second est au fond d'une tasse de café."]}, xy=(5, 0))
zone('couloir', A('couloir', 'profs'), r('profs_off', '!courant'), r('profs_on', 'courant')); zone('couloir', (.655, .36, .955, .86), r('marche2', '!dehors', 'dehors', snd=PAS), r('cour', 'dehors !gants', snd=PAS), r('cour_vide', 'dehors gants', snd=PAS)); zone('couloir', A('couloir', 'digicode'), r('digicode'), m=.02)
# ================================================================ 3. la cour
film('marche2', 'noir', 'marche_cour', 14, 'cour', 'pas.wav', xy=(6, 2))
VC = lambda **k: (r('cour', '!gants', **k), r('cour_vide', 'gants', **k)); VS = [(l, c) for l in (0, 1) for c in (0, 1)]; NS = lambda l, c: f"sac_{'vide' if l else 'lu'}_{'crash' if c else 'ok'}"; COND = lambda l, c: f"{'' if l else '!'}lu {'' if c else '!'}crash"
for n in ('cour', 'cour_vide'): scene(n, n, "La cour de récré.\nQuelqu'un a oublié son sac au pied de l'arbre." if n == 'cour' else '', xy=(7, 2 if n == 'cour' else 3)); zone(n, A(n, 'sac'), *[r(NS(l, c), COND(l, c), snd=SAC) for l, c in VS], m=.02); zone(n, A(n, 'ballons'), r('gants' if n == 'cour' else 'gants_vide')); zone(n, A(n, 'cloture'), r('cloture'), m=.02); retour(n, r('couloir', snd=PAS))
scene('gants', 'gants', "Des gants en caoutchouc.\nLe gardien a dû les oublier là.", xy=(8, 3)); zone('gants', (.12, *A('gants', 'gants')[1:]), r('gants_vide', '', 'gants', 0, PIECE), m=0); retour('gants', r('cour')); scene('gants_vide', 'gants_vide', "+ Gants isolants", xy=(9, 3)); retour('gants_vide', r('cour_vide'))
scene('cloture', 'cloture', "Je pourrais peut-être escalader avec une échelle...\nMais je n'ai pas d'échelle.", rep=True, xy=(8, 4)); retour('cloture', *VC())
for l, c in VS:
    n = NS(l, c); tx = {(0, 0): "Oh ? Une Game Boy Advance 3D ?\nEt des biscuits LU, éventuellement...", (1, 0): "Merci pour les LU !", (0, 1): "Ah... la console ne fonctionne plus...", (1, 1): "La console est cassée et les biscuits sont mangés...\nDésolé."}[l, c]; scene(n, n, tx, xy=(8 + 2 * l + c, 2)); z = Z['sac']; ph = z['photo']
    zone(n, (z['cahier'][0] + .065, *z['cahier'][1:]), r('cahier'), m=0)
    if not l: zone(n, (z['lu'][0], z['lu'][1], z['cahier'][0] + .06, z['lu'][3]), r(NS(1, c), '', 'lu', 0, MANGE), m=0)
    if not c: zone(n, z['console'], r(NS(l, 1), '', 'crash', 0, ERREUR), m=-.01)
    retour(n, *VC())
scene('cahier', 'cahier', "Son cahier de techno.\nIl n'a pas fait ses exercices...", xy=(9, 1)); retour('cahier', *[r(NS(l, c), COND(l, c)) for l, c in VS])
# ================================================================ 4. la salle des profs
for n, tx in (('off', "La salle des profs.\nUn petit café me réveillerait."), ('on', '')): scene('profs_' + n, 'profs_' + n, tx, 'neons.wav', xy=(6, -1 if n == 'off' else -2)); zone('profs_' + n, A('profs_' + n, 'cafe'), r('cafe_' + n)); zone('profs_' + n, A('profs_' + n, 'prise'), r('prise_' + n), m=.02); retour('profs_' + n, r('couloir'))
scene('cafe_off', 'cafe_off', "La machine à café est éteinte...\nIl n'y a plus de courant ?", 'neons.wav', xy=(7, -1)); retour('cafe_off', r('profs_off')); scene('cafe_on', 'cafe_on', "Elle marche ! Et cette tasse est encore tiède...", 'neons.wav', xy=(7, -2)); z = A('cafe_on', 'tasse'); zone('cafe_on', z, r('tasse', snd=BOIT)); retour('cafe_on', r('profs_on'))
scene('tasse', 'tasse', "Il y a quelque chose d'écrit au fond de la tasse !", 'neons.wav', oter=['mot'], xy=(8, -2)); retour('tasse', r('cafe_on'))
scene('prise_off', 'prise_off', "Le câble de la machine à café est débranché.", 'neons.wav', xy=(7, 0)); zone('prise_off', A('prise_off', 'prise'), r('electrocution', '!gants'), r('prise_on', 'gants', 'courant', 0, 'cadenas.wav')); retour('prise_off', r('profs_off'))
film('electrocution', 'prise_off', 'electrocution', 8, 'mort_prise', 'bzzt.wav', amb='neons.wav', xy=(8, 0)); scene('mort_prise', 'mort_prise', "À mains nues, dans une prise abîmée...\n(Clique pour revenir en arrière.)", rep=True, xy=(8, -1)); zone('mort_prise', TOUT, r('profs_off'))
scene('prise_on', 'prise_on', "Avec les gants, aucun danger.\nLa machine à café redémarre !", 'neons.wav', xy=(9, 0)); retour('prise_on', r('profs_on'))
# ================================================================ 5. la sortie
scene('digicode', 'digicode', "Un code ?", 'neons.wav', indices={'hexa': ["Le cahier de l'élève explique comment une machine écrit les lettres.", "L'ordre de l'alphabet : a = 61, b = 62... donc c = 63.\nEt e vient juste après d = 64.", "Il faut écrire le morceau 1/2 (ch), puis le morceau 2/2 (eh)."]}, xy=(6, 0)); retour('digicode', r('couloir'))
for k in list('1234567890') + ['OK']: element('digicode', 'TextAreas', 'TextArea', A('digicode', 't' + k), .004, 'touche.wav' if k == 'OK' else 'TouchesDigicode.wav', Behaviour=3 if k == 'OK' else 0, Text='' if k == 'OK' else k)
FINS = {(0, 0): "Je suis enfin dehors... mais il est 23h30 !", (0, 1): "Je suis enfin dehors ! Il est 23h30.\nJe me sens quand même un peu mal pour l'enfant\nqui a perdu son Pokémon à cause de moi...", (1, 0): "Je suis enfin dehors ! Il est 23h45, mais je n'ai pas faim,\nhéhé...", (1, 1): "Je suis enfin dehors ! Il est 23h45, je n'ai pas faim...\nmais cet élève va me détester lundi."}
film('marche3', 'noir', 'marche_rue', 14, 'fin', 'pas.wav', xy=(9, 5))
for (l, c), tx in FINS.items(): n = f'dehors{l}{c}'; scene(n, 'rue', tx, oter=['mot', 'hexa'], xy=(6 + l * 2 + c, 5)); zone(n, TOUT, r('marche3')); FILE.append(('t', 'digicode', None, 0, (r(n, COND(l, c)),)))
scene('fin', 'fin', "Merci de m'avoir aidé à sortir du collège, ahahah...\nHein, mais où allez-vous ?\nFaire de la danse ? OK, pas de problème alors !", 'PKM XY Prof Sycamores theme.ogg', typ=2, rep=True, vol=.7, xy=(10, 5))

for q, s, z, m, routes in FILE:
    if q == 'z': de = element(s, 'ClickAreas', 'ClickArea', z, m)
    elif q == 'r': de = element(s, 'Objects', 'SimpleObject', (.018, .76, .098, .76 + .08 * W / H), 0, EventsRequired=[], Image='Objects/Retour.png', PuzzlePiece=False)
    for o in routes:
        k = dict(si=o['si'], plus=o['plus'], fondu=o['fondu'], snd=o['snd'])
        if q == 'z': lien('ClickAreaToScene', de, o['vers'], **k)
        elif q == 'r': lien('ObjectToScene', de, o['vers'], **k)
        elif q == 'g': lien('SceneToScene', S[s]['Path'], o['vers'], Riddle={'Gif': {}, 'MaxTime': 'none', 'Which': 'Gif'}, **k)
        else: lien('SceneToScene', S[s]['Path'], o['vers'], Riddle={'MaxTime': 'none', 'Text': {'Expected': '63686568', 'FuzzyMatches': [], 'IfCorrect': 'Enfin !', 'IfWrong': 'Mot de passe refusé.', 'Question': 'Digicode', 'UseStars': False}, 'Which': 'Text'}, **k)
if len(sys.argv) > 4:   # essai : demarrer sur une autre scene
    for s in S.values(): s['SceneType'] = 0 if s['SceneType'] == 1 else s['SceneType']
    S[sys.argv[4]]['SceneType'] = 1
proc['Scenes'] = list(S.values()); proc['Transitions'] = T
if __name__ == '__main__': open(OUT, 'w', encoding='utf8', newline='\n').write(t[:80] + json.dumps(proc, indent=4, ensure_ascii=False) + t[-68:]); print(len(S), 'scenes', len(T), 'transitions')
