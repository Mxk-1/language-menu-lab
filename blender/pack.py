"""把渲染好的图层转成 WebP 放进体验页，并拼一张预览。用法：python3 pack.py <国家>"""
import os, sys
from PIL import Image, ImageChops

# order：从后到前；fade：远山左边从哪淡到哪（菜单 px），给左边的文字让位；foot：山脚淡出的范围；shadow：带接影平面的图层
COUNTRIES = {
    "ko": dict(order=("lantern1", "tower", "hills", "palace", "front", "lantern0", "lantern2", "road", "bus"), fade=(118, 140), foot=(104, 128), shadow=("bus",)),
    "it": dict(order=("hills", "duomo", "pisa", "colosseum", "front", "road", "car"), fade=(112, 142), foot=(100, 117), shadow=("car",)),
    "th": dict(order=("sky1", "hills", "prang", "chedi", "temple", "front", "sky0", "sky2", "boat"), fade=(124, 150), foot=(114, 134), shadow=()),
    "ru": dict(order=("hills", "kremlin", "basil", "front", "road", "troika"), fade=(112, 142), foot=(100, 117), shadow=("troika",)),
}
here = os.path.dirname(os.path.abspath(__file__)); code = sys.argv[1]; country = COUNTRIES[code]
SRC, DST = f"{here}/out/{code}", f"{here}/../public/media/countries/{code}"
os.makedirs(DST, exist_ok=True)


def smooth(a, b, v):
    t = min(1, max(0, (v - a) / (b - a))); return t * t * (3 - 2 * t)


view = Image.new("RGBA", (1624, 868), "white")
for name in country["order"]:
    im = Image.open(f"{SRC}/{name}.png").convert("RGBA")
    if name == "hills":
        w, h = 203, 109; fade = Image.new("L", (w, h)); a, b = country["fade"]
        fade.putdata([round(255 * smooth(a, b, x / w * 232 + (1 - y / h) * 30) * (1 - smooth(.7, .86, y / h) * (1 - smooth(*country["foot"], x / w * 232)))) for y in range(h) for x in range(w)])
        im.putalpha(ImageChops.multiply(im.getchannel("A"), fade.resize(im.size, Image.BICUBIC)))
    if name in country["shadow"]: im.putalpha(im.getchannel("A").point(lambda v: 0 if v < 10 else v))   # 接影平面留下的一层极淡底色
    im.save(f"{DST}/{name}.webp", quality=88, method=6); view.alpha_composite(im)
    print(name, im.getchannel("A").getbbox(), os.path.getsize(f"{DST}/{name}.webp") // 1024, "KB")
view.convert("RGB").save(f"{here}/out/{code}.png")
