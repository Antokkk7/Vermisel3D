"""Prepare les musiques du jeu et celle de l'introduction a partir des morceaux d'origine (voir CREDITS.md).
python musiques.py ORIGINAUX JEU/Sounds SORTIE      ORIGINAUX : les morceaux en WAV stereo 16 bits, 44,1 kHz ; SORTIE : les WAV a convertir ensuite en OGG avec ogg.py
Le moteur ne regle pas le volume de la musique d'ambiance : tout est dose ici."""
import numpy as np, wave, sys, os
O, SONS, OUT = sys.argv[1:4]; SR = 44100; os.makedirs(OUT, exist_ok=True)
def lire(f):
    w = wave.open(f); a = np.frombuffer(w.readframes(w.getnframes()), '<i2').reshape(-1, w.getnchannels()).astype('f4') / 32768; r = w.getframerate()
    if r != SR: n = int(len(a) * SR / r); a = np.stack([np.interp(np.arange(n) * r / SR, np.arange(len(a)), a[:, c]) for c in range(a.shape[1])], 1)
    return a if a.shape[1] == 2 else np.repeat(a, 2, 1)
def ecrire(n, a):
    w = wave.open(f'{OUT}/{n}.wav', 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(a, -.98, .98) * 32767).astype('<i2').tobytes()); w.close(); print(n, round(len(a) / SR, 1), 's, niveau', round(db(a), 1), 'dB, crete', round(float(np.abs(a).max()), 2))
db = lambda a: float(20 * np.log10(np.sqrt((a ** 2).mean()) + 1e-9))
def egalise(a, cible, force=.6, fen=6):
    """rapproche doucement les passages faibles et forts du niveau voulu"""
    h = SR // 2; n = len(a) // h + 1; e = np.array([(a[i * h:(i + 1) * h] ** 2).mean() if i * h < len(a) else 0 for i in range(n)]); k = np.hanning(2 * fen * 2 + 1); k /= k.sum(); e = np.convolve(np.pad(e, 2 * fen, 'edge'), k, 'valid'); L = 10 * np.log10(e + 1e-7)
    g = np.clip((np.median(L) - L) * force, -12, 12); g = np.interp(np.arange(len(a)) / h, np.arange(n) + .5, g); b = a * (10 ** (g / 20))[:, None]; return b * 10 ** ((cible - db(b)) / 20)
def boucle(a, t):
    """fond les t dernieres secondes dans les premieres : la reprise ne s'entend pas"""
    n = int(t * SR); q = np.linspace(0, np.pi / 2, n)[:, None]; b = a[:-n].copy(); b[:n] = b[:n] * np.sin(q) + a[-n:] * np.cos(q); return b
def fond(a, son, niveau):
    """ajoute l'ambiance du jeu (neons, nuit) sous la musique, sans coupure a la reprise"""
    f = lire(f'{SONS}/{son}.wav'); f = np.tile(f, (len(a) // len(f) + 2, 1))[:len(a) + SR]; f = boucle(f, 1)[:len(a)]; return a + f * 10 ** ((niveau - db(f)) / 20)
def jeu():
    #   nom               morceau       de   a      reprise  ambiance  niveau
    for n, f, a, b, t, amb, niv in (('musique_menu', 'bird', 8, 188, 4, None, -25), ('musique_ecole', 'exploration', 0, None, 0, 'neons', -26), ('musique_profs', 'saloon', 0, None, 0, 'neons', -26), ('musique_cour', 'starfield', 0, 112, 4, 'nuit', -26), ('musique_aile', 'covert', 0, 98.5, 3, 'neons', -26), ('musique_fin', 'tiggo', 0, None, 0, None, -24), ('musique_fin_code', 'tigrun', 0, None, 0, None, -24)):
        x = lire(f'{O}/{f}.wav')[int(a * SR):int(b * SR) if b else None]; x = egalise(x, niv); x = boucle(x, t) if t else x; ecrire(n, fond(x, amb, -37) if amb else x)
def grave(a, f):   # ne garde que les frequences sous f
    n = 2 ** int(np.ceil(np.log2(len(a) + SR))); q = np.fft.rfftfreq(n, 1 / SR); return np.fft.irfft(np.fft.rfft(a, n, 0) * (1 / (1 + (q / f) ** 4))[:, None], n, 0)[:len(a)].astype('f4')
def ouvre(a, P):
    """filtre qui s'ouvre ou se ferme : P = [(seconde, 0 = tres etouffe ... 3 = son entier)]"""
    V = [grave(a, f) for f in (450, 1300, 4000)] + [a]; p = np.interp(np.arange(len(a)) / SR, *zip(*P)); return sum(v * np.clip(1 - np.abs(p - i), 0, 1)[:, None] for i, v in enumerate(V))
def intro():
    """63,15 s, calees sur les plans de intro.py : titre a 23,9 s, portraits, retour en arriere a 48,55 s, titre final a 57,9 s"""
    m = lire(f'{O}/fight.wav'); N = int(63.15 * SR); s = lambda t: int(t * SR); o = np.zeros((N, 2), 'f4')
    def pose(x, t, entree=.01, sortie=.01): x = x.copy(); e, f = s(entree), s(sortie); x[:e] *= np.linspace(0, 1, e)[:, None]; x[-f:] *= np.linspace(1, 0, f)[:, None]; i = s(t); n = min(len(x), N - i); o[i:i + n] += x[:n]
    d = 39.07 - 23.9; a = m[s(d):s(d + 48.7)]; pose(ouvre(a, [(0, 0), (3, .3), (12, 2), (19, 3), (23.0, .8), (23.88, .8), (23.9, 3), (49, 3)]), 0, 1.2, .08)
    r = m[s(d + 44.9):s(d + 48.6)][::-1]; n = len(r); u = np.cumsum(1 + .35 * np.sin(np.linspace(0, np.pi, n))); u = u[u < n - 1]; r = np.stack([np.interp(u, np.arange(n), r[:, c]) for c in (0, 1)], 1).astype('f4'); pose(ouvre(r, [(0, 2.6), (3.2, .4)]) * .8, 48.6, .02, .5)   # le temps repart en arriere
    b = 4 * 60 / 155; t0 = 57.9 - 4 * b; pose(ouvre(m[s(25.13):s(25.13 + 4 * b)], [(0, .3), (4, 1), (6.1, 2)]) * .8, t0, .02, .03)
    pose(m[s(.36):s(.36 + 5.25)] * np.interp(np.arange(s(5.25)) / SR, [0, 2.6, 5.2, 5.25], [1, .95, 0, 0])[:, None], 57.9, .005, .02)
    o *= 10 ** ((-16 - db(o)) / 20); g = np.abs(o).max(1); ecrire('intro', np.tanh(o * 1.0) if g.max() > .98 else o)
if __name__ == '__main__': jeu(); intro()
