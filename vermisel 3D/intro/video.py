"""Assemble les images de intro.py en une video H.264.  blender -b --factory-startup -P video.py -- IMAGES VIDEO.mp4 [SON.wav]
Pour ajouter une musique plus tard : relancer cette commande avec un fichier son en troisieme."""
import bpy, sys, os
A = sys.argv[sys.argv.index('--') + 1:]; D, OUT = os.path.abspath(A[0]), os.path.abspath(A[1]); L = sorted(f for f in os.listdir(D) if f[:5].isdigit()); s = bpy.context.scene; r = s.render; e = s.sequence_editor_create()
q = e.strips.new_image('intro', os.path.join(D, L[0]), 1, 1); [q.elements.append(f) for f in L[1:]]; q.frame_final_duration = len(L)
if len(A) > 2: e.strips.new_sound('son', os.path.abspath(A[2]), 2, 1)
s.frame_start, s.frame_end = 1, len(L); r.fps = 30; r.resolution_x, r.resolution_y, r.resolution_percentage = 1920, 1080, 100; s.view_settings.view_transform = 'Standard'; e_ = r.image_settings
if hasattr(e_, 'media_type'): e_.media_type = 'VIDEO'
e_.file_format = 'FFMPEG'; f = r.ffmpeg; f.format = 'MPEG4'; f.codec = 'H264'; f.constant_rate_factor = 'NONE'; f.video_bitrate, f.minrate, f.maxrate, f.buffersize = 5000, 0, 9000, 9000; f.ffmpeg_preset = 'GOOD'; f.gopsize = 30; f.audio_codec = 'AAC' if len(A) > 2 else 'NONE'
r.use_file_extension = False; r.filepath = OUT; bpy.ops.render.render(animation=True); print('VIDEO', len(L), 'images', os.path.getsize(OUT))
