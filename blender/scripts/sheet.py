"""склейка картинок в один лист: tools/py.sh sheet.py выход.png ширина файл1 файл2 ... (через Python из Blender)"""
import sys, numpy as np, OpenImageIO as oiio
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
out, w = a[0], int(a[1]); cols = int(a[2]); fs = a[3:]; T = []
for f in fs:
    b = oiio.ImageBuf(f); s = b.spec(); h = int(s.height * w / s.width); r = oiio.ImageBufAlgo.resize(b, roi=oiio.ROI(0, w, 0, h, 0, 1, 0, s.nchannels)); p = np.asarray(r.get_pixels(oiio.FLOAT)).reshape(h, w, s.nchannels)[..., :3]; T.append(p)
H = max(t.shape[0] for t in T); T = [np.pad(t, ((0, H - t.shape[0]), (0, 0), (0, 0))) for t in T]
while len(T) % cols: T.append(np.zeros_like(T[0]))
S = np.concatenate([np.concatenate(T[i:i + cols], 1) for i in range(0, len(T), cols)], 0); S = np.ascontiguousarray((np.clip(S, 0, 1) * 255).astype(np.uint8)); o = oiio.ImageOutput.create(out); o.open(out, oiio.ImageSpec(S.shape[1], S.shape[0], 3, 'uint8')); o.write_image(S); o.close()
