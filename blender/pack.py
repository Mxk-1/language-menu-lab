"""把渲染好的韩国图层转成 WebP，放进体验页；远山的左下角淡出。"""
import os
from PIL import Image, ImageChops
SRC, DST = "out/ko", "../public/media/countries/ko"
os.makedirs(DST, exist_ok=True)
smooth = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (v - a) / (b - a))))
for f in sorted(os.listdir(SRC)):
    im = Image.open(f"{SRC}/{f}").convert("RGBA")
    if f == "hills.png":
        w, h = 203, 109; fade = Image.new("L", (w, h))
        fade.putdata([round(255 * smooth(118, 140, x / w * 232 + (1 - y / h) * 30) * (1 - smooth(.7, .86, y / h) * (1 - smooth(104, 128, x / w * 232)))) for y in range(h) for x in range(w)])
        im.putalpha(ImageChops.multiply(im.getchannel("A"), fade.resize(im.size, Image.BICUBIC)))
    if f == "bus.png": im.putalpha(im.getchannel("A").point(lambda a: 0 if a < 10 else a))   # 接影子的平面留下的一层极淡底色
    im.save(f"{DST}/{f[:-4]}.webp", quality=88, method=6); print(f, im.getchannel("A").getbbox(), os.path.getsize(f"{DST}/{f[:-4]}.webp") // 1024, "KB")
o = Image.new("RGBA", (1624, 868), "white")
for n in ("lantern1", "tower", "hills", "palace", "front", "lantern0", "lantern2", "road", "bus"):
    if os.path.exists(f"{DST}/{n}.webp"): o.alpha_composite(Image.open(f"{DST}/{n}.webp").convert("RGBA"))
o.convert("RGB").save("out/ko.png")
