"""Controle le jeu sans le lancer : fichiers, zones, et exploration de tous les etats possibles.  python verifier.py JEU"""
import sys, json, os, collections, glob, re, itertools
J = sys.argv[1]; t = open(J + '/Game.segment', encoding='utf8', newline='').read(); err = []
if '\r' in t: err.append('fins de ligne CRLF : le moteur ne pourra pas lire le fichier')
json.loads(t); p = json.loads(t[80:-68]); S = {s['Path']: s for s in p['Scenes']}; nom = lambda s: S[s]['Metadata']['Label']; par = {}
vus = set()
for s in S.values():
    vus |= {s['Image'], s['Ambience']['Path']}
    for l in ('ClickAreas', 'Objects', 'Gifs', 'TextAreas'):
        for e in s[l]:
            par[e['Path']] = s['Path']; vus |= {e.get('Image', ''), e['Sound']['Path']}; x, y = e['Pos']; w, h = e['Size'][0], e['Size'][1] * 16 / 9
            if x != 1.02 and not (0 <= x < x + w <= 1.001 and 0 <= y < y + h <= 1.001 and w > .02 and h > .02): err.append(f"zone hors image ou trop petite : {e['Path']} {x:.3f} {y:.3f} {w:.3f} {h:.3f}")
vus |= {q['Sound']['Path'] for q in p['Transitions']}; vus.discard('')
for f in sorted(vus):
    if not os.path.exists(f'{J}/{f}'): err.append('fichier manquant : ' + f)
inut = sorted({os.path.relpath(f, J).replace('\\', '/') for d in ('Scenes', 'Objects', 'Sounds') for f in glob.glob(f'{J}/{d}/*')} - vus)
L = collections.defaultdict(list)
for q in p['Transitions']:
    k = q['Transition']['Which']; x = q['Transition'][k]; a = x['From']; L[par.get(a, a)].append((k, a, x['To'], q['EventsRequired'], q['EventsToAdd'], q['EventsToRemove']))
    if x['To'] not in S or par.get(a, a) not in S: err.append(f'transition invalide {q["id"]}')
# l'horloge (evenements m1, m2... puis "tard") est controlee a part : sinon chaque situation existerait en 90 exemplaires
HOR = collections.defaultdict(list); MIN = re.compile(r'!?m\d+$')
for s in list(L):
    HOR[s] = [q for q in L[s] if any(MIN.match(c) for c in q[3] + q[4])]; L[s] = [q for q in L[s] if q not in HOR[s]]
    if not HOR[s]: del HOR[s]
def tours(s, ev):
    """nombre de tours de 40 s avant "tard" en restant dans la scene s et sa jumelle"""
    e = set(ev); n = 0
    while 'tard' not in e:
        c = [q for q in HOR[s] if ok(e, q[3])]
        if len(c) != 1: err.append(f'horloge bloquee ou ambigue dans {nom(s)} au tour {n} : {len(c)}'); return None
        e |= set(c[0][4]); s = c[0][2]; n += 1
    return n, nom(s)
ok = lambda e, r: all((c[1:] not in e) if c[0] == '!' else (c in e) for c in r)
for s in HOR:
    for ev, n in (((), 90), (('dehors',), 84), (('dehors', 'courant'), 80)):
        t_ = tours(s, ev)
        if t_ and t_[0] != n: err.append(f'horloge : {t_[0]} tours au lieu de {n} dans {nom(s)}')
        if t_ and nom(s).startswith('couloir') != (t_[1] == 'directeur_vient'): err.append(f'horloge : {nom(s)} mene a {t_[1]}')
# Explorer toutes les combinaisons d'evenements d'un bloc serait trop long : certains groupes ne servent qu'a leurs propres zones.
# Chaque groupe est explore a part.  Ailleurs, une condition qui porte sur un autre groupe est inconnue : les deux cas sont suivis.
#   en avant : on suit toutes les possibilites, donc aucune situation reelle n'est oubliee ;
#   en arriere (peut-on toujours finir ?) : une zone avec inconnue ne compte que si toutes ses destinations possibles menent a une fin.
APART = [{'lu', 'crash'}, {'armoire', 'revel', 'couleurs', 'toile'}]; nu = lambda c: c.lstrip('!')
EV = {nu(c) for s in L for q in L[s] for c in q[3] + q[4] + q[5]} | {'tard'}; TRANCHES = [EV - set().union(*APART)] + [a | {'tard'} for a in APART]
for s in L:
    z = collections.defaultdict(set); [z[q[1]].update(map(nu, q[3])) for q in L[s]]
    for a, e in z.items():
        if not any(e <= t for t in TRANCHES): err.append(f'zone a cheval sur deux groupes dans {nom(s)} : {sorted(e)}')
def suites(s, e, T, err):
    """(scene, evenements, zone) : T = evenements suivis ; zone = None si la transition est certaine"""
    if s in HOR and 'tard' not in e:
        for v in {q[2] for q in HOR[s] if 'tard' not in q[4]} - {s}: yield v, e, None
        yield next(q[2] for q in HOR[s] if 'tard' in q[4]), e | {'tard'}, None
    par_zone = collections.defaultdict(list); flou = set()
    for k, a, v, r, pl, mo in L[s]:
        if any(nu(c) not in T for c in r): flou.add(a)
        if ok(e, [c for c in r if nu(c) in T]): par_zone[a].append((v, pl, mo))
    for a, c in par_zone.items():
        if len(c) > 1 and a not in flou: err.add(f'choix ambigu dans {nom(s)} : {[nom(q[0]) for q in c]}')
        for v, pl, mo in c: yield v, frozenset((e | (set(pl) & T)) - set(mo)), a if a in flou else None
    for a in {q[1] for q in L[s]} - set(par_zone): err.add(f'zone sans reaction dans {nom(s)} avec {sorted(e)}')
dep = [s for s in S if S[s]['SceneType'] == 1]; assert len(dep) == 1; DEP = (dep[0], frozenset())
def tranche(i):
    """tous les etats du groupe i ; pour le premier (le plus gros), aucune situation ne doit etre sans issue"""
    T = TRANCHES[i]; err = set(); vu = {DEP}; f = collections.deque([DEP]); inv = collections.defaultdict(list); fin = set()
    while f:
        n = f.popleft()
        if not L[n[0]]: fin.add(n)
        groupes = {}
        for v, e, z in suites(*n, T, err):
            v = (v, e)
            if i == 0:
                g = [n, 1] if z is None else groupes.setdefault(z, [n, 0]); g[1] += z is not None; inv[v].append(g)   # g : [situation, destinations pas encore sures]
            if v not in vu: vu.add(v); f.append(v)
    if i == 0:
        bon = set(fin); f = collections.deque(fin)
        while f:
            for g in inv[f.popleft()]:
                g[1] -= 1
                if not g[1] and g[0] not in bon: bon.add(g[0]); f.append(g[0])
        err |= {f'situation sans issue : {nom(n[0])} {sorted(n[1])}' for n in vu - bon}
    return len(vu), err, None, None
def partie(i):
    """de vraies parties (toutes les conditions comptent) ou le joueur ne declenche que certains evenements : prouve que scenes et fins sont atteignables"""
    P = [TRANCHES[0] - {'tour', 'cable', 'souris', 'patee'}, {'monte', 'allume', 'ouvert', 'cle', 'hall', 'dehors', 'tard', 'reserve', 'badge', 'tour', 'cable', 'souris', 'patee', 'gants', 'boite', 'torche', 'piles', 'trou'}, {'monte', 'ouvert', 'cle', 'hall', 'dehors', 'tard'} | APART[0] | APART[1]][i]
    prec = {DEP: None}; f = collections.deque([DEP]); rien = set(); T = EV
    while f:
        n = f.popleft()
        for v, e, _ in suites(*n, T, rien):
            if (v, e) not in prec and e <= P: prec[(v, e)] = n; f.append((v, e))
    sol = next((n for n in prec if nom(n[0]) == 'fin' and {'gants', 'courant'} <= n[1]), None); c = []
    while sol: c.append(nom(sol[0])); sol = prec[sol]
    return len(prec), rien, {n[0] for n in prec}, c[::-1]
def images_gif(f):   # nombre d'images, ou None si le fichier est casse (le moteur s'arrete alors sans prevenir).  Une image de plus est permise : le moteur la compte juste avant de reboucler (horloge.gif s'en sert)
    b = open(f, 'rb').read(); i = 13 + (3 * (2 << (b[10] & 7)) if b[10] & 128 else 0); n = 0
    try:
        while b[i] in (0x21, 0x2c):
            if b[i] == 0x2c: n += 1; i += 11 + (3 * (2 << (b[i + 9] & 7)) if b[i + 9] & 128 else 0)
            else: i += 2
            while b[i]: i += b[i] + 1
            i += 1
        return n if b[i] == 0x3b and i == len(b) - 1 else None
    except IndexError: return None
def tache(q): return globals()[q[0]](q[1])
if __name__ == '__main__':
    from multiprocessing import Pool
    TACHES = [('tranche', i) for i in range(len(TRANCHES))] + [('partie', i) for i in range(3)]
    with Pool(min(len(TACHES), os.cpu_count() or 2)) as b: RES = b.map(tache, TACHES, chunksize=1)
    gifs = {}
    for s in S.values():
        for g in s['Gifs']:
            f = g['Image']; gifs[f] = gifs[f] if f in gifs else images_gif(sys.argv[1] + '/' + f)
            if gifs[f] is None or len(g['Frames']) - gifs[f] not in (0, 1): err.append(f"gif casse ou mal compte : {f} {gifs[f]} images, {len(g['Frames'])} prevues")
    print(len(gifs), 'gifs lus')
    vus = set()
    for q, (n, e, v, c) in zip(TACHES, RES):
        err += e; print(f'{q[0]} {q[1]} : {n} situations')
        if v: vus |= v
        if c: print('exemple :', ' > '.join(c))
    for s in S:
        if s not in vus: err.append('scene inaccessible : ' + nom(s))
    fin = [s for s in vus if not L[s]]
    for s in fin:
        if S[s]['SceneType'] != 2: err.append('cul-de-sac : ' + nom(s))
    print(f'{len(S)} scenes, {len(p["Transitions"])} transitions'); print('non utilises :', inut)
    print('horloge dans', len(HOR), 'scenes ; fins atteintes :', ', '.join(sorted(map(nom, fin)))); print('\n'.join(sorted(set(err))[:30]) or 'AUCUN PROBLEME'); sys.exit(bool(err))
