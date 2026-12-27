"""Convertit les MP3 en OGG : sous Windows, le moteur ne sait pas lire les MP3 (ils restent muets).
blender -b -P sons.py -- DOSSIER_MP3 DOSSIER_OGG"""
import aud, sys, glob, os
E, S = sys.argv[sys.argv.index('--') + 1:][:2]
for f in glob.glob(E + '/*.mp3'):
    s = aud.Sound.file(f); r, c = s.specs; o = f'{S}/{os.path.basename(f)[:-4]}.ogg'; s.resample(44100, 2).write(o, 44100, min(int(c), 2), aud.FORMAT_S16, aud.CONTAINER_OGG, aud.CODEC_VORBIS, 160000) if r != 44100 else s.write(o, 44100, min(int(c), 2), aud.FORMAT_S16, aud.CONTAINER_OGG, aud.CODEC_VORBIS, 160000)
    print('SON', os.path.basename(o), os.path.getsize(f), '->', os.path.getsize(o), round(aud.Sound.file(o).length / 44100, 1), 's')
