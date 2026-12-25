"""画会翻转的雪花，24 格排成一行，给俄罗斯的下雪用。颜色偏蓝，浅色和深色主题下都看得见。用法：python3 snow.py"""
import math, os
from PIL import Image, ImageDraw
N, S, K = 24, 52, 6; here = os.path.dirname(os.path.abspath(__file__)); sheet = Image.new("RGBA", (N * S, S))
for f in range(N):
    big = Image.new("RGBA", (S * K, S * K), (142, 182, 226, 0)); pen = ImageDraw.Draw(big); c = S * K / 2; flat = .35 + .65 * abs(math.cos(math.pi * f / N)); ink = (142, 182, 226, 255)
    at = lambda r, a: (c + r * K * math.cos(a) * flat, c + r * K * math.sin(a))
    for i in range(6):
        a = i * math.pi / 3; pen.line([at(0, a), at(23, a)], ink, 4 * K)
        for r, b in ((10, 8), (16, 6)):
            for s in (-1, 1): p = at(r, a); q = (p[0] + b * K * math.cos(a + s * math.pi / 3) * flat, p[1] + b * K * math.sin(a + s * math.pi / 3)); pen.line([p, q], ink, 3 * K)
    sheet.paste(big.resize((S, S), Image.LANCZOS), (f * S, 0))
sheet.save(f"{here}/../public/media/countries/ru/snow.webp", quality=90, method=6)
