import sys, importlib, time
from PIL import Image
mod = importlib.import_module(sys.argv[1]); out = sys.argv[2]; times = [float(x) for x in sys.argv[3:]]
from engine import render_video
L, F, O = mod.build()
t=time.time()
frames = render_video("p", L, F, O, None, vignette=getattr(mod, "VIGNETTE", 0.0), preview_times=times)
print("per-frame", (time.time()-t)/len(times))
cols = min(5, len(frames)); rows = (len(frames)+cols-1)//cols
sheet = Image.new("RGB", (cols*432, rows*768), "black")
for i, f in enumerate(frames):
    sheet.paste(f.resize((432, 768)), ((i % cols)*432, (i//cols)*768))
sheet.save(out, quality=88)
