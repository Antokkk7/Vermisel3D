"""WAV vers OGG.  blender -b --factory-startup -P ogg.py -- DOSSIER_WAV DOSSIER_OGG"""
import aud, sys, glob, os
E, S = sys.argv[sys.argv.index('--') + 1:][:2]
for f in sorted(glob.glob(E + '/musique_*.wav')): o = f'{S}/{os.path.basename(f)[:-4]}.ogg'; aud.Sound.file(f).write(o, 44100, 2, aud.FORMAT_S16, aud.CONTAINER_OGG, aud.CODEC_VORBIS, 112000); print('OGG', os.path.basename(o), os.path.getsize(o), round(aud.Sound.file(o).length / 44100, 2), 's')
