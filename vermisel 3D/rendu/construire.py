"""Genere Game.segment : scenes, enigmes, indices, transitions.  python construire.py RENDUS MODELE.segment SORTIE.segment
Le moteur coupe les 80 premiers et 68 derniers caracteres : ils sont recopies tels quels, avec des fins de ligne LF."""
import sys, json
R, MOD, OUT = sys.argv[1:4]; W, H = 1920, 1080; t = open(MOD, encoding='utf8', newline='').read(); proc = json.loads(t[80:-68]); assert '\r' not in t
Z = json.load(open(R + '/zones.json')); Z['cadenas_gif'] = json.load(open(R + '/zones2.json')); Z['sac'] = json.load(open(R + '/zones3.json')); Z.update(json.load(open(R + '/zones4.json'))); Z.update(json.load(open(R + '/zones5.json'))); Z.update(json.load(open(R + '/zones6.json'))); P0 = '/SEGMentDocument.1/SEGMentProcess.0'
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
def r(vers, si='', plus='', fondu=0, snd='', moins=''): return dict(vers=vers, si=si.split(), plus=plus.split(), fondu=fondu, snd=snd, moins=moins.split())
# La fleche ramene a l'endroit precedent.  Trois lieux ont deux entrees, un evenement retient la derniere (il est retire quand on repart) :
#   monte : dans le couloir du 2nd etage, en venant du hall ; parcantine : dans la cour, en venant de la cantine ; parcour : dans la cantine, en venant de la cour
def film(nom, img, gif, n, vers, snd='', plus='', amb='nuit.wav', texte='', xy=(0, 0), routes=None):
    scene(nom, img, texte, amb, xy=xy); element(nom, 'Gifs', 'Gif', (0, 0, 1, 1), 0, snd, Image=f'Scenes/{gif}.gif', Frames=[0] * (n - 1) + [2]); FILE.append(('g', nom, None, 0, routes or (r(vers, '', plus),)))
# le couloir : passe 60 minutes de jeu (evenement "tard"), le directeur y arrive
def COUL(si='', **k): return (r('couloir', (si + ' !tard').strip(), **k), r('directeur_vient', (si + ' tard').strip(), **k))
# le carton est sous la table de la cafetiere ; une fois ouvert (evenement "boite") il est devant la banquette : scenes "_o"
def LOC(si='', **k): return (r('local', (si + ' !echelle').strip(), **k), r('local_vide', (si + ' echelle').strip(), **k))
def COF(si='', **k): return (r('coffre_ouvert', (si + ' !cleL').strip(), **k), r('coffre_vide', (si + ' cleL').strip(), **k))
def BT(nom, si='', **k): return (r(nom, (si + ' !boite').strip(), **k), r(nom + '_o', (si + ' boite').strip(), **k))
def ou2(sans, avec, **k): return (r(sans, '!torche', **k), r(sans, 'torche !piles', **k), r(avec, 'torche piles', **k))   # la lampe torche marche-t-elle ?
def SPO(si='', **k):   # le local de sport : noir ; des yeux si la canette est prise ; "_t" si la lampe torche marche ; troue a la fin
    return (r('sport_trou', (si + ' trou').strip(), **k), *[r(f'sport_{n}{"_t" if e == "torche piles" else ""}', f'{si} !trou {p} {e}'.strip(), **k) for n, p in (('noir', '!patee'), ('yeux', 'patee')) for e in ('!torche', 'torche !piles', 'torche piles')])
TOUT = (0, 0, 1, 1); A = lambda v, k: Z[v][k]

# ================================================================ 0. le menu
scene('menu', 'menu', typ=1, xy=(-1, 0)); scene('aide', 'aide', xy=(-1, 1)); scene('credits', 'credits', xy=(-1, 2)); scene('parametres', 'parametres', xy=(-1, 3))   # les reglages eux-memes : ../moteur/Parametres.cs
for k, v in (('jouer', 'bureau'), ('aide', 'aide'), ('parametres', 'parametres'), ('credits', 'credits')): zone('menu', A('tableau_menu', k), r(v, snd='molette.wav'))
retour('aide', r('menu')); retour('credits', r('menu')); retour('parametres', r('menu'))
# ================================================================ 1. la salle de classe
PIECES = [(a, b, c) for a in (0, 1) for b in (0, 1) for c in (0, 1)]; PCN = lambda p: 'pc_%d%d%d' % p; PCC = lambda p: ' '.join(('' if x else '!') + n for x, n in zip(p, ('tour', 'cable', 'souris')))
PC_R = [r(PCN(p), PCC(p)) for p in PIECES if sum(p) < 3] + [r('pc_111', PCC((1, 1, 1)) + ' !gants'), r('pc_gants', PCC((1, 1, 1)) + ' gants !allume'), r('pc_on', PCC((1, 1, 1)) + ' gants allume')]
scene('bureau', 'bureau', "Hum...\nHein ?...\nJe me suis endormi ?\nQuelle heure est-il !?", xy=(0, 0)); zone('bureau', TOUT, r('salle', snd=CHAISE))
scene('salle', 'salle', "Plus personne... et tout est éteint.\nIl faut que je sorte d'ici.", indices={'cle': ["Le prof a laissé un mot, collé sur son écran.", "Le cadenas attend une heure, en quatre chiffres.\n8h25 s'écrirait 0825.", "Les horaires des sonneries sont affichés à côté de la porte.\nÀ quelle heure finissent les cours le vendredi ?"]}, xy=(1, 0))
p, h = A('salle', 'porte'), A('salle', 'horaires'); zone('salle', (p[0], p[1], h[2], p[3]), r('porte')); zone('salle', A('salle', 'fenetre'), *ou2('fenetre', 'fenetre_t'), m=.03); zone('salle', A('salle', 'pendule'), r('pendule', '!piles'), r('pendule_vide', 'piles')); zone('salle', A('salle', 'telephone'), r('telephone')); zone('salle', A('salle', 'postit'), r('postit')); e = A('salle', 'ecran'); zone('salle', (.845, e[1], 1, .80), *PC_R, m=0); zone('salle', A('salle', 'sac'), r('cadenas', '!ouvert'), r('cartable', 'ouvert !cle', snd=SAC), r('cartable_vide', 'cle', snd=SAC))
for n, tx in (('porte', "La porte de la salle.\nPourvu qu'elle soit ouverte..."), ('porte_fermee', "La porte est fermée ?!\nJe suis enfermé et c'est vendredi soir ?!")): scene(n, 'porte', tx, rep=n != 'porte', xy=(2, 0 if n == 'porte' else 1)); zone(n, A('porte', 'poignee'), r('porte_fermee', '!cle', fondu=0, snd='molette.wav'), r('marche1', 'cle !hall', snd=PORTE), r('etage', 'cle hall', snd=PORTE), m=0); zone(n, A('porte', 'horaires'), r('horaires')); retour(n, r('salle'))
scene('horaires', 'horaires', "Les horaires des sonneries.", xy=(3, 0)); retour('horaires', r('porte'))
scene('telephone', 'telephone', "Plus de batterie...", rep=True, xy=(1, 1)); retour('telephone', r('salle')); scene('postit', 'postit', xy=(1, 2)); retour('postit', r('salle'))
scene('fenetre', 'fenetre', "Il fait déjà nuit noire...\nIl est au minimum 22h.\nC'est haut, quand même.", xy=(0, 1)); zone('fenetre', A('fenetre', 'saut'), r('chute')); retour('fenetre', r('salle'))
film('chute', 'fenetre', 'chute', 9, 'mort_chute', MORT, xy=(0, 2)); scene('mort_chute', 'mort_chute', "Sauter par la fenêtre : mauvaise idée.\n(Clique pour revenir en arrière.)", rep=True, xy=(0, 3)); zone('mort_chute', TOUT, r('salle'))
scene('cadenas', 'cadenas', "Le sac du prof ! Fermé par un cadenas à quatre chiffres.", xy=(3, 1)); CODE = '1735'
for i, c in enumerate(CODE): element('cadenas', 'Gifs', 'Gif', Z['cadenas_gif'][f'g{i}'], 0, 'molette.wav', Image=f'Scenes/molette{i + 1}.gif', Frames=[2 if str(k) == c else 1 for k in range(10)])
FILE.append(('g', 'cadenas', None, 0, (r('cartable', '', 'ouvert', snd='cadenas.wav'),))); retour('cadenas', r('salle'))
scene('cartable', 'cartable', "Clic ! Des copies, des livres...\net une clé !", xy=(4, 1)); zone('cartable', A('cartable', 'cle'), r('cartable_vide', '', 'cle', 0, PIECE)); retour('cartable', r('salle')); scene('cartable_vide', 'cartable_vide', "+ Clé de la salle B212", oter=['cle'], xy=(5, 1)); retour('cartable_vide', r('salle'))
film('marche1', 'noir', 'marche_couloir', 14, 'etage', 'pas.wav', plus='hall', amb='neons.wav', xy=(4, 0))
# ================================================================ 2. le couloir
scene('couloir', 'couloir', "Il n'y a plus personne dans le collège...\nPour remonter au 2nd étage, l'escalier principal est derrière moi.", 'neons.wav', indices={'mot': ["Le mot de passe de la sortie est coupé en deux.\nUn morceau dans la cour, l'autre en salle des profs, au 2nd étage.", "La machine à café est débranchée.\nToucher cette prise à mains nues serait une très mauvaise idée.", "Le gardien a oublié ses gants dans la cour, près des ballons.", "Le premier morceau est sur une photo, dans le sac bleu.\nLe second est au fond d'une tasse de café."]}, xy=(5, 0))
VCD = (r('marche2', '!dehors', 'dehors', snd=PAS), r('cour', 'dehors !gants', snd=PAS), r('cour_vide', 'dehors gants', snd=PAS)); zone('couloir', A('couloir', 'cdi'), r('cdi', snd=PORTE)); zone('couloir', A('couloir', 'aile'), r('aile', snd=PORTE), m=.004); zone('couloir', (.655, .36, .720, .80), *VCD); zone('couloir', A('couloir', 'digicode'), r('digicode'), m=.02); zone('couloir', A('couloir', 'casier'), r('casier', '!cable'), r('casier_vide', 'cable'), m=0); zone('couloir', A('couloir', 'plan'), r('plan')); zone('couloir', A('couloir', 'local'), r('local_ferme', '!cleL'), *LOC('cleL', snd=PORTE)); zone('couloir', A('couloir', 'sport'), *SPO(snd=PORTE), m=.006); zone('couloir', A('couloir', 'escalier'), r('hall_rdc', snd=PAS), m=0); retour('couloir', r('hall_rdc', snd=PAS))
# ================================================================ 3. la cour
film('marche2', 'noir', 'marche_cour', 14, 'cour', 'pas.wav', xy=(6, 2))
CLO = [r('cloture' + ('_vide' if t else '') + ('_e' if e else ''), f"{'' if t else '!'}torche {'' if e else '!'}echelle") for t in (0, 1) for e in (0, 1)]
VC = lambda **k: (r('cour', '!gants', **k), r('cour_vide', 'gants', **k)); VS = [(l, c) for l in (0, 1) for c in (0, 1)]; NS = lambda l, c: f"sac_{'vide' if l else 'lu'}_{'crash' if c else 'ok'}"; COND = lambda l, c: f"{'' if l else '!'}lu {'' if c else '!'}crash"
for n in ('cour', 'cour_vide'): scene(n, n, "La cour de récré.\nQuelqu'un a oublié son sac au pied de l'arbre." if n == 'cour' else '', xy=(7, 2 if n == 'cour' else 3)); zone(n, A(n, 'sac'), *[r(NS(l, c), COND(l, c), snd=SAC) for l, c in VS], m=.02); zone(n, A(n, 'ballons'), r('gants' if n == 'cour' else 'gants_vide')); zone(n, A(n, 'cloture'), *CLO, m=.02); zone(n, A(n, 'cantine'), r('cantine', '!parcantine', 'parcour', snd=PORTE), r('cantine', 'parcantine', snd=PORTE, moins='parcantine'), m=0); retour(n, *COUL('!parcantine', snd=PAS), r('cantine', 'parcantine', snd=PORTE, moins='parcantine'))
scene('gants', 'gants', "Des gants en caoutchouc.\nLe gardien a dû les oublier là.", xy=(8, 3)); zone('gants', (.12, *A('gants', 'gants')[1:]), r('gants_vide', '', 'gants', 0, PIECE), m=0); retour('gants', r('cour')); scene('gants_vide', 'gants_vide', "+ Gants isolants", xy=(9, 3)); retour('gants_vide', r('cour_vide'))
for n, tx, y in (('cloture', "Ce gardien oublie vraiment tout : voilà sa lampe torche !\nEt avec une échelle, je pourrais escalader la clôture...", 4), ('cloture_vide', "Avec une échelle, je pourrais escalader la clôture.\nIl y en a forcément une quelque part dans ce collège.", 5), ('cloture_e', "L'échelle tient bien contre la clôture.\nPlus qu'à grimper !", 6), ('cloture_vide_e', "L'échelle tient bien contre la clôture.\nPlus qu'à grimper !", 7)):
    scene(n, n, tx, rep=True, xy=(12, y)); retour(n, *VC())
    if 'vide' not in n: zone(n, A(n, 'torche'), *((r('cloture_vide_e', '', 'torche', snd=PIECE),) if n[-2:] == '_e' else (r('torche_prise', '!piles', 'torche', snd=PIECE), r('torche_prise_p', 'piles', 'torche', snd=PIECE))), m=.02)
    if n[-2:] == '_e': zone(n, A(n, 'echelle'), r('escalade'), m=.01)
for n, tx, x in (('torche_prise', "+ Lampe torche\nElle ne s'allume pas : plus de piles, évidemment.", 13), ('torche_prise_p', "+ Lampe torche\nAvec les piles de la pendule, elle marche !", 14)): scene(n, 'cloture_vide', tx, xy=(x, 4)); retour(n, *VC())
for l, c in VS:
    n = NS(l, c); tx = {(0, 0): "Oh ? Une Game Boy Advance 3D ?\nEt des biscuits LU, éventuellement...", (1, 0): "Merci pour les LU !", (0, 1): "Ah... la console ne fonctionne plus...", (1, 1): "La console est cassée et les biscuits sont mangés...\nDésolé."}[l, c]; scene(n, n, tx, xy=(8 + 2 * l + c, 2)); z = Z['sac']; ph = z['photo']
    zone(n, (z['cahier'][0] + .065, *z['cahier'][1:]), r('cahier'), m=0)
    if not l: zone(n, (z['lu'][0], z['lu'][1], z['cahier'][0] + .06, z['lu'][3]), r(NS(1, c), '', 'lu', 0, MANGE), m=0)
    if not c: zone(n, z['console'], r(NS(l, 1), '', 'crash', 0, ERREUR), m=-.01)
    retour(n, *VC())
scene('cahier', 'cahier', "Son cahier de techno.\nIl n'a pas fait ses exercices...", xy=(9, 1)); retour('cahier', *[r(NS(l, c), COND(l, c)) for l, c in VS])
# ================================================================ 4. la salle des profs
FRI = (('frigo', '!souris !patee'), ('frigo_vide', 'souris !patee'), ('frigo_c', '!souris patee'), ('frigo_rien', 'souris patee'))
for n, tx, y in (('off', "La salle des profs.\nUn petit café me réveillerait.", -1), ('on', '', -2), ('off_o', '', -3), ('on_o', '', -4)):
    p, q = 'profs_' + n, 'cafe_' + n; scene(p, p, tx, 'neons.wav', xy=(6, y)); zone(p, A(p, 'cafe'), r(q)); zone(p, A(p, 'prise'), r('prise_' + n.split('_')[0]), m=.02); zone(p, A(p, 'liege'), r('liege'), m=0); zone(p, A(p, 'coffre'), r('coffre', '!coffre'), *COF('coffre'), m=.008); retour(p, r('etage', snd=PORTE)); f = A(p, 'frigo'); zone(p, (0, 0, f[2], .72), *[r(n, c) for n, c in FRI], m=0)
    zone(p, A(p, 'carton'), *((r('carton', '!tour'), r('carton_vide', 'tour')) if n.endswith('_o') else (r('carton', '', 'boite', snd=CHAISE),)), m=0); zone(p, A(p, 'banquette'), r('banquette_o' if n.endswith('_o') else 'banquette'))
    scene(q, q, "La machine à café est éteinte...\nIl n'y a plus de courant ?" if n[:2] == 'of' else "Elle marche ! Et cette tasse est encore tiède...", 'neons.wav', xy=(7, y)); retour(q, r(p))
    if n[:2] == 'on': zone(q, A(q, 'tasse'), r('tasse', '', 'cafe', snd=BOIT))
scene('tasse', 'tasse', "Il y a quelque chose d'écrit au fond de la tasse !", 'neons.wav', oter=['mot'], xy=(8, -2)); retour('tasse', *BT('cafe_on'))
scene('prise_off', 'prise_off', "Le câble de la machine à café est débranché.", 'neons.wav', xy=(7, 0)); zone('prise_off', A('prise_off', 'prise'), r('electrocution', '!gants'), r('prise_on', 'gants', 'courant', 0, 'cadenas.wav')); retour('prise_off', *BT('profs_off'))
film('electrocution', 'prise_off', 'electrocution', 12, 'mort_prise', 'bzzt.wav', amb='neons.wav', xy=(8, 0)); scene('mort_prise', 'mort_prise', "À mains nues, dans une prise abîmée...\n(Clique pour revenir en arrière.)", rep=True, xy=(8, -1)); zone('mort_prise', TOUT, *BT('profs_off'))
scene('prise_on', 'prise_on', "Avec les gants, aucun danger.\nLa machine à café redémarre !", 'neons.wav', xy=(9, 0)); retour('prise_on', *BT('profs_on'))
# ================================================================ 5. la sortie
scene('digicode', 'digicode', "Un code ?", 'neons.wav', indices={'hexa': ["Le cahier de l'élève explique comment une machine écrit les lettres.", "L'ordre de l'alphabet : a = 61, b = 62... donc c = 63.\nEt e vient juste après d = 64.", "Il faut écrire le morceau 1/2 (ch), puis le morceau 2/2 (eh)."]}, xy=(6, 0)); retour('digicode', *COUL())
for k in list('1234567890') + ['OK']: element('digicode', 'TextAreas', 'TextArea', A('digicode', 't' + k), .004, 'touche.wav' if k == 'OK' else 'TouchesDigicode.wav', Behaviour=3 if k == 'OK' else 0, Text='' if k == 'OK' else k)
FINS = {(0, 0): "Je suis enfin dehors... mais il est 23h30 !", (0, 1): "Je suis enfin dehors ! Il est 23h30.\nJe me sens quand même un peu mal pour l'enfant\nqui a perdu son Pokémon à cause de moi...", (1, 0): "Je suis enfin dehors ! Il est 23h45, mais je n'ai pas faim,\nhéhé...", (1, 1): "Je suis enfin dehors ! Il est 23h45, je n'ai pas faim...\nmais cet élève va me détester lundi."}
film('marche3', 'noir', 'marche_rue', 14, 'fin', 'pas.wav', xy=(9, 5))
for (l, c), tx in FINS.items(): n = f'dehors{l}{c}'; scene(n, 'rue', tx, oter=['mot', 'hexa'], xy=(6 + l * 2 + c, 5)); zone(n, TOUT, r('marche3')); FILE.append(('t', 'digicode', None, 0, (r(n, COND(l, c)),)))
scene('fin', 'fin', "Merci de m'avoir aidé à sortir du collège, ahahah...\nHein, mais où allez-vous ?\nFaire de la danse ? OK, pas de problème alors !", 'nuit.wav', typ=2, rep=True, xy=(10, 5))

# ================================================================ 6. reparer l'ordinateur du prof et ecrire au directeur
VP = (*BT('profs_off', '!courant'), *BT('profs_on', 'courant')); MANQUE = ("une tour (en salle des profs ?)", "un câble (dans un casier ?)", "une souris (en salle des profs ?)")
for n, x, tx, plus, ou, xy in (('carton', 'tour', "Je tire le carton de la salle info...\n« Vieux PC. » Intéressant.", "+ Unité centrale\nOuf, c'est lourd !", VP, (0, 7)), ('casier', 'cable', "Un casier mal fermé...\nTiens, un câble d'alimentation !", "+ Câble d'alimentation", COUL(), (4, 7))):
    a = 'neons.wav'; scene(n, n, tx, a, xy=xy); zone(n, A(n, x), r(n + '_vide', '', x, 0, PIECE), m=.02); retour(n, *ou); scene(n + '_vide', n + '_vide', plus, a, xy=(xy[0] + 1, 7)); retour(n + '_vide', *ou)
CAN = "+ Canette pour chat"
for n, im, tx, x, y in (('frigo', 'frigo', "Il y a une souris dans le frigo !?\nAh... une souris d'ordinateur. Ouf.", 2, 7), ('frigo_vide', 'frigo_vide', "+ Souris d'ordinateur", 3, 7), ('frigo_c', 'frigo_c', CAN, 2, 6), ('frigo_vide_c', 'frigo_vide_c', CAN, 3, 6), ('frigo_vide_s', 'frigo_vide_c', "+ Souris d'ordinateur", 4, 6), ('frigo_rien', 'frigo_vide_c', '', 5, 6)):
    scene(n, im, tx, 'neons.wav', xy=(x, y)); retour(n, *VP); s_ = {'frigo': 'frigo_vide', 'frigo_c': 'frigo_vide_s'}.get(n); c_ = {'frigo': 'frigo_c', 'frigo_vide': 'frigo_vide_c'}.get(n)
    if s_: zone(n, A('frigo', 'souris'), r(s_, '', 'souris', 0, PIECE), m=.02)
    if c_: zone(n, A('frigo', 'canette'), r(c_, '', 'patee', 0, PIECE), m=.01)
for i, p in enumerate(PIECES):
    l = [m for x, m in zip(p, MANQUE) if not x]; tx = "L'ordinateur du prof... Quelqu'un a pris sa tour et sa souris !\nS'il marchait, je pourrais écrire au directeur.\nIl me faudrait une autre tour, un câble et une souris." if sum(p) == 0 else 'Il me manque encore :\n' + '\n'.join(l) if l else "J'ai toutes les pièces !\nMais cette multiprise a l'air dangereuse sans gants..."
    scene(PCN(p), 'pc', tx, rep=True, xy=(i, 8)); retour(PCN(p), r('salle'))
scene('pc_gants', 'pc', "J'ai toutes les pièces, et les gants du gardien.\nIl n'y a plus qu'à brancher !", rep=True, xy=(8, 8)); retour('pc_gants', r('salle')); BR = (.14, 0, 1, 1)
zone('pc_111', BR, r('electrocution_pc'), m=0); zone('pc_gants', BR, r('pc_on', '', 'allume', snd='cadenas.wav'), m=0)
film('electrocution_pc', 'pc', 'electrocution_pc', 12, 'mort_pc', 'bzzt.wav', xy=(7, 9)); scene('mort_pc', 'mort_prise', "À mains nues, dans une multiprise abîmée...\n(Clique pour revenir en arrière.)", rep=True, xy=(6, 9)); zone('mort_pc', TOUT, r('salle'))
scene('pc_on', 'pc_on', "Il démarre !\nEt le directeur est encore en ligne sur la messagerie !", xy=(9, 8)); retour('pc_on', r('salle')); zone('pc_on', A('pc_on', 'ecran'), r('courrier', snd='molette.wav')); scene('courrier', 'courrier', xy=(10, 8)); zone('courrier', (1380 / W, 870 / H, 1860 / W, 1000 / H), r('attente', snd='touche.wav')); retour('courrier', r('pc_on'))
film('attente', 'noir', 'attente', 8, 'directeur_porte', xy=(11, 8)); scene('directeur_porte', 'porte_dir', "06h45. La porte s'ouvre enfin !\n« J'ai lu ton message. Rien de cassé ? »\n« Beau travail sur cet ordinateur ! Allez, je te ramène. »", xy=(12, 8)); zone('directeur_porte', TOUT, r('fin_message'))
scene('fin_message', 'fin_message', "06h45. Le directeur m'a ramené chez moi.\nQui a dit que la techno ne servait à rien ?", typ=2, rep=True, xy=(13, 8))
# ================================================================ 7. dormir en salle des profs : les deux mauvaises fins
for n, y in (('banquette', 7), ('banquette_o', 6)): scene(n, n, "Une banquette, un coussin, un plaid...\nJe pourrais m'allonger un petit peu ?", 'neons.wav', rep=True, xy=(6, y)); zone(n, A(n, 'lit'), r('dodo', '!cafe'), r('nuit_blanche', 'cafe'), m=0); retour(n, *VP)
film('dodo', 'noir', 'dodo', 8, 'fin_dodo', amb='neons.wav', xy=(7, 7), routes=BT('fin_dodo')); film('nuit_blanche', 'noir', 'nuit_blanche', 9, 'fin_cafe', amb='neons.wav', xy=(9, 7))
scene('fin_cafe', 'fin_cafe', "Avec tout ce café, impossible de fermer l'œil !\nJ'ai fixé le plafond jusqu'au matin.\nUne nuit entière au collège : je ne me suis pas échappé !", typ=2, rep=True, xy=(10, 7))
for n, y in (('fin_dodo', 7), ('fin_dodo_o', 6)): scene(n, n, "Samedi, 11h. J'ai dormi comme une souche...\net le collège est fermé jusqu'à lundi.\nJ'ai passé la nuit ici : je ne me suis pas échappé !", typ=2, rep=True, xy=(8, y))
# ================================================================ 8. au bout de 60 minutes : le directeur dans le couloir
film('directeur_vient', 'couloir', 'directeur_vient', 8, 'directeur', 'pas.wav', amb='neons.wav', xy=(5, 1)); scene('directeur', 'directeur', "06h45. Des pas... une lampe... Il y a quelqu'un !\n« Qui est là ?! Mais... que fais-tu ici à cette heure ? »\n« J'ai oublié mon téléphone pour le week-end. »\n« Une chance pour toi ! Allez, viens, je te ramène. »", 'neons.wav', xy=(6, 1)); zone('directeur', TOUT, r('fin_directeur'))
scene('fin_directeur', 'fin_directeur', "06h45. Dehors, enfin... grâce à un téléphone oublié !\nJe n'ai pas trouvé la sortie, mais je dormirai dans mon lit.", typ=2, rep=True, xy=(7, 1))

# ================================================================ 9. un SOS par la fenetre (fin)
scene('liege', 'liege', "Le panneau d'affichage des profs.", 'neons.wav', indices={'sos': ["La nuit, une lumière se voit de très loin.\nEt des immeubles donnent sur la fenêtre de la classe.", "Le gardien a perdu sa lampe dans la cour, vers la clôture.\nPour les piles, regarde l'heure dans la classe.", "Le message est SOS : trois courts, trois longs, trois courts."]}, xy=(0, 11)); retour('liege', *VP)
for i, (k, tx) in enumerate((('morse', "L'alphabet morse. Un point : court. Un trait : long."), ('ratio', "M. Ratio et ses énigmes..."), ('rappel', "Compris : le tableau électrique, on n'y touche pas."))): zone('liege', A('liege', k), r('note_' + k), m=.006); scene('note_' + k, 'note_' + k, tx, 'neons.wav', xy=(1 + i, 11)); retour('note_' + k, r('liege'))
for n, v_, tx, x in (('pendule', '', "La pendule de la classe. Elle marche avec deux piles.", 0), ('pendule_vide', '_vide', "Il est l'heure de sortir d'ici.", 1), ('piles_prises', '_vide', "+ Deux piles\nReste à trouver quoi en faire.", 2), ('piles_prises_t', '_vide', "+ Deux piles\nLa lampe torche du gardien s'allume !", 3)): scene(n, 'pendule' + v_, tx, xy=(x, 12)); retour(n, r('salle'))
zone('pendule', A('pendule', 'piles'), r('piles_prises', '!torche', 'piles', snd=PIECE), r('piles_prises_t', 'torche', 'piles', snd=PIECE), m=.02)
scene('fenetre_t', 'fenetre', "Il y a encore de la lumière chez les voisins.\nEt si je leur faisais des signaux avec la lampe ?", rep=True, xy=(4, 12)); zone('fenetre_t', A('fenetre', 'saut'), r('sos_ok0', snd='molette.wav')); retour('fenetre_t', r('salle'))
# neuf signaux a envoyer ; le jeu ne dit qu'a la fin si le message etait bon ("ok" : juste jusqu'ici, "ko" : deja faux)
SOS = '...---...'
for e in ('ok', 'ko'):
    for i in range(9):
        if e == 'ko' and i == 0: continue
        n = f'sos_{e}{i}'; scene(n, f'sos{i}', "Neuf signaux, courts ou longs. Quel message envoyer ?" if (e, i) == ('ok', 0) else '', rep=True, xy=(i, 13 if e == 'ok' else 14)); retour(n, r('fenetre_t'))
        for c, k, sn in (('.', 'court', 'signal_court.wav'), ('-', 'long', 'signal_long.wav')): bon = e == 'ok' and SOS[i] == c; zone(n, A('sos', k), r((f"sos_{'ok' if bon else 'ko'}{i + 1}" if i < 8 else 'voisine' if bon else 'sos_rate'), snd=sn), m=0)
scene('sos_rate', 'sos9', "Personne ne réagit...\nCe n'était pas le bon message. On recommence !", rep=True, xy=(9, 14)); zone('sos_rate', TOUT, r('sos_ok0')); retour('sos_rate', r('fenetre_t'))
film('voisine', 'signal', 'voisine', 12, 'pompiers', xy=(9, 13)); scene('pompiers', 'pompiers', "La voisine d'en face a compris mon SOS !\n« Allô, les pompiers ? Il y a quelqu'un au collège ! »\n« Accrochez-vous, on descend par la grande échelle. »", oter=['sos'], xy=(10, 13)); zone('pompiers', TOUT, r('fin_sos'))
scene('fin_sos', 'fin_sos', "23h20. Une descente en grande échelle, et sans payer !\nFinalement, le club radio, ça peut servir.", typ=2, rep=True, xy=(11, 13))
# ================================================================ 10. le coffre des profs : la cle du local... ou le corrige (mauvaise fin)
scene('coffre', 'coffre', "Le coffre des profs. Il faut un code à cinq chiffres.", 'neons.wav', indices={'coffre': ["Un prof de maths a laissé un mot sur le panneau de liège.", "Il faut compter les yaourts dans le frigo\net les ballons dans la cour.", "4 yaourts, 3 ballons : 4, puis 3, puis 4 + 3, puis 4 × 3."]}, xy=(5, 11)); retour('coffre', *VP); FILE.append(('t', 'coffre', '43712', 0, (r('coffre_ouvert', '', 'coffre', snd='cadenas.wav'),)))
for k in list('1234567890') + ['OK']: element('coffre', 'TextAreas', 'TextArea', A('coffre', 't' + k), .004, 'touche.wav' if k == 'OK' else 'TouchesDigicode.wav', Behaviour=3 if k == 'OK' else 0, Text='' if k == 'OK' else k)
for n, tx, x in (('coffre_ouvert', "La clé du local d'entretien !\nEt... le corrigé du contrôle de lundi ?!", 6), ('coffre_vide', "+ Clé du local d'entretien\nLe corrigé est toujours là. Non. Mauvaise idée.", 7)): scene(n, n, tx, 'neons.wav', oter=['coffre'], xy=(x, 11)); zone(n, A(n, 'dossier'), r('corrige'), m=0); retour(n, *VP)
zone('coffre_ouvert', A('coffre_ouvert', 'cle'), r('coffre_vide', '', 'cleL', snd=PIECE)); scene('corrige', 'corrige', "Le corrigé du contrôle de lundi...\nL'ouvrir ? Personne ne le saurait. Enfin, normalement.", 'neons.wav', rep=True, xy=(8, 11)); zone('corrige', A('corrige', 'dossier'), r('alarme', snd='alarme.wav'), m=0); retour('corrige', *COF())
film('alarme', 'corrige', 'alarme', 7, 'surpris', amb='neons.wav', xy=(9, 11)); scene('surpris', 'surpris', "Le dossier était relié à une alarme. Vingt minutes plus tard...\n« Tiens, tiens. Le vacataire. Un vendredi, à minuit. »\n« Pose ce corrigé. Et lundi, inutile de revenir. »", 'neons.wav', rep=True, xy=(10, 11)); zone('surpris', TOUT, r('fin_corrige'))
scene('fin_corrige', 'fin_corrige', "Je suis sorti... mais je n'y travaille plus.\nJe n'avais même pas eu le temps de lire !", typ=2, rep=True, xy=(11, 11))
# ================================================================ 11. le local d'entretien : l'echelle (fin) et le tableau electrique (mauvaise fin)
scene('plan', 'plan', "Le plan d'évacuation du collège.", 'neons.wav', xy=(0, 15)); retour('plan', *COUL()); scene('local_ferme', 'local_porte', "Le local d'entretien. Fermé à clé, évidemment.\nLes profs doivent bien garder une clé quelque part.", 'neons.wav', rep=True, xy=(1, 15)); retour('local_ferme', *COUL())
for n, tx, x in (('local', "Une échelle ! Mais elle est attachée.\nEt ça, c'est le tableau électrique...", 2), ('local_vide', "+ Échelle\nDirection la clôture de la cour !", 3)): scene(n, n, tx, 'neons.wav', oter=[] if n == 'local' else ['echelle'], xy=(x, 15)); zone(n, A(n, 'tableau'), r('disjoncteurs')); retour(n, *COUL(snd=PORTE))
zone('local', A('local', 'echelle'), r('fleches')); scene('fleches', 'fleches', "Un cadenas à flèches...", 'neons.wav', indices={'echelle': ["« Suis le plan » : il y a un plan d'évacuation dans le couloir.", "Pars du point rouge et va jusqu'à la sortie.\nChaque ligne droite du chemin est une flèche.", "Droite, haut, gauche, haut, droite."]}, xy=(4, 15)); retour('fleches', r('local'))
for i, c in enumerate((1, 0, 3, 0, 1)): element('fleches', 'Gifs', 'Gif', A('fleches_gif', f'g{i}'), 0, 'molette.wav', Image=f'Scenes/fleche{i + 1}.gif', Frames=[2 if k == c else 1 for k in range(4)])
FILE.append(('g', 'fleches', None, 0, (r('local_vide', '', 'echelle', snd='cadenas.wav'),)))
scene('disjoncteurs', 'disj_off', "« Ouverture générale des portes » ? Ce serait trop beau...\nIl faut choisir les bons disjoncteurs.", 'neons.wav', xy=(5, 15)); retour('disjoncteurs', *LOC())
for i, c in enumerate((1, 1, 0, 1, 0, 1)): element('disjoncteurs', 'Gifs', 'Gif', A('disj_gif', f'g{i}'), 0, 'molette.wav', Image=f'Scenes/disj{i + 1}.gif', Frames=[2 if k == c else 1 for k in range(2)])   # 2 + 6 + 16 + 32 = 56 A
FILE.append(('g', 'disjoncteurs', None, 0, (r('rideaux_film', snd='rideau.wav'),)))
film('rideaux_film', 'couloir', 'rideaux', 8, 'rideaux', amb='neons.wav', xy=(6, 15)); scene('rideaux', 'rideaux', "« Ouverture générale »... c'était l'étiquette du dessus.\nMode week-end : tous les rideaux de fer sont baissés !", 'neons.wav', rep=True, xy=(7, 15)); zone('rideaux', TOUT, r('fin_rideaux'))
scene('fin_rideaux', 'fin_rideaux', "Rideaux baissés jusqu'à lundi, 7h30.\nLe rappel disait pourtant : NE TOUCHEZ À RIEN !\nJe ne me suis pas échappé...", typ=2, rep=True, xy=(8, 15))
film('escalade', 'cloture_vide_e', 'escalade', 14, 'fin_echelle', 'pas.wav', xy=(14, 6)); scene('fin_echelle', 'fin_echelle', "Libre ! J'ai atterri dans le jardin de M. Ratio.\nIl m'a offert un yaourt et ramené chez moi...\navec trois exercices pour lundi.", typ=2, rep=True, xy=(15, 6))

# ================================================================ le local de sport
NUIT = (.12, 0, 1, 1); NTOUR, NDANSE, NCHOC = 14, 124, 10
for n, tx, x in (('noir', "Le local de sport.\nIl fait complètement noir là-dedans...\nSans lumière, je n'y verrai rien.", 0), ('yeux', "Il fait complètement noir là-dedans...\nEt il y a deux yeux qui me regardent.\nJe ne rentre pas là-dedans sans lumière !", 1)):
    for t_ in ('', '_t'):
        s_ = f'sport_{n}{t_}'; scene(s_, 'noir' if n == 'noir' else 'sport_yeux', tx if not t_ else tx[:tx.rindex('\n')] + "\nHeureusement, j'ai la lampe torche !", 'neons.wav', rep=True, xy=(x, 17 if t_ else 16)); retour(s_, *COUL(snd=PORTE))
        if n == 'yeux': element(s_, 'Gifs', 'Gif', Z['chat']['yeux'], 0, Image='Scenes/yeux.gif', Frames=[0] * 8)
        if t_: zone(s_, NUIT, r('sport' if n == 'noir' else 'sport_chat', snd='molette.wav'), m=0)
scene('sport', 'sport', "Des tatamis, des plots, des ballons de basket...\nRien à manger, rien pour sortir. Du sport, quoi.", 'neons.wav', xy=(2, 16)); retour('sport', *COUL(snd=PORTE))
for i, tx in enumerate(("Un chat ! Tout vert, avec des... antennes ?!\nIl me fixe. Il a dû sentir la canette.", "« O-i-a. »\nD'accord... Il a tourné sur lui-même.", "« O-i-a. » Encore ?!\nOn dirait qu'il s'échauffe...")):
    n = f'sport_chat{i or ""}'; scene(n, 'sport_chat', tx, 'neons.wav', rep=True, xy=(3 + 2 * i, 16)); zone(n, A('sport_chat', 'chat'), r(f'chat_tour{i + 1}' if i < 2 else 'chat_danse', snd='' if i < 2 else 'coupure.wav'), m=0); retour(n, *COUL(snd=PORTE))
    if i < 2: m_ = f'chat_tour{i + 1}'; scene(m_, 'sport_chat', '', 'neons.wav', xy=(4 + 2 * i, 16)); element(m_, 'Gifs', 'Gif', Z['chat']['tour'], 0, 'oia.wav', Image='Scenes/tour.gif', Frames=[0] * (NTOUR - 1) + [2]); FILE.append(('g', m_, None, 0, (r(f'sport_chat{i + 1}'),)))
# le moteur decode la danse d'un bloc (quelques secondes) : on reste dans le noir avec les yeux, puis il lance ensemble les images et le son du GIF
film('chat_danse', 'sport_yeux', 'danse', NDANSE, '', snd='uiia.wav', amb='', xy=(8, 16), routes=(r('chat_choc', snd='choc.wav'),)); film('chat_choc', 'poussiere', 'choc', NCHOC, 'sport_trou', plus='trou', amb='', xy=(9, 16))
scene('sport_trou', 'sport_trou', "Il est passé à travers le mur.\nLe mur !\n... Et je vois la rue, de l'autre côté.", 'nuit.wav', rep=True, xy=(10, 16)); zone('sport_trou', A('sport_trou', 'trou'), r('fin_chat', snd=PAS), m=.01); retour('sport_trou', *COUL(snd=PORTE))
scene('fin_chat', 'fin_chat', "Je suis dehors. Un chat vert a tourné sur lui-même,\npuis il a traversé un mur. Et une palissade.\nJe n'ai pas compris. Personne ne me croira.", typ=2, rep=True, xy=(11, 16))

# ================================================================ 12. le hall (escalier, ascenseur) et le couloir du 2nd etage
scene('hall_rdc', 'hall_rdc', "Le hall du rez-de-chaussée.\nL'escalier monte jusqu'au 2nd étage.", 'neons.wav', xy=(0, 19)); zone('hall_rdc', A('hall_rdc', 'escalier'), r('etage', '', 'monte', snd=PAS), m=0); zone('hall_rdc', A('hall_rdc', 'ascenseur'), r('ascenseur')); retour('hall_rdc', *COUL(snd=PAS))
# en panne pour l'instant : pour le remettre en marche plus tard, ajouter ici une zone vers 'etage' avec un evenement (par exemple si='ascenseur')
scene('ascenseur', 'ascenseur', "L'ascenseur est en panne.\nIl faudra prendre l'escalier.", 'neons.wav', rep=True, xy=(1, 19)); retour('ascenseur', r('hall_rdc'))
scene('etage', 'etage', "Le couloir du 2nd étage.\nLa sortie est en bas : il faut prendre l'escalier.", 'neons.wav', xy=(2, 19)); [(zone('etage', (A('etage', k)[0], .18, A('etage', k)[2], .75), r(k), m=0), scene(k, 'etage', f"La salle {k.upper()}. Fermée à clé, elle aussi.", 'neons.wav', rep=True, xy=(4 + i, 19)), zone(k, TOUT, r('etage'))) for i, k in enumerate(('b210', 'b211'))]; zone('etage', A('etage', 'b212'), r('salle', snd=PORTE, moins='monte'), m=0); zone('etage', A('etage', 'profs'), r('lecteur', '!badge'), *BT('profs_off', 'badge !courant', snd=PORTE), *BT('profs_on', 'badge courant', snd=PORTE), m=0); zone('etage', A('etage', 'escalier'), r('palier', snd=PORTE)); retour('etage', r('salle', '!monte', snd=PORTE), r('hall_rdc', 'monte', snd=PAS, moins='monte'))
scene('palier', 'palier', "L'escalier.\nIl descend jusqu'au rez-de-chaussée.", 'neons.wav', xy=(3, 18)); zone('palier', A('palier', 'descendre'), *COUL(snd=PAS, moins='monte'), m=0); retour('palier', r('etage', snd=PORTE))
scene('lecteur', 'lecteur', "La salle des profs... Il faut un badge pour entrer.", 'neons.wav', rep=True, indices={'badge': ["Un prof a peut-être oublié son badge quelque part.\nLes objets trouvés sont gardés au CDI, au rez-de-chaussée.", "La réserve du CDI a un code : la cote d'un auteur.\nSon nom est écrit dans une assiette, à la cantine."]}, xy=(3, 19)); retour('lecteur', r('etage'))
# ================================================================ 13. l'aile du rez-de-chaussee, la cantine et le CDI : le badge de la salle des profs
def clavier(s, code, question, *routes):
    FILE.append(('t', s, code, question, routes))
    for k in list('1234567890') + ['OK']: element(s, 'TextAreas', 'TextArea', A(s, 't' + k), .004, 'touche.wav' if k == 'OK' else 'TouchesDigicode.wav', Behaviour=3 if k == 'OK' else 0, Text='' if k == 'OK' else k)
scene('aile', 'aile', "L'aile de chimie et d'arts plastiques.\nEt au fond, la cantine.", 'neons.wav', xy=(0, 20)); [zone('aile', A('aile', k), r(k, snd=PORTE), m=0) for k in ('chimie', 'arts', 'cantine')]; retour('aile', *COUL(snd=PAS))
scene('cantine', 'cantine', "La cantine. Ça sent encore la soupe.", 'neons.wav', xy=(1, 20)); zone('cantine', A('cantine', 'soupe'), r('soupe')); zone('cantine', A('cantine', 'livraison'), r('livraison'), m=0); RCO = (r('cour', 'parcour !gants', snd=PAS, moins='parcour'), r('cour_vide', 'parcour gants', snd=PAS, moins='parcour'))
zone('cantine', A('cantine', 'cour'), *[{**o, 'si': o['si'] + ['!parcour'], 'plus': o['plus'] + ['parcantine']} for o in VCD], *RCO, m=0); retour('cantine', r('aile', '!parcour', snd=PORTE), *RCO)
scene('soupe', 'soupe', "Une soupe aux vermicelles... en forme de lettres !\nCinq lettres en désordre. On dirait un nom.", 'neons.wav', xy=(2, 20)); retour('soupe', r('cantine'))
scene('cdi', 'cdi', "Le CDI. Des livres, des livres...\net une réserve fermée par un code.", 'neons.wav', xy=(3, 20)); zone('cdi', A('cdi', 'catalogue'), r('catalogue')); zone('cdi', (*A('cdi', 'reserve')[:3], .69), r('reserve', '!reserve'), r('reserve_ouverte', 'reserve !badge'), r('reserve_vide', 'reserve badge'), m=0); retour('cdi', *COUL(snd=PORTE))
scene('catalogue', 'catalogue', "Le catalogue du CDI.\nChaque auteur a sa cote : un numéro à quatre chiffres.", 'neons.wav', xy=(4, 20)); retour('catalogue', r('cdi'))
scene('reserve', 'reserve', "La réserve du CDI. Il faut un code à quatre chiffres.", 'neons.wav', indices={'cote': ["La documentaliste parle d'une soupe.\nLa cantine est au bout de l'aile de chimie.", "Cinq lettres dans l'assiette : E, N, V, R, E.\nRemets-les dans l'ordre, puis cherche dans le catalogue.", "C'est Jules VERNE. Sa cote est 8427."]}, xy=(5, 20)); retour('reserve', r('cdi')); clavier('reserve', '8427', 'Réserve', r('reserve_ouverte', '', 'reserve', snd='cadenas.wav'))
scene('reserve_ouverte', 'reserve_ouverte', "Des livres anciens, des objets trouvés...\net le badge de M. Ratio !", 'neons.wav', oter=['cote'], xy=(6, 20)); zone('reserve_ouverte', A('reserve_ouverte', 'badge'), r('reserve_vide', '', 'badge', snd=PIECE), m=0); retour('reserve_ouverte', r('cdi')); scene('reserve_vide', 'reserve_vide', "+ Badge de la salle des profs", 'neons.wav', oter=['cote', 'badge'], xy=(7, 20)); retour('reserve_vide', r('cdi'))
# ================================================================ 14. chimie, arts plastiques, puis la porte des livraisons (fin)
scene('chimie', 'chimie', "La salle de chimie.\nTous ces liquides colorés... Si je les mélangeais ?", 'neons.wav', xy=(0, 21)); zone('chimie', A('chimie', 'periodique'), r('periodique'), m=0); zone('chimie', A('chimie', 'fioles'), r('boum'), m=0); retour('chimie', r('aile', snd=PORTE))
zone('chimie', A('chimie', 'armoire'), r('armoire', '!armoire'), r('armoire_ouverte', 'armoire !revel'), r('armoire_vide', 'armoire revel'), m=0); scene('periodique', 'periodique', "Le tableau périodique des éléments.\nChaque élément a son numéro.", 'neons.wav', xy=(1, 21)); retour('periodique', r('chimie'))
film('boum', 'chimie', 'boum', 13, 'mort_chimie', 'choc.wav', amb='neons.wav', xy=(0, 22)); scene('mort_chimie', 'mort_chimie', "C'était pourtant écrit : ne rien mélanger.\n(Clique pour revenir en arrière.)", rep=True, xy=(1, 22)); zone('mort_chimie', TOUT, r('chimie'))
scene('armoire', 'armoire', "L'armoire à produits. Il faut un code à quatre chiffres.", 'neons.wav', indices={'cafe': ["Ca et Fe : ce ne sont pas que les lettres du café.\nCe sont aussi deux éléments chimiques.", "Le tableau périodique est affiché au mur.\nChaque élément porte un numéro, en rouge.", "Ca, le calcium : 20. Fe, le fer : 26. Le code est 2026."]}, xy=(2, 21)); retour('armoire', r('chimie')); clavier('armoire', '2026', 'Armoire', r('armoire_ouverte', '', 'armoire', snd='cadenas.wav'))
scene('armoire_ouverte', 'armoire_ouverte', "Un révélateur d'encre invisible !\nÇa pourrait servir.", 'neons.wav', oter=['cafe'], xy=(3, 21)); zone('armoire_ouverte', A('armoire_ouverte', 'reve'), r('armoire_vide', '', 'revel', snd=PIECE), m=0); retour('armoire_ouverte', r('chimie')); scene('armoire_vide', 'armoire_vide', "+ Révélateur d'encre invisible", 'neons.wav', oter=['cafe'], xy=(4, 21)); retour('armoire_vide', r('chimie'))
scene('arts', 'arts', "La salle d'arts plastiques.\nLe meuble du fond est fermé par une drôle de serrure.", 'neons.wav', xy=(5, 21)); [zone('arts', A('arts', k), r(k), m=0) for k in ('nature', 'cercle')]; zone('arts', A('arts', 'meuble'), r('meuble', '!couleurs'), r('toile', 'couleurs !toile'), r('toile_code', 'couleurs toile'), m=0); retour('arts', r('aile', snd=PORTE))
for n, tx, x in (('nature', "Une tomate, un citron, une orange.\nC'est joli. Et ça donne faim.", 6), ('cercle', "Le cercle des couleurs.", 7)): scene(n, n, tx, 'neons.wav', xy=(x, 21)); retour(n, r('arts'))
scene('meuble', 'meuble', "Une serrure à couleurs...", 'neons.wav', indices={'couleurs': ["« Les contraires du tableau » : regarde les trois fruits.", "Sur le cercle des couleurs, deux couleurs face à face\nsont contraires.", "Tomate : vert. Citron : violet. Orange : bleu."]}, xy=(8, 21)); retour('meuble', r('arts'))
for i, c in enumerate((3, 5, 4)): element('meuble', 'Gifs', 'Gif', A('meuble_gif', f'g{i}'), 0, 'molette.wav', Image=f'Scenes/couleur{i + 1}.gif', Frames=[2 if k == c else 1 for k in range(6)])   # vert, violet, bleu
FILE.append(('g', 'meuble', None, 0, (r('toile', '', 'couleurs', snd='cadenas.wav'),)))
for n, tx, x in (('toile', "Une toile blanche, enfermée à clé ?\nIl y a forcément quelque chose dessus...", 9), ('toile_seche', "De l'encre invisible, peut-être ?\nIl me faudrait un produit de la salle de chimie.", 10)): scene(n, 'toile', tx, 'neons.wav', rep=n != 'toile', oter=['couleurs'], xy=(x, 21)); zone(n, A('toile', 'toile'), r('toile_seche', '!revel', snd='molette.wav'), r('toile_code', 'revel', 'toile', snd=BOIT), m=0); retour(n, r('arts'))
scene('toile_code', 'toile_code', "Le révélateur fait apparaître quatre formes !", 'neons.wav', oter=['couleurs'], xy=(11, 21)); retour('toile_code', r('arts'))
scene('livraison', 'livraison', "La porte des livraisons. Elle donne sur la rue !\nIl faut un code à quatre chiffres.", 'neons.wav', indices={'livraison': ["Le chef a peint son code sur une toile,\nenfermée dans le meuble de la salle d'arts plastiques.", "La toile a l'air blanche ? Il y a un révélateur\ndans l'armoire de la salle de chimie.", "Triangle, hexagone, carré, octogone : 3, 6, 4, 8."]}, xy=(3, 22)); retour('livraison', r('cantine')); clavier('livraison', '3648', 'Livraisons', r('livreur', snd='cadenas.wav'))
scene('livreur', 'livreur', "« Livraison ! Cent kilos de vermicelles ! »\n« Un prof ?! À cette heure-ci ? »\n« Bon, poussez-vous, je suis pressé. »", oter=['livraison'], xy=(4, 22)); zone('livreur', TOUT, r('fin_livraison'))
scene('fin_livraison', 'fin_livraison', "00h10. Sorti par la porte des vermicelles !\nLundi, à la cantine, je reprendrai deux fois des pâtes.", typ=2, rep=True, xy=(5, 22))

# ================================================================ 14 bis. la musique
# Le moteur garde la musique quand la scene suivante a le meme fichier, et la relance du debut sinon : une seule musique par grande zone, et
# le meme fichier pour les animations de marche que pour leur arrivee.  Il ignore Volume : le volume est regle dans les fichiers (musique/musiques.py).
# Sans musique expres : le reveil, les accidents, les mauvaises fins, le directeur, le local de sport et le chat.
MUSIQUE = {
    'menu': 'menu aide credits parametres',
    'ecole': 'salle porte* horaires telephone postit fenetre fenetre_t cadenas cartable* pc_* courrier pendule* piles_prises* sos_* voisine marche1 couloir casier* digicode plan local* fleches disjoncteurs hall_rdc ascenseur palier etage b210 b211 lecteur',
    'profs': 'profs_* cafe_* tasse prise_* carton* frigo* banquette* liege note_* coffre* corrige dodo nuit_blanche',
    'cour': 'marche2 cour cour_vide gants* cloture* torche_prise* sac_* cahier escalade marche3 dehors*',
    'aile': 'aile cantine soupe cdi catalogue reserve* chimie periodique armoire* arts nature cercle meuble toile* livraison',
    'fin': 'pompiers livreur directeur_porte fin_sos fin_echelle fin_chat fin_livraison fin_message fin_cafe fin_dodo* fin_directeur',
    'fin_code': 'fin'}
for m, L in MUSIQUE.items():
    for q in L.split():
        V = [n for n in S if (n.startswith(q[:-1]) if q[-1] == '*' else n == q)]; assert V, q
        for n in V: assert 'musique' not in S[n]['Ambience']['Path'], n; S[n]['Ambience'] = son(f'musique_{m}.ogg', True, .5)

# ================================================================ 15. l'horloge du jeu
# Le moteur n'a pas de minuterie. Une image invisible (horloge.gif) fait un tour en 40 s dans chaque scene, et reprend ou elle en etait
# quand on y revient. A chaque tour, une transition ajoute l'evenement suivant : m1, m2... m90. Le 90e tour (60 min) ajoute "tard".
# Une transition vers la meme scene est invisible mais ne se produit qu'une fois par visite : les scenes ou l'on reste longtemps ont donc
# une jumelle identique ("_b"), et l'horloge fait passer de l'une a l'autre.
# Le temps commence dans chaque scene est perdu si l'on n'y revient pas : on enleve quelques tours a ceux qui ont visite beaucoup de scenes.
TOURS, IMAGES = 90, 60; RAPIDE = ((80, 'courant'), (84, 'dehors !courant')); LONGUES = 'salle couloir cour cour_vide profs_off profs_on profs_off_o profs_on_o hall_rdc etage aile cantine cdi chimie arts'.split()
for h in LONGUES:
    o = S[h]; scene(h + '_b', h, amb='', xy=(0, 0)); b = S[h + '_b']; b.update(Ambience=dict(o['Ambience']), CuesToRemove=list(o['CuesToRemove']), Rect=[o['Rect'][0] + 60, o['Rect'][1] + 60, 400, 400]); FILE += [(q, h + '_b', z, m, x) for q, s_, z, m, x in FILE if s_ == h]
SANS = {n for n in S if n[:4] == 'sos_'} | {'surpris', 'pompiers', 'rideaux', 'local_ferme', 'torche_prise', 'torche_prise_p', 'piles_prises', 'piles_prises_t', 'corrige'} | {'menu', 'aide', 'credits', 'parametres', 'cadenas', 'directeur', 'directeur_porte', 'pc_on', 'courrier', 'livreur', 'ascenseur', 'lecteur', 'toile_seche', 'b210', 'b211'} | {f'dehors{l}{c}' for l, c in FINS}; HEURE = [n for n in S if n not in SANS and not S[n]['Gifs'] and S[n]['SceneType'] == 0]
for n in HEURE:
    element(n, 'Gifs', 'Gif', (1, .9, 1, .9), 0, Image='Scenes/horloge.gif', Frames=[0] * IMAGES + [2]); S[n]['Gifs'][-1].update(Pos=[1.02, .9], Size=[.005, .005]); jum = n[:-2] if n.endswith('_b') else n + '_b' if n in LONGUES else n; fin_ = 'directeur_vient' if n.startswith('couloir') else jum
    L_ = [r(fin_ if j == TOURS else jum, (f'm{j - 1} ' if j > 1 else '') + f'!m{j} !tard' + ''.join(' !' + e.split()[0] for a, e in RAPIDE if j >= a), f'm{j}' + (' tard' if j == TOURS else '')) for j in range(1, TOURS + 1)] + [r(fin_, f'm{a - 1} {e} !tard', 'tard') for a, e in RAPIDE]
    FILE.append(('g', n, None, 0, L_))

for q, s, z, m, routes in FILE:
    if q == 'z': de = element(s, 'ClickAreas', 'ClickArea', z, m)
    elif q == 'r': de = element(s, 'Objects', 'SimpleObject', (.018, .76, .098, .76 + .08 * W / H), 0, EventsRequired=[], Image='Objects/Retour.png', PuzzlePiece=False)
    for o in routes:
        k = dict(si=o['si'], plus=o['plus'], moins=o['moins'], fondu=o['fondu'], snd=o['snd'])
        if q == 'z': lien('ClickAreaToScene', de, o['vers'], **k)
        elif q == 'r': lien('ObjectToScene', de, o['vers'], **k)
        elif q == 'g': lien('SceneToScene', S[s]['Path'], o['vers'], Riddle={'Gif': {}, 'MaxTime': 'none', 'Which': 'Gif'}, **k)
        else: lien('SceneToScene', S[s]['Path'], o['vers'], Riddle={'MaxTime': 'none', 'Text': {'Expected': z or '63686568', 'FuzzyMatches': [], 'IfCorrect': 'Clic !' if z else 'Enfin !', 'IfWrong': 'Code refusé.' if z else 'Mot de passe refusé.', 'Question': m or ('Coffre' if z else 'Digicode'), 'UseStars': False}, 'Which': 'Text'}, **k)
if len(sys.argv) > 4:   # essai : demarrer sur une autre scene
    for s in S.values(): s['SceneType'] = 0 if s['SceneType'] == 1 else s['SceneType']
    S[sys.argv[4]]['SceneType'] = 1
proc['Scenes'] = list(S.values()); proc['Transitions'] = T
if __name__ == '__main__': open(OUT, 'w', encoding='utf8', newline='\n').write(t[:80] + json.dumps(proc, indent=1, ensure_ascii=False) + t[-68:]); print(len(S), 'scenes', len(T), 'transitions')
