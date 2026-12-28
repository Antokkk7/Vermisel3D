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
def film(nom, img, gif, n, vers, snd='', plus='', amb='nuit.wav', texte='', xy=(0, 0), routes=None):
    scene(nom, img, texte, amb, xy=xy); element(nom, 'Gifs', 'Gif', (0, 0, 1, 1), 0, snd, Image=f'Scenes/{gif}.gif', Frames=[0] * (n - 1) + [2]); FILE.append(('g', nom, None, 0, routes or (r(vers, '', plus),)))
# le couloir : passe 45 minutes de jeu (evenement "tard"), le directeur y arrive
def COUL(si='', **k): return (r('couloir', (si + ' !tard').strip(), **k), r('directeur_vient', (si + ' tard').strip(), **k))
# le carton est sous la table de la cafetiere ; une fois ouvert (evenement "boite") il est devant la banquette : scenes "_o"
def BT(nom, si='', **k): return (r(nom, (si + ' !boite').strip(), **k), r(nom + '_o', (si + ' boite').strip(), **k))
TOUT = (0, 0, 1, 1); A = lambda v, k: Z[v][k]

# ================================================================ 0. le menu
scene('menu', 'menu', typ=1, xy=(-1, 0)); scene('aide', 'aide', xy=(-1, 1)); scene('credits', 'credits', xy=(-1, 2))
for k, v in (('jouer', 'bureau'), ('aide', 'aide'), ('credits', 'credits')): zone('menu', A('tableau_menu', k), r(v, snd='molette.wav'))
retour('aide', r('menu')); retour('credits', r('menu'))
# ================================================================ 1. la salle de classe
PIECES = [(a, b, c) for a in (0, 1) for b in (0, 1) for c in (0, 1)]; PCN = lambda p: 'pc_%d%d%d' % p; PCC = lambda p: ' '.join(('' if x else '!') + n for x, n in zip(p, ('tour', 'cable', 'souris')))
PC_R = [r(PCN(p), PCC(p)) for p in PIECES if sum(p) < 3] + [r('pc_111', PCC((1, 1, 1)) + ' !gants'), r('pc_gants', PCC((1, 1, 1)) + ' gants')]
scene('bureau', 'bureau', "Hum...\nHein ?...\nJe me suis endormi ?\nQuelle heure est-il !?", xy=(0, 0)); zone('bureau', TOUT, r('salle', snd=CHAISE))
scene('salle', 'salle', "Plus personne... et tout est éteint.\nIl faut que je sorte d'ici.", indices={'cle': ["Le prof a laissé un mot, collé sur son écran.", "Le cadenas attend une heure, en quatre chiffres.\n8h25 s'écrirait 0825.", "Les horaires des sonneries sont affichés à côté de la porte.\nÀ quelle heure finissent les cours le vendredi ?"]}, xy=(1, 0))
p, h = A('salle', 'porte'), A('salle', 'horaires'); zone('salle', (p[0], p[1], h[2], p[3]), r('porte')); zone('salle', A('salle', 'fenetre'), r('fenetre'), m=.03); zone('salle', A('salle', 'telephone'), r('telephone')); zone('salle', A('salle', 'postit'), r('postit')); e = A('salle', 'ecran'); zone('salle', (.845, e[1], 1, .80), *PC_R, m=0); zone('salle', A('salle', 'sac'), r('cadenas', '!ouvert'), r('cartable', 'ouvert !cle', snd=SAC), r('cartable_vide', 'cle', snd=SAC))
for n, tx in (('porte', "La porte de la salle.\nPourvu qu'elle soit ouverte..."), ('porte_fermee', "La porte est fermée ?!\nJe suis enfermé et c'est vendredi soir ?!")): scene(n, 'porte', tx, rep=n != 'porte', xy=(2, 0 if n == 'porte' else 1)); zone(n, A('porte', 'poignee'), r('porte_fermee', '!cle', fondu=0, snd='molette.wav'), r('marche1', 'cle !hall', snd=PORTE), *COUL('cle hall', snd=PORTE), m=0); zone(n, A('porte', 'horaires'), r('horaires')); retour(n, r('salle'))
scene('horaires', 'horaires', "Les horaires des sonneries.", xy=(3, 0)); retour('horaires', r('porte'))
scene('telephone', 'telephone', "Plus de batterie...", rep=True, xy=(1, 1)); retour('telephone', r('salle')); scene('postit', 'postit', xy=(1, 2)); retour('postit', r('salle'))
scene('fenetre', 'fenetre', "Il fait déjà nuit noire...\nIl est au minimum 22h.\nC'est haut, quand même.", xy=(0, 1)); zone('fenetre', A('fenetre', 'saut'), r('chute')); retour('fenetre', r('salle'))
film('chute', 'fenetre', 'chute', 9, 'mort_chute', MORT, xy=(0, 2)); scene('mort_chute', 'mort_chute', "Sauter par la fenêtre : mauvaise idée.\n(Clique pour revenir en arrière.)", rep=True, xy=(0, 3)); zone('mort_chute', TOUT, r('salle'))
scene('cadenas', 'cadenas', "Le sac du prof ! Fermé par un cadenas à quatre chiffres.", xy=(3, 1)); CODE = '1735'
for i, c in enumerate(CODE): element('cadenas', 'Gifs', 'Gif', Z['cadenas_gif'][f'g{i}'], 0, 'molette.wav', Image=f'Scenes/molette{i + 1}.gif', Frames=[2 if str(k) == c else 1 for k in range(10)])
FILE.append(('g', 'cadenas', None, 0, (r('cartable', '', 'ouvert', snd='cadenas.wav'),))); retour('cadenas', r('salle'))
scene('cartable', 'cartable', "Clic ! Des copies, des livres...\net une clé !", xy=(4, 1)); zone('cartable', A('cartable', 'cle'), r('cartable_vide', '', 'cle', 0, PIECE)); retour('cartable', r('salle')); scene('cartable_vide', 'cartable_vide', "+ Clé de la salle B12", oter=['cle'], xy=(5, 1)); retour('cartable_vide', r('salle'))
film('marche1', 'noir', 'marche_couloir', 14, 'couloir', 'pas.wav', amb='neons.wav', xy=(4, 0), routes=COUL(plus='hall'))
# ================================================================ 2. le couloir
scene('couloir', 'couloir', "Il n'y a plus personne dans le collège...", 'neons.wav', indices={'mot': ["Le mot de passe de la sortie est coupé en deux.\nIl y a un morceau dans la cour, l'autre en salle des profs.", "La machine à café est débranchée.\nToucher cette prise à mains nues serait une très mauvaise idée.", "Le gardien a oublié ses gants dans la cour, près des ballons.", "Le premier morceau est sur une photo, dans le sac bleu.\nLe second est au fond d'une tasse de café."]}, xy=(5, 0))
zone('couloir', A('couloir', 'profs'), *BT('profs_off', '!courant'), *BT('profs_on', 'courant')); zone('couloir', (.655, .36, .955, .86), r('marche2', '!dehors', 'dehors', snd=PAS), r('cour', 'dehors !gants', snd=PAS), r('cour_vide', 'dehors gants', snd=PAS)); zone('couloir', A('couloir', 'digicode'), r('digicode'), m=.02); zone('couloir', A('couloir', 'casier'), r('casier', '!cable'), r('casier_vide', 'cable'), m=0); retour('couloir', r('salle', snd=PORTE))
# ================================================================ 3. la cour
film('marche2', 'noir', 'marche_cour', 14, 'cour', 'pas.wav', xy=(6, 2))
VC = lambda **k: (r('cour', '!gants', **k), r('cour_vide', 'gants', **k)); VS = [(l, c) for l in (0, 1) for c in (0, 1)]; NS = lambda l, c: f"sac_{'vide' if l else 'lu'}_{'crash' if c else 'ok'}"; COND = lambda l, c: f"{'' if l else '!'}lu {'' if c else '!'}crash"
for n in ('cour', 'cour_vide'): scene(n, n, "La cour de récré.\nQuelqu'un a oublié son sac au pied de l'arbre." if n == 'cour' else '', xy=(7, 2 if n == 'cour' else 3)); zone(n, A(n, 'sac'), *[r(NS(l, c), COND(l, c), snd=SAC) for l, c in VS], m=.02); zone(n, A(n, 'ballons'), r('gants' if n == 'cour' else 'gants_vide')); zone(n, A(n, 'cloture'), r('cloture'), m=.02); retour(n, *COUL(snd=PAS))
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
for n, tx, y in (('off', "La salle des profs.\nUn petit café me réveillerait.", -1), ('on', '', -2), ('off_o', '', -3), ('on_o', '', -4)):
    p, q = 'profs_' + n, 'cafe_' + n; scene(p, p, tx, 'neons.wav', xy=(6, y)); zone(p, A(p, 'cafe'), r(q)); zone(p, A(p, 'prise'), r('prise_' + n.split('_')[0]), m=.02); retour(p, *COUL()); f = A(p, 'frigo'); zone(p, (0, 0, f[2], .72), r('frigo', '!souris'), r('frigo_vide', 'souris'), m=0)
    zone(p, A(p, 'carton'), *((r('carton', '!tour'), r('carton_vide', 'tour')) if n.endswith('_o') else (r('carton', '', 'boite', snd=CHAISE),)), m=0); zone(p, A(p, 'banquette'), r('banquette_o' if n.endswith('_o') else 'banquette'))
    scene(q, q, "La machine à café est éteinte...\nIl n'y a plus de courant ?" if n[:2] == 'of' else "Elle marche ! Et cette tasse est encore tiède...", 'neons.wav', xy=(7, y)); retour(q, r(p))
    if n[:2] == 'on': zone(q, A(q, 'tasse'), r('tasse', '', 'cafe', snd=BOIT))
scene('tasse', 'tasse', "Il y a quelque chose d'écrit au fond de la tasse !", 'neons.wav', oter=['mot'], xy=(8, -2)); retour('tasse', *BT('cafe_on'))
scene('prise_off', 'prise_off', "Le câble de la machine à café est débranché.", 'neons.wav', xy=(7, 0)); zone('prise_off', A('prise_off', 'prise'), r('electrocution', '!gants'), r('prise_on', 'gants', 'courant', 0, 'cadenas.wav')); retour('prise_off', *BT('profs_off'))
film('electrocution', 'prise_off', 'electrocution', 8, 'mort_prise', 'bzzt.wav', amb='neons.wav', xy=(8, 0)); scene('mort_prise', 'mort_prise', "À mains nues, dans une prise abîmée...\n(Clique pour revenir en arrière.)", rep=True, xy=(8, -1)); zone('mort_prise', TOUT, *BT('profs_off'))
scene('prise_on', 'prise_on', "Avec les gants, aucun danger.\nLa machine à café redémarre !", 'neons.wav', xy=(9, 0)); retour('prise_on', *BT('profs_on'))
# ================================================================ 5. la sortie
scene('digicode', 'digicode', "Un code ?", 'neons.wav', indices={'hexa': ["Le cahier de l'élève explique comment une machine écrit les lettres.", "L'ordre de l'alphabet : a = 61, b = 62... donc c = 63.\nEt e vient juste après d = 64.", "Il faut écrire le morceau 1/2 (ch), puis le morceau 2/2 (eh)."]}, xy=(6, 0)); retour('digicode', *COUL())
for k in list('1234567890') + ['OK']: element('digicode', 'TextAreas', 'TextArea', A('digicode', 't' + k), .004, 'touche.wav' if k == 'OK' else 'TouchesDigicode.wav', Behaviour=3 if k == 'OK' else 0, Text='' if k == 'OK' else k)
FINS = {(0, 0): "Je suis enfin dehors... mais il est 23h30 !", (0, 1): "Je suis enfin dehors ! Il est 23h30.\nJe me sens quand même un peu mal pour l'enfant\nqui a perdu son Pokémon à cause de moi...", (1, 0): "Je suis enfin dehors ! Il est 23h45, mais je n'ai pas faim,\nhéhé...", (1, 1): "Je suis enfin dehors ! Il est 23h45, je n'ai pas faim...\nmais cet élève va me détester lundi."}
film('marche3', 'noir', 'marche_rue', 14, 'fin', 'pas.wav', xy=(9, 5))
for (l, c), tx in FINS.items(): n = f'dehors{l}{c}'; scene(n, 'rue', tx, oter=['mot', 'hexa'], xy=(6 + l * 2 + c, 5)); zone(n, TOUT, r('marche3')); FILE.append(('t', 'digicode', None, 0, (r(n, COND(l, c)),)))
scene('fin', 'fin', "Merci de m'avoir aidé à sortir du collège, ahahah...\nHein, mais où allez-vous ?\nFaire de la danse ? OK, pas de problème alors !", 'PKM XY Prof Sycamores theme.ogg', typ=2, rep=True, vol=.7, xy=(10, 5))

# ================================================================ 6. reparer l'ordinateur du prof et ecrire au directeur
VP = (*BT('profs_off', '!courant'), *BT('profs_on', 'courant')); MANQUE = ("une tour (en salle des profs ?)", "un câble (dans un casier ?)", "une souris (en salle des profs ?)")
for n, x, tx, plus, ou, xy in (('carton', 'tour', "Je tire le carton de la salle info...\n« Vieux PC. » Intéressant.", "+ Unité centrale\nOuf, c'est lourd !", VP, (0, 7)), ('frigo', 'souris', "Il y a une souris dans le frigo !?\nAh... une souris d'ordinateur. Ouf.", "+ Souris d'ordinateur", VP, (2, 7)), ('casier', 'cable', "Un casier mal fermé...\nTiens, un câble d'alimentation !", "+ Câble d'alimentation", COUL(), (4, 7))):
    a = 'neons.wav'; scene(n, n, tx, a, xy=xy); zone(n, A(n, x), r(n + '_vide', '', x, 0, PIECE), m=.02); retour(n, *ou); scene(n + '_vide', n + '_vide', plus, a, xy=(xy[0] + 1, 7)); retour(n + '_vide', *ou)
for i, p in enumerate(PIECES):
    l = [m for x, m in zip(p, MANQUE) if not x]; tx = "L'ordinateur du prof... Quelqu'un a pris sa tour et sa souris !\nS'il marchait, je pourrais écrire au directeur.\nIl me faudrait une autre tour, un câble et une souris." if sum(p) == 0 else 'Il me manque encore :\n' + '\n'.join(l) if l else "J'ai toutes les pièces !\nMais cette multiprise a l'air dangereuse sans gants..."
    scene(PCN(p), 'pc', tx, rep=True, xy=(i, 8)); retour(PCN(p), r('salle'))
scene('pc_gants', 'pc', "J'ai toutes les pièces, et les gants du gardien.\nIl n'y a plus qu'à brancher !", rep=True, xy=(8, 8)); retour('pc_gants', r('salle')); BR = (.14, 0, 1, 1)
zone('pc_111', BR, r('electrocution_pc'), m=0); zone('pc_gants', BR, r('pc_on', snd='cadenas.wav'), m=0)
film('electrocution_pc', 'pc', 'electrocution_pc', 8, 'mort_pc', 'bzzt.wav', xy=(7, 9)); scene('mort_pc', 'mort_prise', "À mains nues, dans une multiprise abîmée...\n(Clique pour revenir en arrière.)", rep=True, xy=(6, 9)); zone('mort_pc', TOUT, r('salle'))
scene('pc_on', 'pc_on', "Il démarre !\nEt le directeur est encore en ligne sur la messagerie !", xy=(9, 8)); zone('pc_on', A('pc_on', 'ecran'), r('courrier', snd='molette.wav')); scene('courrier', 'courrier', xy=(10, 8)); zone('courrier', (1380 / W, 870 / H, 1860 / W, 1000 / H), r('attente', snd='touche.wav')); retour('courrier', r('pc_on'))
film('attente', 'noir', 'attente', 8, 'directeur_porte', xy=(11, 8)); scene('directeur_porte', 'porte_dir', "06h45. La porte s'ouvre enfin !\n« J'ai lu ton message. Rien de cassé ? »\n« Beau travail sur cet ordinateur ! Allez, je te ramène. »", xy=(12, 8)); zone('directeur_porte', TOUT, r('fin_message'))
scene('fin_message', 'fin_message', "06h45. Le directeur m'a ramené chez moi.\nQui a dit que la techno ne servait à rien ?", typ=2, rep=True, xy=(13, 8))
# ================================================================ 7. dormir en salle des profs : les deux mauvaises fins
for n, y in (('banquette', 7), ('banquette_o', 6)): scene(n, n, "Une banquette, un coussin, un plaid...\nJe pourrais m'allonger un petit peu ?", 'neons.wav', rep=True, xy=(6, y)); zone(n, A(n, 'lit'), r('dodo', '!cafe'), r('nuit_blanche', 'cafe'), m=0); retour(n, *VP)
film('dodo', 'noir', 'dodo', 8, 'fin_dodo', amb='neons.wav', xy=(7, 7), routes=BT('fin_dodo')); film('nuit_blanche', 'noir', 'nuit_blanche', 9, 'fin_cafe', amb='neons.wav', xy=(9, 7))
scene('fin_cafe', 'fin_cafe', "Avec tout ce café, impossible de fermer l'œil !\nJ'ai fixé le plafond jusqu'au matin.\nUne nuit entière au collège : je ne me suis pas échappé !", typ=2, rep=True, xy=(10, 7))
for n, y in (('fin_dodo', 7), ('fin_dodo_o', 6)): scene(n, n, "Samedi, 11h. J'ai dormi comme une souche...\net le collège est fermé jusqu'à lundi.\nJ'ai passé la nuit ici : je ne me suis pas échappé !", typ=2, rep=True, xy=(8, y))
# ================================================================ 8. au bout de 45 minutes : le directeur dans le couloir
film('directeur_vient', 'couloir', 'directeur_vient', 8, 'directeur', 'pas.wav', amb='neons.wav', xy=(5, 1)); scene('directeur', 'directeur', "06h45. Des pas... une lampe... Il y a quelqu'un !\n« Qui est là ?! Mais... que fais-tu ici à cette heure ? »\n« J'ai oublié mon téléphone pour le week-end. »\n« Une chance pour toi ! Allez, viens, je te ramène. »", 'neons.wav', xy=(6, 1)); zone('directeur', TOUT, r('fin_directeur'))
scene('fin_directeur', 'fin_directeur', "06h45. Dehors, enfin... grâce à un téléphone oublié !\nJe n'ai pas trouvé la sortie, mais je dormirai dans mon lit.", typ=2, rep=True, xy=(7, 1))

# ================================================================ 9. l'horloge du jeu
# Le moteur n'a pas de minuterie. Une image invisible (horloge.gif) fait un tour en 30 s dans chaque scene, et reprend ou elle en etait
# quand on y revient. A chaque tour, une transition ajoute l'evenement suivant : m1, m2... m90. Le 90e tour (45 min) ajoute "tard".
# Une transition vers la meme scene est invisible mais ne se produit qu'une fois par visite : les scenes ou l'on reste longtemps ont donc
# une jumelle identique ("_b"), et l'horloge fait passer de l'une a l'autre.
# Le temps commence dans chaque scene est perdu si l'on n'y revient pas : on enleve quelques tours a ceux qui ont visite beaucoup de scenes.
TOURS, IMAGES = 90, 60; RAPIDE = ((80, 'courant'), (84, 'dehors !courant')); LONGUES = 'salle couloir cour cour_vide profs_off profs_on profs_off_o profs_on_o'.split()
for h in LONGUES:
    o = S[h]; scene(h + '_b', h, amb='', xy=(0, 0)); b = S[h + '_b']; b.update(Ambience=dict(o['Ambience']), CuesToRemove=list(o['CuesToRemove']), Rect=[o['Rect'][0] + 60, o['Rect'][1] + 60, 400, 400]); FILE += [(q, h + '_b', z, m, x) for q, s_, z, m, x in FILE if s_ == h]
SANS = {'menu', 'aide', 'credits', 'cadenas', 'directeur', 'directeur_porte', 'pc_on', 'courrier'} | {f'dehors{l}{c}' for l, c in FINS}; HEURE = [n for n in S if n not in SANS and not S[n]['Gifs'] and S[n]['SceneType'] == 0]
for n in HEURE:
    element(n, 'Gifs', 'Gif', (1, .9, 1, .9), 0, Image='Scenes/horloge.gif', Frames=[0] * IMAGES + [2]); S[n]['Gifs'][-1].update(Pos=[1.02, .9], Size=[.005, .005]); jum = n[:-2] if n.endswith('_b') else n + '_b' if n in LONGUES else n; fin_ = 'directeur_vient' if n.startswith('couloir') else jum
    L_ = [r(fin_ if j == TOURS else jum, (f'm{j - 1} ' if j > 1 else '') + f'!m{j} !tard' + ''.join(' !' + e.split()[0] for a, e in RAPIDE if j >= a), f'm{j}' + (' tard' if j == TOURS else '')) for j in range(1, TOURS + 1)] + [r(fin_, f'm{a - 1} {e} !tard', 'tard') for a, e in RAPIDE]
    FILE.append(('g', n, None, 0, L_))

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
if __name__ == '__main__': open(OUT, 'w', encoding='utf8', newline='\n').write(t[:80] + json.dumps(proc, indent=1, ensure_ascii=False) + t[-68:]); print(len(S), 'scenes', len(T), 'transitions')
