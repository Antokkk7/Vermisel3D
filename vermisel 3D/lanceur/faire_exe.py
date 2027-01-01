"""Range le jeu et le moteur dans un seul .exe, a joindre a une release.  python faire_exe.py 2.0 SORTIE
Prend les fichiers du dernier commit (git archive), pas ceux du dossier.  Demande Windows, Git et Pillow (pour l'icone)."""
import sys, os, subprocess, zipfile
from PIL import Image, ImageDraw, ImageFont
V, OUT = sys.argv[1], os.path.abspath(sys.argv[2]); ICI = os.path.dirname(os.path.abspath(__file__)); DEPOT = os.path.dirname(os.path.dirname(ICI)); os.makedirs(OUT, exist_ok=True)
T = lambda n: os.path.join(OUT, n); exe = T(f'Vermisel3D-{V}.exe')
subprocess.run(['git', 'archive', '--format=zip', '-o', T('jeu.zip'), 'HEAD', 'jeu', 'moteur'], cwd=DEPOT, check=True); assert zipfile.ZipFile(T('jeu.zip')).testzip() is None
im = Image.new('RGBA', (256, 256)); d = ImageDraw.Draw(im); d.rounded_rectangle((6, 6, 250, 250), 40, fill=(36, 62, 52), outline=(150, 104, 58), width=14)   # un V a la craie sur le tableau
d.text((128, 126), 'V', font=ImageFont.truetype('segoeprb.ttf', 170), fill=(240, 240, 232), anchor='mm'); im.save(T('icone.ico'), sizes=[(s, s) for s in (16, 32, 48, 64, 128, 256)])
open(T('Lanceur.cs'), 'w', encoding='utf-8-sig').write(open(os.path.join(ICI, 'Lanceur.cs'), encoding='utf8').read().replace('@VERSION@', V))
csc = os.path.join(os.environ['WINDIR'], 'Microsoft.NET', 'Framework64', 'v4.0.30319', 'csc.exe')
r = subprocess.run([csc, '/nologo', '/target:winexe', '/optimize', '/out:' + exe, '/win32icon:' + T('icone.ico'), f'/resource:{T("jeu.zip")},jeu.zip', '/r:System.IO.Compression.dll', T('Lanceur.cs')], capture_output=True, text=True, errors='replace'); print(r.stdout.strip()); assert not r.returncode
for n in ('jeu.zip', 'icone.ico', 'Lanceur.cs'): os.remove(T(n))
print(exe, os.path.getsize(exe) // 10**6, 'Mo')
