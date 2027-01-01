"""Adapte le moteur SEGMent a Vermisel 3D.  python regler_moteur.py DOSSIER_DU_MOTEUR
1. le voile entre deux scenes est noir au lieu de blanc (epilepsie) ; 2. la molette ne zoome plus ; 3. l'introduction est jouee par IntroVermisel.cs, qui charge le jeu derriere la video ;
4. une transition ajoute ou retire ses evenements a chaque passage, et plus seulement au premier (la fleche de retour s'en sert pour savoir d'ou l'on vient) ;
5. le son d'une animation s'entend : il etait regle en "son 3D", trop loin pour etre entendu, et coupe des que l'animation a une image de fin ;
6. la fenetre peut etre redimensionnee ; 7. Parametres.cs ajoute le menu Parametres (volume, plein ecran ou fenetre).
Prevu pour la version de SEGMent livree avec le jeu (Unity 2019.4.10f1). Peut etre relance sans risque : ce qui est deja fait est laisse tel quel."""
import sys, os, struct, subprocess, glob
ICI = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(os.path.abspath(sys.argv[1]), 'SEGMent_Data') + os.sep; M = D + 'Managed' + os.sep
VIEILLE, DLL = b'Unity.Analytics.DataPrivacy.dll', b'Vermisel3D.Introduction.Jeu.dll'; assert len(VIEILLE) == len(DLL)   # une place dans la liste des scripts du moteur, prise par un module inutilise
def octets(f, o, av, ap):
    b = bytearray(open(D + f, 'rb').read()); assert bytes(b[o:o + len(av)]) in (av, ap), f'{f} : version du moteur inconnue'; b[o:o + len(av)] = ap; open(D + f, 'wb').write(b)
def objets(b):
    """la table des objets d'un fichier Unity : {numero: (position dans la table, debut, taille)}"""
    v, deb = struct.unpack_from('>2I', b, 8); assert v == 21; o = b.index(b'\0', 20) + 5; assert not b[o]; n, = struct.unpack_from('<i', b, o + 1); o += 5
    for _ in range(n): c, = struct.unpack_from('<i', b, o); o += 7 + (16 if c == 114 else 0) + 16
    n, = struct.unpack_from('<i', b, o); o += 4; T = {}
    for _ in range(n): o = (o + 3) & ~3; p, s, z, t = struct.unpack_from('<qIIi', b, o); T[p] = (o, deb + s, z); o += 20
    return deb, T
def chaine(s): return struct.pack('<i', len(s)) + s + b'\0' * (-len(s) % 4)
def script():
    f = D + 'globalgamemanagers.assets'; b = bytearray(open(f, 'rb').read()); deb, T = objets(b); neuf = chaine(b'IntroVermisel')
    if neuf in b: return
    p, = [p for p, (o, s, z) in T.items() if b[s:s + 13] == b'\x09\0\0\0MainIntro']; o, s, z = T[p]; assert b[s:s + z].endswith(chaine(b'Assembly-CSharp.dll'))
    ob = neuf + b[s + 16:s + 36] + neuf + chaine(b'') + chaine(DLL)   # nom, ordre, empreinte, classe, espace de noms, module
    b += b'\0' * (-len(b) % 16); struct.pack_into('<II', b, o + 8, len(b) - deb, len(ob)); b += ob; struct.pack_into('>I', b, 4, len(b)); open(f, 'wb').write(b)
def compiler():
    csc = os.path.join(os.environ['WINDIR'], 'Microsoft.NET', 'Framework64', 'v4.0.30319', 'csc.exe'); R = [x for x in glob.glob(M + '*.dll') if os.path.basename(x).startswith(('mscorlib', 'netstandard', 'System.dll', 'System.Core', 'UnityEngine.', 'Assembly-CSharp'))]
    r = subprocess.run([csc, '/nologo', '/noconfig', '/nostdlib', '/optimize', '/target:library', '/warn:1', '/codepage:65001', '/out:' + M + DLL.decode(), *('/r:' + x for x in R), os.path.join(ICI, 'IntroVermisel.cs'), os.path.join(ICI, 'Parametres.cs')], capture_output=True, text=True, errors='replace'); print(r.stdout.strip()); assert not r.returncode
octets('level1', 35532, struct.pack('<4f', 1, 1, 1, 1), struct.pack('<4f', 0, 0, 0, 1)); octets('globalgamemanagers', 5392, struct.pack('<f', .1), struct.pack('<f', 0)); octets('globalgamemanagers', 4417, b'\x01\x00\x00', b'\x01\x01\x00')   # le dernier : resizableWindow
# GraphTransition.PopEventsToAdd et PopEventsToRemove rendent une copie de la liste puis la vident : on enleve le vidage
for o, x in ((32564, 'a9'), (32596, 'aa')): octets('Managed/Assembly-CSharp.dll', o + 12, bytes.fromhex(f'027b{x}0100046f7e01000a'), bytes(11))
# Main.UpdateSceneCoroutine coupe le son des images a etats : seulement s'il y a plus d'un etat (les cadenas), plus pour les animations.  Puis spatialBlend = 0 sur l'objet Item
octets('Managed/Assembly-CSharp.dll', 57223, b'\x16\x31\x0c', b'\x17\x31\x0c'); octets('sharedassets1.assets', 58164, struct.pack('<f', 1), struct.pack('<f', 0))
compiler(); script(); g = open(D + 'globalgamemanagers', 'rb').read(); assert g.count(VIEILLE) + g.count(DLL) == 1; open(D + 'globalgamemanagers', 'wb').write(g.replace(VIEILLE, DLL)); print('moteur pret')
