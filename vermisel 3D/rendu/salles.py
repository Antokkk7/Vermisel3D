"""Les nouvelles salles : hall et ascenseur, couloir du 2nd etage, aile du rez-de-chaussee, CDI, chimie, arts plastiques, cantine.
Execute par rendu.py (memes outils, memes matieres).  Echelle des salles : 3 unites par metre."""
# ---------------------------------------------------------------- outils
def groupe(loc, rz, s, f):
    """f construit autour de (0, 0, 0), adosse au mur y = 0 et tourne vers -y ; le tout est ensuite pose en loc"""
    L_ = nouveaux(f); e = O.new('groupe', None); sc.collection.objects.link(e); e.location = loc; e.scale = (s,) * 3; e.rotation_euler = (0, 0, rz)
    for o in L_:
        if o.parent is None: o.parent = e
    return L_
nuitv = D.materials['R_gvit'].copy(); nuitv.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .22   # la nuit derriere les vitres
def boites(n, L_, m):   # beaucoup de boites dans un seul objet
    V_, F = [], []
    for a, b in L_:
        k = len(V_); V_ += [(x, y, z) for z in (a[2], b[2]) for x, y in ((a[0], a[1]), (b[0], a[1]), (b[0], b[1]), (a[0], b[1]))]; F += [tuple(k + i for i in f) for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]
    me = D.meshes.new(n); me.from_pydata(V_, [], F); return lie(O.new(n, me), m)
def verrec(nom, c, t=.75):
    m = W(nom, c, rug=.06, coat=.5); m.node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value = t; return m
def piece(q, x0, x1, y0, y1, h, m, sol, fond=True):
    boite('ns', q(x0, y0, -.2), q(x1, y1, 0), sol); boite('ns', q(x0, y0, h), q(x1, y1, h + .3), plafond); boite('ns', q(x0 - .3, y0, 0), q(x0, y1, h), m); boite('ns', q(x1, y0, 0), q(x1 + .3, y1, h), m); boite('ns', q(x0, y0 - .3, 0), q(x1, y0, h), m)
    if fond: boite('ns', q(x0, y1, 0), q(x1, y1 + .3, h), m)
G90, D90 = math.pi / 2, -math.pi / 2   # adosse au mur de gauche, de droite
def pancarte(t, z, l, h, x=0): boite('npa', (x - l / 2, -.14, z - h / 2), (x + l / 2, -.02, z + h / 2), noirp, .02); panneau('npa', (x, -.145, z), l - .06, h - .06, (0, -1, 0), image('n' + t, t))
def porte_n(m, t=None, l=2.9, h=6.4, double=False, vitre=None, ht=1.15):
    boite('npo', (-l / 2 - .22, -.16, 0), (l / 2 + .22, .02, h + .22), gris, .03); P = [(-l / 2, 0), (0, l / 2)] if double else [(-l / 2, l / 2)]
    for i, (a, b) in enumerate(P):
        boite('npp', (a + .02, -.26, .04), (b - .02, -.1, h), m, .03); boite('npb', (a + .12, -.285, .1), (b - .12, -.25, .95), acier, .01); x, s = (b - .3, -1) if i == 0 else (a + .3, 1)
        boite('npl', (x - .13, -.3, 2.3), (x + .13, -.25, 3.4), acier, .02); cyl('npl', (x, -.27, 3.0), (x, -.5, 3.0), .06, acier); boite('npl', (min(x, x + s * .75), -.55, 2.93), (max(x, x + s * .75), -.44, 3.07), acier, .04)
        if vitre: c = (a + b) / 2; boite('npv', (c - .42, -.275, 3.7), (c + .42, -.25, 5.7), vitre, .01); [boite('npv', (c - .48, -.3, z), (c + .48, -.25, z + .07), noirp) for z in (3.64, 5.7)]
    if t: pancarte(t, h + .3 + ht / 2, 2.75, ht)
def fenetre_n(l, h, z, W_=90):
    """fenetre sur la nuit, avec sa lumiere bleue"""
    boite('nfe', (-l / 2, -.03, z), (l / 2, .01, z + h), nuitv); n = max(2, round(l / 1.7)); [boite('nfm', (-l / 2 + l * i / n - .06, -.16, z), (-l / 2 + l * i / n + .06, -.02, z + h), blancp, .02) for i in range(n + 1)]; [boite('nfm', (-l / 2 - .08, -.17, z + k), (l / 2 + .08, -.02, z + k + .11), blancp, .02) for k in (-.05, h * .68, h - .05)]
    boite('nfa', (-l / 2 - .25, -.45, z - .18), (l / 2 + .25, 0, z - .05), blancp, .03); lampe('nfl', 'AREA', (0, -.4, z + h / 2), W_, BLEU, (0, -6, 0), min(l, h)).visible_glossy = False
def neon_n(q, x, y, h, l=3.2, on=False, long_y=True): a, b = (.22, l / 2) if long_y else (l / 2, .22); boite('nne', q(x - a, y - b, h - .32), q(x + a, y + b, h - .12), W('neonn', (.75, .88, 1), emi=11) if on else neonoff, .05)
def affiche_n(i, z=4.4, l=1.5, r=0): panneau('naf', (0, -.03, z), l, l * 1.4, (0, -1, 0), image(f'naf{i}', f'affiche{i}'), roul=r)
def poste(t, l, h, z): boite('nca', (-l / 2 - .1, -.09, z - h / 2 - .1), (l / 2 + .1, -.01, z + h / 2 + .1), boisf, .03); return panneau('nta', (0, -.1, z), l, h, (0, -1, 0), image('n' + t, t, rug=.7))
def chaise_n(m):
    boite('nch', (-.65, -.65, 1.32), (.65, .65, 1.42), m, .05); boite('nch', (-.65, .58, 2.1), (.65, .68, 2.85), m, .05); [cyl('nch', (x, y, 0), (x, y, 2.8 if y > 0 else 1.32), .045, gris, 12) for x in (-.55, .55) for y in (-.55, .6)]
def fiole(p, s, m, conique=True):
    x, y, z = p; v_ = D.materials['R_vfiole'] if 'R_vfiole' in D.materials else verrec('vfiole', (.86, .93, .95), .95)
    if conique: cyl('nfi', (x, y, z + .03 * s), (x, y, z + .62 * s), .46 * s, m, 32, .27 * s); cyl('nfi', (x, y, z), (x, y, z + 1.0 * s), .50 * s, v_, 32, .15 * s); cyl('nfi', (x, y, z + s), (x, y, z + 1.4 * s), .15 * s, v_, 24)
    else: cyl('nfi', (x, y, z + .03 * s), (x, y, z + .8 * s), .28 * s, m, 32); cyl('nfi', (x, y, z), (x, y, z + 1.3 * s), .31 * s, v_, 32)
def flacon(p, r, h, c, nom, et=True):
    x, y, z = p; cyl('nfl', (x, y, z), (x, y, z + h), r, W(nom, c, rug=.25, coat=.5), 32); cyl('nfl', (x, y, z + h), (x, y, z + h + .25 * r), r, D.materials['R_' + nom], 32, r * .5); cyl('nfl', (x, y, z + h + .25 * r), (x, y, z + h + .8 * r), r * .48, noirp, 24)
    if et: boite('nfl', (x - r * .62, y - r - .015, z + h * .22), (x + r * .62, y - r * .7, z + h * .78), blancp, .01)
mhall = W('murhall', (.48, .50, .47), (.60, .61, .57), .4, .85, relief=.12, split=3.2, bas=(.42, .50, .36)); m2nd = W('mur2nd', (.52, .50, .44), (.63, .61, .54), .4, .85, relief=.12, split=3.2, bas=(.34, .42, .62)); maile = W('muraile', (.50, .51, .49), (.61, .62, .59), .4, .85, relief=.12, split=3.2, bas=(.66, .46, .28))
mcdi = W('murcdi', (.52, .46, .36), (.62, .56, .44), .4, .85, relief=.12, split=3.0, bas=(.44, .52, .40)); mchi = W('murchimie', (.50, .54, .54), (.60, .64, .64), .4, .8, relief=.1, split=3.0, bas=(.42, .62, .62)); marts = W('murarts', (.58, .56, .50), (.68, .66, .60), .4, .85, relief=.12, split=3.0, bas=(.62, .44, .50)); mcant = W('murcantine', (.56, .54, .46), (.66, .64, .55), .4, .85, relief=.12, split=3.0, bas=(.70, .56, .28))
soln = carrelage('solsalles', (.30, .32, .32), (.44, .46, .45), (.18, .18, .18), 2.6, .2); solc2 = carrelage('solcantine', (.42, .38, .30), (.54, .50, .40), (.22, .2, .18), 2.0, .22); moq = W('moquette', (.06, .10, .13), (.09, .15, .19), 9, 1, relief=.5); parq = W('parquet', (.24, .15, .08), (.36, .24, .13), .9, .5, relief=.15, etire=(7, 1, 1))
hub = W('hublotn', (.55, .62, .60), rug=.2, emi=.03); hubc = W('hublotc', (1, .66, .34), rug=.2, emi=.38)

# ================================================================ LE HALL : escalier et ascenseur
H_ = plateau(3900); h4 = V3(H_); XE = 4.1   # XE : le milieu de l'ascenseur
def ascenseur():
    boite('nac', (-2.0, -.03, 0), (2.0, .02, 7.2), noirp); [boite('nap', (a, -.14, .06), (b, -.04, 6.6), alu, .02) for a, b in ((-1.7, -.02), (.02, 1.7))]; [boite('nac', (a, -.3, 0), (b, -.1, 6.75), alu, .03) for a, b in ((-1.92, -1.66), (1.66, 1.92))]; boite('nac', (-1.92, -.3, 6.6), (1.92, -.1, 7.1), alu, .03)
    boite('nai', (-.55, -.33, 6.68), (.55, -.28, 7.02), noirp, .02); texte('nai', '- -', (0, -.335, 6.85), .3, (0, -1, 0), W('ledeteint', (.12, .02, .015), rug=.4), font='consolab'); boite('nab', (2.3, -.12, 2.9), (2.75, 0, 4.0), acier, .03); [cyl('nab', (2.52, -.18, z), (2.52, -.1, z), .12, gris, 24) for z in (3.2, 3.65)]
    panneau('nas', (.05, -.165, 4.3), 2.5, 1.5, (0, -1, 0), image('npanne', 'panne', rug=.8), roul=.05); [boite('nar', (-1.95, -.36, z), (1.95, -.32, z + .28), W('ruban', (.82, .60, .03), rug=.4), 0, (0, r_, 0)) for z, r_ in ((2.2, .10), (2.0, -.12))]
def cone(p, s=1):
    x, y, z = p; o_ = W('coneo', (.80, .20, .02), rug=.45); boite('nco', (x - .5 * s, y - .5 * s, z), (x + .5 * s, y + .5 * s, z + .1 * s), o_, .03); cyl('nco', (x, y, z + .1 * s), (x, y, z + 1.6 * s), .36 * s, o_, 32, .08 * s); cyl('nco', (x, y, z + .62 * s), (x, y, z + .95 * s), .268 * s, blancp, 32, .205 * s)
def hall():
    boite('ns', h4(-9, -13, -.2), h4(9, 14, 0), soln); boite('ns', h4(-9.3, -13, 0), h4(-9, 3, 9), mhall); boite('ns', h4(9, -13, 0), h4(9.3, 3.3, 9), mhall); boite('ns', h4(-9, -13.3, 0), h4(9, -13, 9), mhall); boite('ns', h4(-9.3, -13, 9), h4(9.3, 3.3, 9.3), plafond)
    boite('ns', h4(-9.3, 3, 0), h4(-7.4, 3.3, 9), mhall); boite('ns', h4(-1.2, 3, 0), h4(9, 3.3, 9), mhall); boite('ns', h4(-7.4, 3, 7.7), h4(-1.2, 3.3, 9), mhall); boite('ns', h4(-7.7, 3.3, 0), h4(-7.4, 14, 20), mhall); boite('ns', h4(-1.2, 3.3, 0), h4(-.9, 14, 20), mhall); boite('ns', h4(-7.7, 14, 0), h4(-.9, 14.3, 20), mhall); boite('ns', h4(-7.7, 3, 20), h4(-.9, 14.3, 20.3), plafond); boite('ns', h4(-7.7, 3, 9), h4(-.9, 3.3, 20), mhall)
    ma_ = W('marche', (.36, .36, .35), (.48, .48, .46), 1.5, .6, relief=.15); [(boite('nma', h4(-7.4, 1.6 + i * .56, 0), h4(-1.2, 14, .5 * (i + 1)), ma_, .02), boite('nme', h4(-7.4, 1.58 + i * .56, .5 * (i + 1) - .07), h4(-1.2, 1.72 + i * .56, .5 * (i + 1) + .012), noirp)) for i in range(16)]
    for x in (-7.15, -1.45):
        cyl('nra', h4(x, 1.7, 3.2), h4(x, 10.4, 10.9), .09, rouge, 16); [cyl('nra', h4(x, 1.7 + i * 1.12, .5 + i), h4(x, 1.7 + i * 1.12, 3.2 + i * .99), .05, gris, 12) for i in range(8)]
    groupe(h4(-4.3, 14, 0), 0, 1, lambda: fenetre_n(3.6, 3.4, 11.4, 420))
    groupe(h4(XE, 3, 0), 0, 1, ascenseur); groupe(h4(.45, 3, 0), 0, 1, lambda: pancarte('etages', 4.7, 2.5, 2.78)); groupe(h4(-4.3, 3, 0), 0, 1, lambda: pancarte('escalier', 8.35, 2.7, .9)); cone(h4(5.7, .9, 0)); cone(h4(2.5, 1.2, 0))
    groupe(h4(-9, -2, 0), G90, 1, lambda: affiche_n(3)); groupe(h4(9, -1, 0), D90, 1, lambda: affiche_n(2)); boite('nba', h4(7.4, -7, 1.2), h4(8.8, -2.5, 1.4), bois, .04); [boite('nba', h4(7.6, y, 0), h4(8.6, y + .15, 1.2), noirp) for y in (-6.5, -3.2)]
    neon_n(h4, .5, -3, 9, on=True); neon_n(h4, .5, -9, 9); lampe('nh1', 'AREA', h4(.5, -3, 8.5), 520, (.78, .90, 1), h4(.5, -2, 0), 3); lampe('nh2', 'SPOT', h4(XE - .5, -5, 8.4), 520, CHAUD, h4(XE, 3, 3.4), .5, 44); lampe('nh3', 'POINT', h4(-4.3, 6, 13.5), 260, (.78, .90, 1), taille=.6)
hall()

# ================================================================ LE COULOIR DU 2nd ETAGE
I2 = plateau(4000); i4 = V3(I2); BLEUP = D.materials['R_porteprof']
def lecteur_badge(x, z=3.3, s=1.0): boite('nlb', (x - .28 * s, -.16 * s, z), (x + .28 * s, 0, z + .85 * s), noirp, .05 * s); boite('nlb', (x - .10 * s, -.18 * s, z + .62 * s), (x + .10 * s, -.15 * s, z + .72 * s), D.materials['R_ledr'], .01)
def vestiaire(n, r_=random.Random(8)):
    boite('nve', (-n * .45, -.14, 4.9), (n * .45, 0, 5.15), bois, .03); [cyl('nve', (-n * .45 + .45 + i * .9, -.12, 5.0), (-n * .45 + .45 + i * .9, -.42, 5.08), .05, acier, 12) for i in range(n)]
    for i in (1, 4): x = -n * .45 + .45 + i * .9; boite('nvm', (x - .42, -.5, 2.9), (x + .42, -.12, 4.95), W(f'manteau{i}', ((.30, .04, .03), (.04, .10, .22))[i // 4], ((.36, .06, .05), (.06, .14, .28))[i // 4], 6, .95, relief=.4), .16)
def etage2():
    piece(i4, -5, 5, -17.5, 20, 9, m2nd, soln); global PB0, PB1, PB2, PPR, PES
    PB0 = groupe(i4(-5, -8.6, 0), G90, 1, lambda: porte_n(D.materials['R_portecl'], 'b210', vitre=hub)); PB1 = groupe(i4(5, -8.2, 0), D90, 1, lambda: porte_n(D.materials['R_portecl'], 'b211', vitre=hub))
    PB2 = groupe(i4(-5, .2, 0), G90, 1, lambda: porte_n(D.materials['R_portecl'], 'b212', vitre=hubc)); PPR = groupe(i4(5, 1.6, 0), D90, 1, lambda: (porte_n(BLEUP, 'profs'), lecteur_badge(-2.15), panneau('nbo', (-2.45, -.03, 4.85), 1.45, .62, (0, -1, 0), image('nbadgeobl', 'badgeobl')), lampe('nlr', 'POINT', (-2.15, -.6, 4), 4, (1, .1, .05), taille=.1)))
    PES = groupe(i4(0, 20, 0), 0, 1, lambda: porte_n(W('coupefeu', (.34, .07, .05), rug=.45), 'escalier', 5.6, 6.6, True, hub)); groupe(i4(-5, 7.6, 0), G90, 1, lambda: vestiaire(6)); [groupe(i4(-5, y, 0), G90, 1, lambda i=i: affiche_n(i, r=.03 * (i - 1))) for i, y in ((0, 12.4), (4, 14.8))]; groupe(i4(-5, -4.3, 0), G90, 1, lambda: affiche_n(1))
    [groupe(i4(5, y, 0), D90, 1, lambda: fenetre_n(4.2, 4.2, 3.2, 170)) for y in (8.6, 14.8)]; groupe(i4(5, -4.4, 0), D90, 1, lambda: affiche_n(3)); [neon_n(i4, 0, y, 9, on=y == 8) for y in (-13, -6, 1, 8, 15)]; lampe('ni6', 'AREA', i4(0, -14, 8.4), 150, CHAUD, i4(0, -8, 0), 4); [lampe('ni7', 'SPOT', i4(-x * .2, -14.5, 8.4), 200, (.80, .90, 1), i4(x, -8.4, 3.6), .6, 50) for x in (-5, 5)]; lampe('ni1', 'AREA', i4(0, 8, 8.5), 460, (.78, .90, 1), i4(0, 8, 0), 3); lampe('ni2', 'AREA', i4(0, -6, 8.4), 130, CHAUD, i4(0, 0, 0), 4); lampe('ni3', 'SPOT', i4(0, 13, 8.4), 420, VERT, i4(0, 20, 5), .5, 60); lampe('ni4', 'SPOT', i4(-1, -5, 8.4), 260, (.80, .90, 1), i4(5, 2, 3.4), .6, 50); lampe('ni5', 'SPOT', i4(1, -6, 8.4), 260, CHAUD, i4(-5, .5, 3.4), .6, 50)
etage2()

# ================================================================ L'ESCALIER VU DU 2nd ETAGE : il descend
N2 = plateau(5800); n4 = V3(N2)
def palier():
    global DESC
    ma_ = D.materials['R_marche']; g = 1.05   # g : la profondeur d'une marche
    boite('ns', n4(-6, -9, -.5), n4(6, 0, 0), soln); boite('ns', n4(-6.3, -9, -14), n4(-6, 18.3, 10), m2nd); boite('ns', n4(6, -9, -14), n4(6.3, 18.3, 10), m2nd); boite('ns', n4(-6, 18, -14), n4(6, 18.3, 10), m2nd); boite('ns', n4(-6.3, -9.3, 0), n4(6.3, -9, 10), m2nd); boite('ns', n4(-6.3, -9.3, 10), n4(6.3, 18.3, 10.3), plafond); boite('ns', n4(-6, -9, -14.3), n4(6, 18, -14), soln)
    boite('nme', n4(-6, -.1, -.08), n4(6, .02, .012), noirp); boite('ns', n4(-6, 12 * g, -6.5), n4(6, 18, -6), soln); boite('nme', n4(-6, 12 * g - .02, -6.08), n4(-.2, 12 * g + .12, -5.988), noirp)
    DESC = []
    for i in range(12):
        DESC.append(boite('nma', n4(.2, i * g, -.5 * (i + 1) - .9), n4(6, (i + 1) * g + .05, -.5 * (i + 1)), ma_, .02)); boite('nme', n4(.2, (i + 1) * g - .1, -.5 * (i + 1) - .07), n4(6, (i + 1) * g + .06, -.5 * (i + 1) + .012), noirp)
        boite('nma', n4(-6, (11 - i) * g - .05, -6 - .5 * (i + 1) - .9), n4(-.2, (12 - i) * g, -6 - .5 * (i + 1)), ma_, .02); boite('nme', n4(-6, (11 - i) * g - .06, -6 - .5 * (i + 1) - .07), n4(-.2, (11 - i) * g + .1, -6 - .5 * (i + 1) + .012), noirp)
    for x, a, b in ((.32, (0, 2.8), (12 * g, -3.2)), (5.8, (0, 2.8), (12 * g, -3.2)), (-.32, (12 * g, -3.2), (0, -9.2)), (-5.8, (12 * g, -3.2), (0, -9.2))):
        cyl('nra', n4(x, *a), n4(x, *b), .1, rouge, 16); [cyl('nra', n4(x, a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - 2.8), n4(x, a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t), .05, gris, 12) for t in [k / 12 for k in range(13)]]
    cyl('nra', n4(-6, -.15, 2.8), n4(.32, -.15, 2.8), .1, rouge, 16); [cyl('nra', n4(-6 + k * .7, -.15, 0), n4(-6 + k * .7, -.15, 2.8), .05, gris, 12) for k in range(10)]
    groupe(n4(-3.1, 18, 0), 0, 1, lambda: fenetre_n(4.4, 4.2, -1.2, 300)); groupe(n4(3.1, 18, 0), 0, 1, lambda: pancarte('versrdc', 1.6, 5.2, 1.14))
    lampe('nn1', 'AREA', n4(0, 2, 9.6), 620, (.78, .90, 1), n4(0, 6, -3), 3); lampe('nn2', 'SPOT', n4(2, 6, 7), 420, CHAUD, n4(3.1, 18, 1), .5, 50); lampe('nn3', 'POINT', n4(-3, 9, -3), 90, (.78, .90, 1), taille=.6)
palier()

# ================================================================ L'AILE : chimie, arts plastiques, cantine
J2 = plateau(4100); j4 = V3(J2)
def aile():
    piece(j4, -5.5, 5.5, -12, 20, 9, maile, soln); global PCH, PAR, PCA
    PCH = groupe(j4(-5.5, .2, 0), G90, 1, lambda: porte_n(W('porteverte', (.05, .26, .20), rug=.45), 'chimie', vitre=hub, ht=1.05)); PAR = groupe(j4(-5.5, 8.4, 0), G90, 1, lambda: porte_n(W('portemauve', (.30, .10, .26), rug=.45), 'arts', vitre=hub, ht=1.2)); PCA = groupe(j4(0, 20, 0), 0, 1, lambda: porte_n(W('portejaune', (.52, .32, .05), rug=.45), 'cantinep', 6.0, 6.6, True, hubc, 1.05))
    [groupe(j4(5.5, y, 0), D90, 1, lambda: fenetre_n(4.4, 4.2, 3.2, 170)) for y in (1.5, 8.2, 14.9)]
    for i, (y, z) in enumerate(((3.6, 5.4), (4.9, 4.4), (12.4, 5.2), (13.9, 4.3), (15.3, 5.3), (-4.4, 4.7))): groupe(j4(-5.5, y, 0), G90, 1, lambda i=i, z=z: (boite('nde', (-.75, -.05, z - .6), (.75, -.01, z + .6), blancp), [cyl('nde', (-.4 + .27 * k, -.07, z - .3 + .22 * ((k * (i + 2)) % 4)), (-.4 + .27 * k, -.045, z - .3 + .22 * ((k * (i + 2)) % 4)), .13 + .04 * ((k + i) % 3), W(f'dessin{(i + k) % 5}', ((.7, .1, .08), (.9, .6, .05), (.06, .3, .6), (.1, .45, .15), (.45, .12, .5))[(i + k) % 5], rug=.8), 5 + k) for k in range(4)]))
    [neon_n(j4, 0, y, 9, on=y == 4) for y in (-6, 4, 14)]; lampe('nj1', 'AREA', j4(0, 4, 8.5), 480, (.78, .90, 1), j4(0, 4, 0), 3); lampe('nj2', 'SPOT', j4(0, 12, 8.4), 520, CHAUD, j4(0, 20, 4), .5, 62); lampe('nj3', 'AREA', j4(0, -7, 8.4), 130, CHAUD, j4(0, 0, 0), 4); lampe('nj4', 'SPOT', j4(1.5, -6, 8.4), 260, (.80, .90, 1), j4(-5.5, .4, 3.4), .6, 50)
aile()

# ================================================================ LE CDI
C5 = plateau(4200); c5 = V3(C5); RC = random.Random(12); LIVC = [W(f'reliure{i}', c, rug=.55) for i, c in enumerate(((.30, .04, .03), (.03, .11, .26), (.05, .20, .09), (.42, .30, .07), (.20, .07, .18), (.36, .33, .27), (.05, .05, .06), (.45, .16, .04)))]
def livres(x0, x1, y, z, hm, p=.8):
    L_ = [[] for _ in LIVC]; x = x0
    while x < x1 - .3:
        if RC.random() < .05: x += RC.uniform(.2, .5); continue
        l = RC.uniform(.13, .30); h = hm * RC.uniform(.66, .95); L_[RC.randrange(len(LIVC))].append(((x, y - p * RC.uniform(.85, 1), z), (x + l - .015, y, z + h))); x += l
    [boites('nli', b, m) for b, m in zip(L_, LIVC) if b]
def rayon(l, h, n):
    boite('nry', (-l / 2, -.1, 0), (l / 2, 0, h), boisf); [boite('nry', (x - .07, -1.1, 0), (x + .07, 0, h), bois, .02) for x in (-l / 2, 0, l / 2)]; d = (h - .3) / n
    for i in range(n + 1):
        z = .2 + i * d; boite('nry', (-l / 2, -1.1, z - .1), (l / 2, 0, z), bois, .02)
        if i < n: [livres(a + .1, b - .1, -.1, z, d - .16) for a, b in ((-l / 2, 0), (0, l / 2))]
def cdi():
    piece(c5, -10, 10, -11.5, 5, 9, mcdi, moq); global CATA, RESE
    [groupe(c5(x, 5, 0), 0, 1, lambda: rayon(4.9, 6.6, 5)) for x in (-4.0, 1.1)]; groupe(c5(-10, -1.4, 0), G90, 1, lambda: rayon(5.6, 6.6, 5)); [groupe(c5(x, 5, 0), 0, 1, lambda i=i: affiche_n(i, 7.8, 1.0)) for i, x in ((2, -6), (4, 3))]; groupe(c5(10, 1.5, 0), D90, 1, lambda: fenetre_n(5, 4.2, 3.4, 240))
    # la reserve : une armoire vitree, avec son clavier
    def reserve():
        boite('nrs', (-1.9, -1.4, 0), (1.9, 0, 6.8), boisf, .05); boite('nrv', (-1.6, -1.44, 1.9), (.35, -1.39, 6.4), W('vitrine', (.035, .05, .055), rug=.06), .02); [boite('nrs', (x, -1.5, 1.8), (x + .12, -1.4, 6.5), laiton, .02) for x in (-1.7, .35, 1.6)]; [boite('nrs', (-1.7, -1.5, z), (1.72, -1.4, z + .1), laiton, .02) for z in (1.75, 6.42)]
        boite('nrc', (.62, -1.55, 3.6), (1.45, -1.4, 4.9), noirp, .04); [boite('nrc', (.72 + (i % 3) * .22, -1.6, 4.35 - (i // 3) * .2), (.88 + (i % 3) * .22, -1.54, 4.49 - (i // 3) * .2), blancp, .01) for i in range(12)]; boite('nrc', (.72, -1.58, 4.6), (1.35, -1.54, 4.8), D.materials['R_ledr'], .01); panneau('nrn', (1.03, -1.52, 5.6), .95, .95, (0, -1, 0), image('nnr', 'note_reserve', rug=.9), roul=.05); pancarte('cdi', 7.4, 1.9, .8)
    RESE = groupe(c5(6.3, 5, 0), 0, 1, reserve)
    # le bureau de la documentaliste, avec le catalogue
    boite('nbu', c5(3.2, -4.6, 2.35), c5(8.6, -1.9, 2.5), strat, .03); boite('nbu', c5(3.3, -4.4, 0), c5(8.5, -4.25, 2.35), bois); [boite('nbu', c5(x, -4.4, 0), c5(x + .15, -2, 2.35), bois) for x in (3.3, 8.35)]
    def classeur(): boite('ncl', (-.95, -.62, 0), (.95, .62, .10), W('classeur', (.05, .22, .17), rug=.5), .02); boite('ncl', (-.86, -.56, .1), (.86, .56, .14), blancp); panneau('ncl', (.42, 0, .146), .78, 1.02, (0, 0, 1), image('ncat', 'catalogue'), haut=(0, 1, 0)); panneau('ncl', (-.42, 0, .146), .78, 1.02, (0, 0, 1), W('pageb', (.66, .64, .58), rug=.9), haut=(0, 1, 0))
    CATA = groupe(c5(4.6, -3.4, 2.5), .12, 1.15, classeur); cyl('nla', c5(7.5, -2.5, 2.5), c5(7.5, -2.5, 2.6), .42, noirp, 32); cable('nla', [c5(7.5, -2.5, 2.55), c5(7.5, -2.45, 3.6), c5(7.0, -2.7, 4.3), c5(6.4, -2.9, 4.25)], .05, noirp); cyl('nla', c5(6.4, -2.9, 4.2), c5(6.15, -3.0, 3.85), .16, D.materials['R_porteverte'], 32, .42); lampe('nla', 'SPOT', c5(6.2, -3.0, 3.9), 190, CHAUD, c5(5.2, -3.3, 2.5), .15, 130); [boites('nli', [((6.9, -4.1, 2.5 + i * .2), (8.2 - .1 * i, -3.2, 2.68 + i * .2))], LIVC[(i * 3) % 8]).__setattr__('location', C5) for i in range(4)]
    # table de lecture, globe
    cyl('ntr', c5(-3, -3, 2.2), c5(-3, -3, 2.32), 2.1, bois, 64); cyl('ntr', c5(-3, -3, 0), c5(-3, -3, 2.2), .16, noirp, 20); cyl('ntr', c5(-3, -3, 0), c5(-3, -3, .1), .9, noirp, 40); [groupe(c5(-3 + 2.5 * math.cos(a), -3 + 2.5 * math.sin(a), 0), a - math.pi / 2, .95, lambda: chaise_n(rouge)) for a in (.7, 2.4, 4.0)]
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.62, location=c5(-3.5, -2.6, 3.3), segments=48, ring_count=24); lie2(W('globe', (.03, .14, .34), (.12, .30, .10), .9, .35, detail=8)); bpy.context.object.data.polygons.foreach_set('use_smooth', [True] * len(bpy.context.object.data.polygons)); cyl('ngl', c5(-3.5, -2.6, 2.32), c5(-3.5, -2.6, 2.7), .06, laiton, 16); cyl('ngl', c5(-3.5, -2.6, 2.32), c5(-3.5, -2.6, 2.4), .4, laiton, 32); [boites('nli', [((-2.7 + .05 * i, -3.9, 2.32 + .16 * i), (-1.6, -3.1 + .06 * i, 2.46 + .16 * i))], LIVC[i + 1]).__setattr__('location', C5) for i in range(2)]
    [neon_n(c5, x, -3, 9) for x in (-5, 5)]; lampe('nc1', 'AREA', c5(-2, -3, 8.6), 430, CHAUD, c5(-2, 1, 1), 3); lampe('nc2', 'SPOT', c5(4.5, -5, 8.6), 460, CHAUD, c5(6.3, 4.5, 3.8), .5, 48); lampe('nc3', 'AREA', c5(-2, -10.5, 7), 120, BLEU, c5(0, 0, 2), 4)
cdi()

# ================================================================ LA SALLE DE CHIMIE
C6 = plateau(4300); c6 = V3(C6); LIQ = [W(f'liquide{i}', c, rug=.15, emi=.35) for i, c in enumerate(((.08, .55, .20), (.75, .12, .30), (.10, .30, .80), (.85, .50, .05), (.45, .10, .65)))]
def paillasse(l):
    boite('npl', (-l / 2, -2.2, 2.75), (l / 2, 0, 2.95), W('paillasse', (.60, .62, .62), rug=.18), .04); boite('npl', (-l / 2 + .1, -2.0, 0), (l / 2 - .1, -.1, 2.75), D.materials['R_murchimie'], .02); n = round(l / 1.7)
    for i in range(n): x = -l / 2 + .15 + (l - .3) * i / n; boite('npl', (x + .06, -2.08, .3), (x + (l - .3) / n - .06, -1.98, 2.55), W('tiroirc', (.50, .56, .57), rug=.35), .03); boite('npl', (x + .5, -2.16, 2.15), (x + (l - .3) / n - .5, -2.06, 2.25), acier, .02)
def chimie():
    piece(c6, -10, 10, -11.5, 5, 9, mchi, soln); global PERI, ARMO, FIOL
    PERI = groupe(c6(-.6, 5, 0), 0, 1, lambda: poste('periodique', 8.4, 4.96, 5.9)); groupe(c6(-.6, 5, 0), 0, 1, lambda: paillasse(9)); groupe(c6(10, .5, 0), D90, 1, lambda: fenetre_n(6, 4, 3.6, 260))
    def armoire():
        boite('nam', (-1.8, -1.5, 0), (1.8, 0, 7), W('armoirec', (.52, .55, .56), rug=.35, met=.3), .05); [boite('nam', (a, -1.56, .3), (b, -1.48, 6.8), D.materials['R_armoirec'], .03) for a, b in ((-1.7, -.03), (.03, 1.7))]; boite('nam', (-.45, -1.75, 2.9), (-.3, -1.55, 4.1), noirp, .03); boite('nam', (.35, -1.68, 3.3), (1.15, -1.55, 4.5), noirp, .04)
        [boite('nam', (.45 + (i % 3) * .22, -1.73, 4.0 - (i // 3) * .2), (.6 + (i % 3) * .22, -1.67, 4.14 - (i // 3) * .2), blancp, .01) for i in range(12)]; boite('nam', (.45, -1.71, 4.24), (1.05, -1.67, 4.42), D.materials['R_ledr'], .01); panneau('nam', (.78, -1.58, 5.4), 1.2, 1.2, (0, -1, 0), image('nncf', 'note_cafe', rug=.9), roul=-.05); panneau('nam', (-.85, -1.58, 5.4), 1.3, .56, (0, -1, 0), image('ndanger', 'danger'))
    ARMO = groupe(c6(7.2, 5, 0), 0, 1, armoire); groupe(c6(-10, .6, 0), G90, 1, lambda: paillasse(7)); groupe(c6(-10, .6, 0), G90, 1, lambda: (cyl('nev', (1.6, -1.1, 2.9), (1.6, -1.1, 2.96), .62, acier, 40), cable('nev', [(1.6, -.4, 2.9), (1.6, -.4, 4.2), (1.6, -.9, 4.4), (1.6, -1.15, 4.0)], .07, acier), affiche_n(4, 5.6, 1.7)))
    boite('npc', c6(-5.4, -4.6, 2.75), c6(5.4, -1.8, 2.95), D.materials['R_paillasse'], .05); boite('npc', c6(-5.2, -4.3, 0), c6(5.2, -2.0, 2.75), D.materials['R_murchimie'], .02); [boite('npc', c6(-5.1 + i * 1.72, -4.38, .3), c6(-3.5 + i * 1.72, -4.28, 2.5), D.materials['R_tiroirc'], .03) for i in range(6)]
    FIOL = groupe(c6(-.4, -3.3, 2.95), 0, 1, lambda: ([fiole((x, y, 0), s, LIQ[i % 5], k) for i, (x, y, s, k) in enumerate(((-1.5, .1, 1.05, True), (-.45, -.25, .8, True), (.5, .2, 1.15, True), (1.45, -.2, .9, False), (2.1, .25, .9, False)))], panneau('nin', (-2.6, .3, .42), 1.4, .6, (0, -1, .35), image('ninter', 'interdit2'))))
    # portoir de tubes, bec bunsen, microscope
    boite('npt', c6(2.6, -3.6, 3.5), c6(4.6, -3.1, 3.6), bois, .02); [boite('npt', c6(x, -3.6, 2.95), c6(x + .1, -3.1, 3.6), bois) for x in (2.6, 4.5)]; [(cyl('npt', c6(2.9 + i * .34, -3.35, 3.0), c6(2.9 + i * .34, -3.35, 3.4 + .12 * (i % 3)), .10, LIQ[(i * 2) % 5], 20), cyl('npt', c6(2.9 + i * .34, -3.35, 2.98), c6(2.9 + i * .34, -3.35, 4.1), .115, D.materials['R_vfiole'], 20)) for i in range(5)]
    cyl('nmi', c6(-4.2, -3.2, 2.95), c6(-4.2, -3.2, 3.08), .5, noirp, 40); boite('nmi', c6(-4.35, -2.95, 3.05), c6(-4.05, -2.7, 4.5), gris, .06); boite('nmi', c6(-4.55, -3.55, 3.5), c6(-3.85, -2.9, 3.58), noirp, .02); cyl('nmi', c6(-4.2, -3.25, 3.75), c6(-4.2, -3.05, 4.9), .15, blancp, 24); cyl('nmi', c6(-4.2, -3.28, 3.6), c6(-4.2, -3.25, 3.78), .08, acier, 20)
    [groupe(c6(x, -5.6, 0), math.pi + .2 * i, 1, lambda: (cyl('nta', (0, 0, 2.0), (0, 0, 2.15), .6, bois, 40), cyl('nta', (0, 0, 0), (0, 0, 2.0), .08, acier, 16), cyl('nta', (0, 0, 0), (0, 0, .08), .55, noirp, 32))) for i, x in enumerate((-3.6, 3.8))]
    [neon_n(c6, x, -2, 9, on=x > 0) for x in (-5, 4)]; lampe('nk1', 'AREA', c6(4, -2, 8.5), 560, (.78, .92, 1), c6(3, 0, 0), 3); lampe('nk2', 'SPOT', c6(-1, -5, 8.6), 420, (.85, .94, 1), c6(-.6, 5, 5.9), .5, 58); lampe('nk3', 'AREA', c6(-4, -10.5, 7), 120, BLEU, c6(0, 0, 2), 4)
chimie()

# ================================================================ LA SALLE D'ARTS PLASTIQUES
C7 = plateau(4400); c7 = V3(C7); PEI = [W(f'peint{i}', c, rug=.35, coat=.3) for i, c in enumerate(((.60, .03, .02), (.80, .30, .02), (.82, .62, .03), (.04, .34, .09), (.02, .11, .50), (.22, .04, .36)))]
def chevalet(l, h, z=2.6, m=None, f=None):
    [cyl('nce', (x, -.55, 0), (x * .25, .15, 7.2), .09, bois, 12) for x in (-1.5, 1.5)]; cyl('nce', (0, 1.9, 0), (0, .15, 7.0), .09, bois, 12); boite('nce', (-l / 2 - .2, -.75, z - .18), (l / 2 + .2, -.3, z), bois, .03); o = boite('nct', (-l / 2, -.48, z), (l / 2, -.34, z + h), W('toilev', (.70, .68, .62), (.76, .74, .68), 14, .95, relief=.2), .02)
    if f: panneau('nct', (0, -.485, z + h / 2), l - .02, h - .02, (0, -1, 0), image('n' + f, f, rug=.8))
def arts():
    piece(c7, -10, 10, -11.5, 5, 9, marts, parq); global NATU, CERC, MEUB
    NATU = groupe(c7(-2.4, 5, 0), 0, 1, lambda: poste('nature', 5.6, 3.5, 5.6)); CERC = groupe(c7(3.0, 5, 0), 0, 1, lambda: poste('cercle', 3.0, 3.5, 5.7)); lampe('nq4', 'SPOT', c7(-2.4, 1, 8.7), 170, CHAUD, c7(-2.4, 5, 5.4), .2, 70)
    def meuble():   # meuble a plans : la serrure a couleurs bloque les deux portes
        boite('nmp', (-2.0, -1.7, 0), (2.0, 0, 5.4), bois, .05); [boite('nmp', (a, -1.78, .4), (b, -1.68, 5.1), boisf, .03) for a, b in ((-1.85, -.03), (.03, 1.85))]; boite('nms', (-.85, -1.98, 2.7), (.85, -1.76, 3.35), acier, .06); [cyl('nms', (-.72 + i * .5, -1.98, 3.02), (-.29 + i * .5, -1.98, 3.02), .17, PEI[c], 28) for i, c in enumerate((0, 2, 4))]; panneau('nms', (0, -1.79, 4.1), 2.6, .56, (0, -1, 0), image('nnme', 'note_meuble', rug=.9), roul=.03)
        for i in range(5): cyl('nmr', (-1.5 + i * .3, -.9 - .1 * (i % 2), 5.4 + .16), (.6 + i * .3, -.7 + .1 * (i % 3), 5.4 + .16 + .1 * i), .14, (blancp, PEI[4], blancp, PEI[1], blancp)[i], 20)
    MEUB = groupe(c7(7.4, 5, 0), 0, 1, meuble); groupe(c7(-10, .8, 0), G90, 1, lambda: fenetre_n(6, 4.4, 3.2, 300))
    groupe(c7(-6.6, .4, 0), .5, 1, lambda: chevalet(3.2, 2.6)); groupe(c7(7.0, -3.2, 0), -.65, 1, lambda: chevalet(2.6, 3.0)); [groupe(c7(*p, 0), r_, 1, lambda i=i: panneau('nct2', (0, -.50, 2.6 + (1.3, 1.5)[i]), (3.0, 2.4)[i], (2.4, 2.8)[i], (0, -1, 0), image(f'nart{i}', f'affiche{(2, 0)[i]}'))) for i, (p, r_) in enumerate((((-6.6, .4), .5), ((7.0, -3.2), -.65)))]
    boite('nte', c7(-4.4, -4.6, 2.4), c7(3.4, -1.6, 2.6), bois, .04); [boite('nte', c7(x, y, 0), c7(x + .2, y + .2, 2.4), noirp) for x in (-4.2, 3.0) for y in (-4.4, -2.0)]
    for i in range(6): x = -2.9 + i * .82; y = -2.6 - .35 * (i % 2); cyl('npe', c7(x, y, 2.6), c7(x, y, 3.25), .32, blancp, 32); cyl('npe', c7(x, y, 3.25), c7(x, y, 3.27), .29, PEI[i], 32); cable('npe', [c7(x - .1, y - .3, 3.24), c7(x - .12, y - .335, 3.05), c7(x - .1, y - .33, 2.8 - .1 * (i % 2))], .05, PEI[i])
    cyl('npz', c7(2.7, -2.4, 2.6), c7(2.7, -2.4, 3.4), .3, W('potgres', (.30, .22, .15), (.40, .31, .22), 3, .7), 32, .36); [(cyl('npz', c7(2.7, -2.4, 2.9), c7(2.7 + .5 * math.cos(a), -2.4 + .4 * math.sin(a), 4.4 + .1 * i), .035, bois, 10), cyl('npz', c7(2.7 + .5 * math.cos(a), -2.4 + .4 * math.sin(a), 4.4 + .1 * i), c7(2.7 + .58 * math.cos(a), -2.4 + .46 * math.sin(a), 4.72 + .1 * i), .06, PEI[i], 12, .02)) for i, a in enumerate((.3, 1.3, 2.4, 3.6, 5.1))]
    cyl('npx', c7(-.4, -3.9, 2.61), c7(-.4, -3.9, 2.67), .85, bois, 48); [cyl('npx', c7(-.4 + .55 * math.cos(a), -3.9 + .5 * math.sin(a), 2.67), c7(-.4 + .55 * math.cos(a), -3.9 + .5 * math.sin(a), 2.73), .15, PEI[i], 20) for i, a in enumerate((0, .9, 1.8, 2.7, 3.6, 4.5))]; [boite('npf', c7(-3.6 + .15 * i, -4.3 + .1 * i, 2.6 + .01 * i), c7(-1.7 + .15 * i, -3.2 + .1 * i, 2.61 + .01 * i), blancp) for i in range(3)]
    [groupe(c7(x, -5.5, 0), math.pi + r_, 1, lambda: chaise_n(bois)) for x, r_ in ((-2.8, .2), (1.6, -.25))]; [neon_n(c7, x, -2, 9) for x in (-5, 5)]; lampe('nq1', 'AREA', c7(1, -2, 8.6), 560, CHAUD, c7(1, 0, 1), 3); lampe('nq2', 'SPOT', c7(5, -4, 8.6), 380, CHAUD, c7(7.2, 5, 3), .5, 46); lampe('nq3', 'AREA', c7(2, -10.5, 7), 120, BLEU, c7(0, 0, 2), 4)
arts()

# ================================================================ LA CANTINE
C8 = plateau(4500); c8 = V3(C8); inox = W('inox', (.50, .51, .53), rug=.24, met=.95)
def soupiere(p, s): cyl('nas', p, Vector(p) + Vector((0, 0, .05 * s)), .75 * s, blancp, 48, .98 * s); cyl('nas', Vector(p) + Vector((0, 0, .05 * s)), Vector(p) + Vector((0, 0, .22 * s)), .7 * s, blancp, 48, .86 * s); cyl('nas', Vector(p) + Vector((0, 0, .22 * s)), Vector(p) + Vector((0, 0, .225 * s)), .78 * s, W('bouillon', (.72, .38, .06), (.80, .50, .12), 3, .12, emi=0), 48)
def cantine_():
    piece(c8, -15, 16, -12, 13, 10, mcant, solc2); global SOUP, LIVR, PCO; f8 = lambda x, y, z: c8(x, y + 6, z)   # f8 : le mur du fond
    # le passe-plat et le comptoir
    boite('npq', f8(-6, 6.9, 3.4), f8(3, 7.02, 6.4), W('passeplat', (.05, .05, .05), rug=.7)); boite('npq', f8(-6.2, 6.8, 6.35), f8(3.2, 7, 6.6), inox, .04); [boite('nri', f8(-6, 6.82, 4.9 + i * .19), f8(3, 6.92, 5.05 + i * .19), fer, .03) for i in range(8)]; boite('nco2', f8(-6.4, 5.0, 0), f8(3.4, 6.98, 3.1), D.materials['R_murcantine'], .02); boite('nco2', f8(-6.6, 4.7, 3.1), f8(3.6, 7, 3.3), inox, .05); [cyl('nco2', f8(-6.4, 4.3 - .18 * i, 2.7), f8(3.4, 4.3 - .18 * i, 2.7), .05, inox, 14) for i in range(3)]
    [(cyl('nma2', f8(x, 5.9, 3.3), f8(x, 5.9, 3.3 + h), r_, inox, 40), cyl('nma2', f8(x, 5.9, 3.3 + h), f8(x, 5.9, 3.36 + h), r_ * 1.05, inox, 40), cyl('nma2', f8(x, 5.9, 3.36 + h), f8(x, 5.9, 3.5 + h), .1, noirp, 16)) for x, r_, h in ((-4.8, .62, 1.0), (-3.2, .5, .75), (1.4, .7, 1.15))]; [cyl('nas2', f8(-.8, 5.8, 3.3 + i * .06), f8(-.8, 5.8, 3.34 + i * .06), .5, blancp, 40, .56) for i in range(9)]; groupe(f8(-1.5, 7, 0), 0, 1, lambda: pancarte('cantinep', 7.5, 3.2, 1.15)); groupe(f8(4.6, 7, 0), 0, 1, lambda: poste('cantine', 1.7, 2.27, 5.0))
    # la porte des livraisons
    def livraison(): porte_n(inox, None, 3.6, 6.6); boite('nlc', (2.25, -.2, 3.2), (3.05, 0, 4.5), noirp, .04); [boite('nlc', (2.36 + (i % 3) * .22, -.26, 3.95 - (i // 3) * .2), (2.51 + (i % 3) * .22, -.19, 4.09 - (i // 3) * .2), blancp, .01) for i in range(12)]; boite('nlc', (2.36, -.24, 4.2), (2.94, -.19, 4.38), D.materials['R_ledr'], .01); panneau('nln', (0, -.29, 4.7), 1.5, 1.5, (0, -1, 0), image('nnli', 'note_livraison', rug=.9), roul=.03); [boite('nlr', (-1.8 + .6 * i, -.30, .12), (-1.5 + .6 * i, -.28, .8), D.materials['R_ruban' if i % 2 else 'R_plastiquenoir']) for i in range(6)]; [boite('ncg', (x, -1.6 + y, z), (x + 1.5, -.5 + y, z + 1.1), CART, .03) for x, y, z in ((-3.9, 0, 0), (-3.7, .1, 1.1))]
    LIVR = groupe(f8(10.4, 7, 0), 0, 1, livraison)
    # les portes vitrees de la cour
    def coure(): boite('nvc', (-2.3, -.05, 0), (2.3, .02, 6.6), nuitv); [boite('nvm', (x - .1, -.2, 0), (x + .1, 0, 6.7), noirp, .03) for x in (-2.35, -.08, .08, 2.35)]; [boite('nvm', (-2.4, -.2, z), (2.4, 0, z + .16), noirp, .03) for z in (.02, 3.1, 6.55)]; pancarte('cour', 7.4, 2.3, .95); lampe('nvl', 'AREA', (0, -.5, 3.4), 420, BLEU, (0, -7, 0), 4).visible_glossy = False
    PCO = groupe(c8(-15, 9.2, 0), G90, 1, coure)
    # les tables
    for i, (x, y) in enumerate(((-4.2, -3.6), (4.6, -3.0), (-11.0, 1.4), (-3.7, 1.7), (4.4, 1.4), (11.7, 1.7), (-3.9, 6.3), (4.3, 6.1), (11.7, 6.3))):
        boite('ntc', c8(x - 3.3, y - 1.1, 2.3), c8(x + 3.3, y + 1.1, 2.46), W('tablec', (.60, .52, .38), (.68, .60, .45), .8, .3), .05); [boite('ntc', c8(x + a - .08, y - .8, 0), c8(x + a + .08, y + .8, 2.3), gris, .03) for a in (-2.7, 2.7)]
        for s in (-1, 1): boite('nbc', c8(x - 3.1, y + s * 1.85 - .4, 1.35), c8(x + 3.1, y + s * 1.85 + .4, 1.48), (PEI[2], PEI[3])[i % 2], .05); [boite('nbc', c8(x + a - .06, y + s * 1.85 - .3, 0), c8(x + a + .06, y + s * 1.85 + .3, 1.35), gris) for a in (-2.6, 2.6)]
    SOUP = groupe(c8(-1.9, -4.0, 2.46), 0, 1, lambda: (boite('npt2', (-1.15, -.75, 0), (1.15, .75, .08), W('plateau', (.05, .22, .30), rug=.4), .05), soupiere((-.2, 0, .08), .9), boite('ncu', (.78, -.45, .09), (.86, .35, .12), acier, .02), cyl('nve', (.75, .45, .08), (.75, .45, .62), .17, D.materials['R_vfiole'], 24, .2))); lampe('nr4', 'SPOT', c8(-1.9, -5, 8.6), 330, CHAUD, c8(-2.0, -4.0, 2.5), .3, 30)
    [neon_n(c8, x, y, 10, on=(x > 0) == (y < 5)) for x in (-7, 7) for y in (0, 8)]; lampe('nr1', 'AREA', c8(7, 0, 9.5), 700, (.82, .92, 1), c8(5, 2, 0), 3); lampe('nr5', 'AREA', c8(-7, 8, 9.5), 560, (.82, .92, 1), c8(-6, 7, 0), 3).visible_glossy = False; lampe('nr6', 'SPOT', f8(9.5, 1.5, 9.4), 420, CHAUD, f8(10.6, 7, 4), .5, 50); lampe('nr2', 'SPOT', f8(-1.5, 1, 9.4), 480, CHAUD, f8(-1.5, 6.5, 4), .5, 66); lampe('nr3', 'AREA', c8(1, -11, 7), 140, BLEU, c8(0, 0, 2), 4)
cantine_()

# ================================================================ GROS PLANS
# --- les trois claviers a code
TCL = {}
def clavier(nom, x, corps, fond, note, r_):
    B = plateau(x); q = V3(B); boite('kn', q(-14, .9, -9), q(16, 1.2, 9), fond); boite('kn', q(-2.75, -.3, -3.9), q(2.75, .95, 3.6), corps, .2); boite('kn', q(-2.3, -.45, -3.5), q(2.3, -.25, 3.2), noirp, .12); boite('kn', q(-1.9, -.52, 2.0), q(1.9, -.42, 2.8), D.materials['R_ecrv'], .05); texte('kn', '_ _ _ _', q(0, -.54, 2.35), .55, (0, -1, 0), D.materials['R_led'], font='consolab'); K_t = TCL[nom] = {}
    for i, t in enumerate(['1', '2', '3', '4', '5', '6', '7', '8', '9', None, '0', 'OK']):
        if t: a, b = (i % 3 - 1) * 1.38, 1.15 - (i // 3) * 1.28; K_t[t] = boite('knt', q(a - .58, -.68, b - .5), q(a + .58, -.4, b + .5), D.materials['R_tok'] if t == 'OK' else tb, .1); texte('knt', t, q(a, -.685, b), .62 if t != 'OK' else .46, (0, -1, 0), noirp if t != 'OK' else blancp, ep=.003)
    panneau('knn', q(6.3, .87, .1), 5.6, 5.6, (0, -1, 0), image('g' + note, note, rug=.9), roul=r_); [boite('knn', q(6.3 + a - .5, .82, 2.75), q(6.3 + a + .5, .86, 3.05), D.materials['R_scotch']) for a in (0,)]
    lampe('kn1', 'AREA', q(-5, -10, 7), 1050, CHAUD, q(1.5, 0, 0), 2.5); lampe('kn2', 'AREA', q(9, -8, 2), 240, BLEU, q(2, 0, 0), 3); return q
kr, ka, kl = clavier('reserve', 4600, boisf, D.materials['R_murcdi'], 'note_reserve', .04), clavier('armoire', 4700, D.materials['R_armoirec'], W('fondarm', (.46, .50, .51), rug=.35, met=.3), 'note_cafe', -.04), clavier('livraison', 4800, gris, D.materials['R_murcantine'], 'note_livraison', .03)
# --- l'armoire a produits, ouverte
P6 = plateau(4900); p6 = V3(P6)
def armoire_ouv():
    ga = D.materials['R_armoirec']; [boite('ao', p6(*a), p6(*b), ga, .04) for a, b in (((-6, 3, -5), (6, 3.3, 5)), ((-6.3, -.4, -5.3), (-6, 3.3, 5.3)), ((6, -.4, -5.3), (6.3, 3.3, 5.3)), ((-6.3, -.4, 5), (6.3, 3.3, 5.3)), ((-6.3, -.4, -5.3), (6.3, 3.3, -5)), ((-6, -.1, .85), (6, 3, 1.05)))]
    for i, (x, z, r_, h, c) in enumerate(((-4.7, -5, .75, 2.9, (.30, .12, .03)), (-2.7, -5, .65, 2.4, (.05, .20, .34)), (4.6, -5, .8, 2.7, (.32, .14, .04)), (-4.6, 1.05, .62, 1.9, (.08, .30, .14)), (-3.0, 1.05, .55, 2.3, (.40, .30, .06)), (-1.3, 1.05, .62, 1.7, (.30, .12, .03)), (.4, 1.05, .5, 2.4, (.35, .05, .06)), (2.4, 1.05, .68, 2.0, (.10, .12, .32)), (4.4, 1.05, .6, 2.3, (.30, .12, .03)))): flacon(p6(x, 1.5, z), r_, h, c, f'prod{i}')
    lampe('ao1', 'AREA', p6(-5, -10, 6), 900, (.88, .95, 1), p6(0, 1, 0), 2.5); lampe('ao2', 'AREA', p6(8, -8, -2), 220, CHAUD, p6(0, 1, -1), 3)
armoire_ouv()
def vapo(p, s):   # le revelateur : un vaporisateur
    def f():
        cyl('va', (0, 0, 0), (0, 0, 2.2), .82, W('vapov', (.52, .42, .78), rug=.2, coat=.6), 48); cyl('va', (0, 0, 2.2), (0, 0, 2.75), .82, D.materials['R_vapov'], 48, .3); cyl('va', (0, 0, 2.75), (0, 0, 3.05), .34, blancp, 32); boite('va', (-.95, -.24, 3.0), (.55, .24, 3.5), blancp, .1); boite('va', (-1.1, -.1, 3.14), (-.9, .1, 3.36), PEI[5], .03); boite('va', (-.62, -.12, 2.45), (-.45, .12, 3.05), blancp, .05); panneau('va', (0, -.835, 1.15), 1.36, .78, (0, -1, 0), image('nreve', 'revelateur', rug=.8))
    return groupe(p, 0, s, f)
REVE = vapo(p6(1.2, 1.0, -5), 1.45)
# --- la reserve du CDI, ouverte : des livres anciens et un badge
P7 = plateau(5000); p7 = V3(P7)
def reserve_ouv():
    [boite('ro', p7(*a), p7(*b), boisf, .04) for a, b in (((-6, 3, -4.5), (6, 3.3, 4.5)), ((-6.3, -.4, -4.8), (-6, 3.3, 4.8)), ((6, -.4, -4.8), (6.3, 3.3, 4.8)), ((-6.3, -.4, 4.5), (6.3, 3.3, 4.8)), ((-6.3, -.4, -4.8), (6.3, 3.3, -4.5)))]
    for x0, r_ in ((-5.7, 6), (3.6, 4)):
        x = x0
        for i in range(r_): l = .52 + .13 * (i * 7 % 3); h = 5.2 + .5 * (i * 5 % 4); m = LIVC[(i * 3 + r_) % 8]; boite('rol', p7(x, .3, -4.5), p7(x + l - .03, 2.8, -4.5 + h), m, .06); [boite('rol', p7(x - .005, .27, -4.5 + h * k), p7(x + l - .025, .32, -4.4 + h * k), laiton) for k in (.12, .75, .85)]; x += l
    boite('roc', p7(-1.9, .2, -4.5), p7(3.0, 2.6, -3.9), W('velours', (.20, .02, .03), (.28, .03, .045), 8, 1, relief=.4), .15); lampe('ro1', 'AREA', p7(-4, -10, 6), 900, CHAUD, p7(0, 1, -1), 2.2); lampe('ro2', 'AREA', p7(8, -7, 0), 180, BLEU, p7(0, 1, -1), 3)
reserve_ouv()
def badge():
    o = boite('bad', (-2.05, -.06, -1.28), (2.05, .02, 1.28), blancp, .05); panneau('bad', (0, -.065, 0), 4.0, 2.49, (0, -1, 0), image('nbadge', 'badge', rug=.3)); boite('bad', (-.3, -.1, 1.2), (.3, .05, 1.5), acier, .03); cable('bad', [(0, 0, 1.45), (-1.1, .3, 2.6), (-.4, .8, 4.4), (1.3, .9, 4.2), (1.2, .3, 2.5), (.1, 0, 1.45)], .10, PEI[4])
BADG = groupe(p7(.55, 1.0, -2.45), 0, 1, badge); BADG[0].parent.rotation_euler = (-.22, 0, .06)
# --- la serrure a couleurs du meuble
P8 = plateau(5100); p8 = V3(P8); TOURN = W('tournante', (.6, .03, .02), rug=.35, coat=.3); ENCRE = W('encremol', (.8, .8, .8), rug=.5); COUL = []; NOMC = ('ROUGE', 'ORANGE', 'JAUNE', 'VERT', 'BLEU', 'VIOLET')
def serrure():
    [boite('sc', p8(a, .6, -8), p8(b, 1.1, 8), boisf, .08) for a, b in ((-14, -.06), (.06, 14))]; boite('sc', p8(-4.3, -.55, -1.6), p8(4.3, .7, 1.6), D.materials['R_digiacier'], .2); boite('sc', p8(-3.7, -.62, -.9), p8(3.7, -.4, .9), noirp, .06); panneau('sc', p8(0, .57, 3.4), 7.6, 1.65, (0, -1, 0), image('gnme', 'note_meuble', rug=.9), roul=.02)
    for i in range(3): x = -2.3 + i * 2.3; cyl('sc', p8(x - 1.02, -.35, 0), p8(x + 1.02, -.35, 0), .85, TOURN, 72); COUL.append(texte('sc', 'ROUGE', p8(x, -1.215, 0), .46, (0, -1, 0), ENCRE, ep=.004))
    lampe('sc1', 'AREA', p8(-5, -9, 6), 760, CHAUD, p8(0, 0, .5), 2.5); lampe('sc2', 'AREA', p8(7, -7, 0), 160, BLEU, p8(0, 0, 0), 3)
serrure()
def couleur(i): TOURN.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = PEI[i].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value[:]; ENCRE.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.02, .02, .025, 1) if i in (1, 2) else (.85, .85, .82, 1); [setattr(t.data, 'body', NOMC[i]) for t in COUL]
# --- la toile cachee dans le meuble
P9 = plateau(5200); p9 = V3(P9); boite('tb', p9(-16, 3, -9), p9(16, 3.3, 9), marts); boite('tb', p9(-16, -6, -5.4), p9(16, 3, -5.1), bois, .03)
TOIB = groupe(p9(0, 0, 0), 0, 1, lambda: boite('tb', (-5.2, .3, -3.3), (5.2, .5, 3.2), W('toilev2', (.66, .64, .57), (.74, .72, .65), 9, .95, relief=.25), .05)); TOIC = panneau('tb', p9(0, .285, -.05), 10.3, 6.4, (0, -1, 0), image('gtoile', 'toile', rug=.9))
[cyl('tb', p9(x, .75, -5.2), p9(x * .7, 1.2, 6), .16, bois, 14) for x in (-3, 3)]; boite('tb', p9(-5.6, -.1, -3.6), p9(5.6, .75, -3.3), bois, .05); VAPT = vapo(p9(4.6, -1.6, -5.1), .75); lampe('tb1', 'AREA', p9(-5, -10, 7), 900, CHAUD, p9(0, 0, 0), 2.5); lampe('tb2', 'AREA', p9(8, -8, 0), 200, BLEU, p9(0, 0, 0), 3)
# --- la soupe a l'alphabet
PS = plateau(5300); ps = V3(PS)
def soupe():
    boite('sp_', ps(-16, -12, -.6), ps(16, 12, -.4), D.materials['R_tablec']); boite('sp_', ps(-7.4, -5.0, -.4), ps(7.4, 5.0, -.2), D.materials['R_plateau'], .15); me = D.meshes.new('assiette'); B = bmesh.new(); pr = [(0, -.1), (2.2, -.1), (3.2, .5), (4.4, .85), (4.45, .95), (3.25, .68), (2.6, .3), (0, .05)]; vs = [B.verts.new((a, 0, b)) for a, b in pr]; ed = [B.edges.new((vs[i], vs[i + 1])) for i in range(len(vs) - 1)]; bmesh.ops.spin(B, geom=vs + ed, cent=(0, 0, 0), axis=(0, 0, 1), dvec=(0, 0, 0), angle=2 * math.pi, steps=96); bmesh.ops.remove_doubles(B, verts=B.verts, dist=1e-4); bmesh.ops.recalc_face_normals(B, faces=B.faces); B.to_mesh(me); B.free(); [setattr(p, 'use_smooth', True) for p in me.polygons]
    lie(O.new('assiette', me), D.materials['R_porcel']).location = PS; cyl('sp_', ps(0, 0, .3), ps(0, 0, .56), 2.6, D.materials['R_bouillon'], 96, 3.02); pat = W('pate', (.86, .70, .34), (.93, .80, .46), 4, .4, coat=.3); rs = random.Random(9)
    for t, x, y, a in (('N', -1.55, .95, .35), ('E', .35, 1.55, -.25), ('V', 1.65, .35, .2), ('R', -.75, -1.0, -.3), ('E', .95, -1.35, .4)): o = texte('sp_', t, ps(x, y, .60), 1.15, (0, 0, 1), pat, haut=(-math.sin(a), math.cos(a), 0), ep=.05); o.data.bevel_depth = .035; o.data.bevel_resolution = 2
    for _ in range(26):
        a, r_ = rs.uniform(0, 6.3), rs.uniform(2.05, 2.6); x, y = r_ * math.cos(a), r_ * math.sin(a); b = rs.uniform(0, 6.3); cable('sp_', [ps(x + .28 * k * math.cos(b) + .08 * math.sin(k * 2.2), y + .28 * k * math.sin(b) + .08 * math.cos(k * 2.2), .57) for k in (-1, 0, 1)], .045, pat)
    cyl('sp_', ps(5.6, -3.2, -.1), ps(5.7, 1.6, -.05), .13, acier, 20, .09); bpy.ops.mesh.primitive_uv_sphere_add(radius=.62, location=ps(5.7, 2.4, -.02), segments=40, ring_count=20); lie2(acier); bpy.context.object.scale = (.75, 1.2, .18); boite('sp_', ps(-6.9, -3.6, -.2), ps(-5.0, 1.2, -.14), blancp, .03, (0, 0, .08)); lampe('sp1', 'AREA', ps(-5, 4, 9), 620, CHAUD, ps(0, 0, 0), 2.5); lampe('sp2', 'AREA', ps(7, -5, 7), 130, BLEU, ps(0, 0, 0), 3)
soupe()
# --- le catalogue, sur le bureau du CDI
PC2 = plateau(5400); pc2 = V3(PC2); boite('cg', pc2(-20, -14, -.7), pc2(20, 14, -.5), strat); boite('cg', pc2(-8.6, -5.6, -.5), pc2(8.6, 5.6, -.25), D.materials['R_classeur'], .1); [boite('cg', pc2(a, -5.3, -.25), pc2(b, 5.3, -.03), blancp, .03) for a, b in ((-8.2, -.25), (.25, 8.2))]; panneau('cg', pc2(4.2, 0, 0), 7.8, 10.2, (0, 0, 1), image('gcata', 'catalogue', rug=.85), haut=(0, 1, 0)); panneau('cg', pc2(-4.2, 0, 0), 7.8, 10.2, (0, 0, 1), D.materials['R_pageb'], haut=(0, 1, 0)); texte('cg', 'CDI', pc2(-4.2, 1.6, .01), 2.4, (0, 0, 1), D.materials['R_classeur'], haut=(0, 1, 0)); texte('cg', 'Merci de ranger les livres', pc2(-4.2, -.6, .01), .55, (0, 0, 1), noirp, haut=(0, 1, 0), font='segoepr'); texte('cg', 'à leur place !', pc2(-4.2, -1.5, .01), .55, (0, 0, 1), noirp, haut=(0, 1, 0), font='segoepr')
for y in (-3.4, 0, 3.4): bpy.ops.mesh.primitive_torus_add(location=pc2(0, y, -.05), major_radius=.55, minor_radius=.07, rotation=(math.pi / 2, 0, 0)); lie2(acier)
lampe('cg1', 'AREA', pc2(-5, 5, 11), 1250, CHAUD, pc2(2, 0, 0), 2.5); lampe('cg2', 'AREA', pc2(9, -6, 8), 220, BLEU, pc2(0, 0, 0), 3)
# --- le camion de vermicelles, dans la rue
def camion():
    x, y = -13, 6.4; bl, ro_ = W('camionb', (.62, .60, .54), rug=.4), W('camionr', (.42, .03, .02), rug=.3, coat=.5); boite('cv', P3(x, y, 1.5), P3(x + 15, y + 5.4, 9.0), bl, .15); panneau('cv', P3(x + 7.5, y - .02, 5.4), 14.2, 4.97, (0, -1, 0), image('ncam', 'camion', rug=.5)); boite('cv', P3(x + 15.3, y + .2, 1.2), P3(x + 20, y + 5.2, 6.6), ro_, .5); boite('cv', P3(x + 16.7, y + .12, 3.9), P3(x + 19.2, y + 5.28, 6.0), verre, .15); boite('cv', P3(x + .3, y + .3, 1.0), P3(x + 19.6, y + 5.1, 1.5), noirp)
    for a in (2.8, 5.4, 17.4): cyl('cv', P3(x + a, y - .1, 1.15), P3(x + a, y + .9, 1.15), 1.15, pneu, 30); cyl('cv', P3(x + a, y - .14, 1.15), P3(x + a, y + .1, 1.15), .6, acier, 14)
    boite('cv', P3(x + 19.9, y + .7, 2.0), P3(x + 20.15, y + 1.7, 2.6), W('phare', (1, .88, .6), emi=30), .05); lampe('cvl', 'SPOT', P3(x + 20.4, y + 1.5, 2.6), 5200, CHAUD, P3(x + 34, y - .5, 0), .3, 60); lampe('cva', 'AREA', P3(x + 7, y - 13, 9), 1500, SODIUM, P3(x + 8, y, 5), 6)
CAMI = nouveaux(camion); CACHES += CAMI
# --- le couloir du rez-de-chaussee : la porte de l'aile, au fond
PAIL = groupe((204.2, -27.9, .4), math.atan2(-.85, .52), 2.9, lambda: porte_n(W('porteaile', (.30, .10, .05), rug=.45), 'aile', 5.4, 6.3, True, hubc, 1.6)); lampe('k_aile', 'SPOT', (184, -17, 30), 15000, CHAUD, (204, -28, 14), 1.5, 48)
# --- le meme couloir : un panneau suspendu, car l'escalier est derriere le joueur
def vers_escalier(): boite('nve2', (-5.2, -.2, -1.82), (5.2, .2, 1.82), noirp, .06); panneau('nve2', (0, -.21, 0), 10.2, 3.57, (0, -1, 0), image('nversescalier', 'versescalier')); [cyl('nve2', (x, 0, 1.8), (x, 0, 9), .1, gris, 12) for x in (-4.2, 4.2)]
PVES = groupe((74, -.6, 24.0), D90, 1, vers_escalier); lampe('k_vesc', 'SPOT', (58, -3, 20), 2600, (.86, .93, 1), (74, -.6, 24), 1, 50)
# --- la cour : le batiment de la cantine
def cantine_cour():
    mc = W('crepicant', (.30, .26, .19), (.38, .33, .25), .5, .9, relief=.2); boite('cc', (-11, 0, 0), (9, 6.8, 7.6), mc); boite('cc', (-11.4, -.8, 7.6), (9.4, 7.0, 8.1), noirp, .05); boite('cc', (-11, -.05, 0), (9, 0, .8), beton); vi = W('vitcant', (1, .62, .28), rug=.2, emi=.55)
    boite('cc', (-6.6, -.06, .1), (-2.6, .02, 5.2), vi); [boite('cc', (x - .09, -.2, 0), (x + .09, 0, 5.3), noirp, .02) for x in (-6.65, -4.67, -4.53, -2.55)]; [boite('cc', (-6.7, -.2, z), (-2.5, 0, z + .14), noirp, .02) for z in (.03, 2.5, 5.2)]
    for x0, n in ((-10.4, 2), (-1.7, 3), (3.4, 3)): l = n * 1.4; boite('cc', (x0, -.06, 2.0), (x0 + l, .02, 5.2), vi); [boite('cc', (x0 + 1.4 * i - .06, -.14, 2.0), (x0 + 1.4 * i + .06, 0, 5.2), blancp, .02) for i in range(n + 1)]; [boite('cc', (x0 - .1, -.16, z), (x0 + l + .1, 0, z + .12), blancp, .02) for z in (1.92, 5.16)]
    pancarte('cantinep', 6.4, 4.0, 1.5, -4.6); lampe('ccl', 'SPOT', (-4.6, -.9, 7.4), 1000, CHAUD, (-4.6, -3.5, 0), .3, 110)
habille(O['12.0.921.0'], W('panier', (.62, .60, .55), rug=.5)); lampe('panl', 'SPOT', (-128, -319, 13), 2600, CHAUD, (-144, -323, 9), .4, 40)   # le panneau de basket, bien lisible
PCC_ = groupe((-140.5, -296, .6), 1.394, 1.5, cantine_cour)

# ================================================================ VUES
def vues_salles():
    F = dict(sun=((0, 0, -1), 0)); t_ = lambda q, a, b: [tuple(q(*a)), tuple(q(*b))]
    Vue('hall_rdc', h4(0, -12.2, 4.9), h4(0, 3, 4.5), 21, {'escalier': t_(h4, (-7.4, 3, 0), (-1.2, 3, 7.7)), 'ascenseur': t_(h4, (XE - 2, 2.8, 0), (XE + 2, 2.8, 7.2))}, expo=-.05, **F)
    Vue('ascenseur', h4(XE + .3, -7.2, 4.2), h4(XE + .15, 3, 3.9), 33, expo=.45, **F)
    Vue('palier', n4(2.6, -3.7, 6.3), n4(.9, 9, -2.2), 18, {'descendre': [tuple(n4(.2, .4, -.5)), tuple(n4(6, .4, 2.9)), tuple(n4(.2, 12, -6)), tuple(n4(6, 18, -6)), tuple(n4(-5.8, 12.6, -6))]}, expo=.05, **F)
    Vue('etage', i4(0, -16.4, 4.9), i4(0, 5, 4.2), 21, {'b210': PB0, 'b211': PB1, 'b212': PB2, 'profs': PPR[:-1], 'escalier': PES}, expo=.05, **F)
    Vue('lecteur', i4(-1.4, 1.6, 4.7), i4(5, 3.2, 4.2), 30, expo=.55, **F)
    Vue('aile', j4(0, -11, 4.9), j4(0, 10, 4.2), 21, {'chimie': PCH, 'arts': PAR, 'cantine': PCA}, expo=-.05, **F)
    Vue('cdi', c5(0, -11, 5.2), c5(.3, 3, 3.9), 21, {'catalogue': CATA, 'reserve': RESE}, expo=.4, **F)
    Vue('chimie', c6(0, -11, 5.4), c6(.2, 3, 4.2), 21, {'periodique': PERI, 'armoire': ARMO, 'fioles': FIOL}, expo=-.05, **F)
    Vue('periodique', c6(-.6, -5.0, 6.0), c6(-.6, 5, 5.9), 40, expo=.75, **F)
    Vue('arts', c7(0, -11, 5.4), c7(.2, 3, 4.2), 21, {'nature': NATU, 'cercle': CERC, 'meuble': MEUB}, expo=.15, **F)
    Vue('nature', c7(-2.2, -2.8, 5.5), c7(-2.4, 5, 5.55), 38, expo=.75, **F); Vue('cercle', c7(3.1, -2.6, 5.7), c7(3.0, 5, 5.65), 38, expo=.8, **F)
    Vue('cantine', c8(0, -11.4, 6.2), c8(0, 5, 3.9), 21, {'soupe': SOUP, 'livraison': LIVR, 'cour': PCO}, expo=-.05, **F)
    for n, q in (('reserve', kr), ('armoire', ka), ('livraison', kl)): Vue(n, q(2.2, -15.2, .3), q(2.2, 0, -.15), 40, {'t' + t: [o] for t, o in TCL[n].items()}, **F)
    for n, e in (('armoire_ouverte', True), ('armoire_vide', False)): Vue(n, p6(.4, -14.5, .9), p6(0, 1, -.1), 38, {'reve': REVE}, (lambda e=e: montre_(REVE, e)), **F)
    for n, e in (('reserve_ouverte', True), ('reserve_vide', False)): Vue(n, p7(.3, -13.5, 1.0), p7(0, 1, -.4), 38, {'badge': BADG}, (lambda e=e: montre_(BADG, e)), **F)
    Vue('meuble', p8(0, -13.0, .9), p8(0, 0, .8), 40, {f'm{i}': [tuple(p8(-2.3 + i * 2.3 - 1.05, -1.2, -.86)), tuple(p8(-2.3 + i * 2.3 + 1.05, -1.2, .86))] for i in range(3)}, **F)
    for n, e in (('toile', False), ('toile_code', True)): Vue(n, p9(0, -13.6, .5), p9(0, 0, -.3), 38, {'toile': TOIB}, (lambda e=e: montre_([TOIC, *VAPT], e)), **F)
    Vue('soupe', ps(.2, -5.2, 10.6), ps(.1, -.1, .2), 40, **F); Vue('catalogue', pc2(1.6, -4.6, 15.2), pc2(1.6, -.2, 0), 38, **F)
    Vue('livreur', R_ + v((-6, -33, 6.5)), R_ + v((-9, 20, 9.9)), 23, {}, lambda: cache(*CAMI, v=False), sun=((-.35, -.8, -.5), .5), expo=.8)
