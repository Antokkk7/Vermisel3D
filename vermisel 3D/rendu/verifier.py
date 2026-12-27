"""Controle le jeu sans le lancer : fichiers, zones, et exploration de tous les etats possibles.  python verifier.py JEU"""
import sys, json, os, collections, glob
J = sys.argv[1]; t = open(J + '/Game.segment', encoding='utf8', newline='').read(); err = []
if '\r' in t: err.append('fins de ligne CRLF : le moteur ne pourra pas lire le fichier')
json.loads(t); p = json.loads(t[80:-68]); S = {s['Path']: s for s in p['Scenes']}; nom = lambda s: S[s]['Metadata']['Label']; par = {}
vus = set()
for s in S.values():
    vus |= {s['Image'], s['Ambience']['Path']}
    for l in ('ClickAreas', 'Objects', 'Gifs', 'TextAreas'):
        for e in s[l]:
            par[e['Path']] = s['Path']; vus |= {e.get('Image', ''), e['Sound']['Path']}; x, y = e['Pos']; w, h = e['Size'][0], e['Size'][1] * 16 / 9
            if not (0 <= x < x + w <= 1.001 and 0 <= y < y + h <= 1.001 and w > .02 and h > .02): err.append(f"zone hors image ou trop petite : {e['Path']} {x:.3f} {y:.3f} {w:.3f} {h:.3f}")
vus |= {q['Sound']['Path'] for q in p['Transitions']}; vus.discard('')
for f in sorted(vus):
    if not os.path.exists(f'{J}/{f}'): err.append('fichier manquant : ' + f)
inut = sorted({os.path.relpath(f, J).replace('\\', '/') for d in ('Scenes', 'Objects', 'Sounds') for f in glob.glob(f'{J}/{d}/*')} - vus)
L = collections.defaultdict(list)
for q in p['Transitions']:
    k = q['Transition']['Which']; x = q['Transition'][k]; a = x['From']; L[par.get(a, a)].append((k, a, x['To'], q['EventsRequired'], q['EventsToAdd'], q['EventsToRemove']))
    if x['To'] not in S or par.get(a, a) not in S: err.append(f'transition invalide {q["id"]}')
ok = lambda e, r: all((c[1:] not in e) if c[0] == '!' else (c in e) for c in r)
def suites(s, e):
    par_zone = collections.defaultdict(list); [par_zone[a].append((k, v, pl, mo)) for k, a, v, r, pl, mo in L[s] if ok(e, r)]
    for a, c in par_zone.items():
        if len(c) > 1: err.append(f'choix ambigu dans {nom(s)} : {[nom(q[1]) for q in c]}')
        yield c[0][1], frozenset((e | set(c[0][2])) - set(c[0][3]))
    for a in {a for k, a, *_ in L[s]} - set(par_zone): err.append(f'zone sans reaction dans {nom(s)} avec {sorted(e)}')
dep = [s for s in S if S[s]['SceneType'] == 1]; assert len(dep) == 1; d = (dep[0], frozenset()); prec = {d: None}; f = collections.deque([d]); G = {}
while f:
    n = f.popleft(); G[n] = list(suites(*n))
    for v in G[n]:
        if v not in prec: prec[v] = n; f.append(v)
inv = collections.defaultdict(list); [inv[v].append(n) for n in G for v in G[n]]; fin = [n for n in G if not L[n[0]]]; bon = set(fin); f = collections.deque(fin)
while f:
    for v in inv[f.popleft()]:
        if v not in bon: bon.add(v); f.append(v)
for n in set(G) - bon: err.append(f'situation sans issue : {nom(n[0])} {sorted(n[1])}')
for s in S:
    if s not in {n[0] for n in G}: err.append('scene inaccessible : ' + nom(s))
for n in fin:
    if S[n[0]]['SceneType'] != 2: err.append('cul-de-sac : ' + nom(n[0]))
print(f'{len(S)} scenes, {len(p["Transitions"])} transitions, {len(G)} situations explorees, {len(fin)} fins'); print('non utilises :', inut)
sol = [n for n in fin if {'gants', 'courant'} <= n[1] and not {'lu', 'crash'} & n[1]]; n = sol[0] if sol else None; c = []
while n: c.append(nom(n[0])); n = prec[n]
print('exemple :', ' > '.join(c[::-1])); print('\n'.join(sorted(set(err))[:30]) or 'AUCUN PROBLEME'); sys.exit(bool(err))
