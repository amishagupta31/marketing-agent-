import sys, importlib, os
from playwright.sync_api import sync_playwright
from PIL import Image
name = sys.argv[1]; m = importlib.import_module(name)
os.makedirs(f"out/{name}", exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--allow-file-access-from-files"])
    pg = b.new_page(viewport={"width":1080,"height":1350}, device_scale_factor=2)
    for i, h in enumerate(m.slides, 1):
        f = f"out/{name}/s{i:02d}.html"; open(f, "w").write(h)
        pg.goto("file://" + os.path.abspath(f)); pg.wait_for_timeout(400)
        pg.screenshot(path=f"out/{name}/s{i:02d}.png")
        Image.open(f"out/{name}/s{i:02d}.png").convert("RGB").save(f"out/{name}/{name}_s{i:02d}.jpg", quality=95); os.remove(f"out/{name}/s{i:02d}.png")
    b.close()
ims = [Image.open(f"out/{name}/{name}_s{i:02d}.jpg").resize((360,450)) for i in range(1, len(m.slides)+1)]
S = Image.new("RGB", (360*5, 450*((len(ims)+4)//5)), "white")
for k, im in enumerate(ims): S.paste(im, ((k%5)*360, (k//5)*450))
S.save(f"out/{name}_sheet.jpg", quality=88)
