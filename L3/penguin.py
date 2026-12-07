"""L3 warm-up: why ECB leaks structure.

    pip install pillow
    python3 penguin.py logo.png        -> logo_ecb.png and logo_ctr.png

Works with any image Pillow can open (PNG, JPEG, BMP, ...). Logos, icons and
drawings with large areas of one colour work best; photos show much less.

Only the pixel bytes are encrypted (the image size is kept), so the result can
still be shown as an image: exactly what an eavesdropper would see if the raw
pixels were sent encrypted.
"""

import os
import sys

from Crypto.Cipher import AES
from PIL import Image

src = sys.argv[1]
img = Image.open(src).convert("RGB")
w, h = img.size
data = img.tobytes()                       # 3 bytes per pixel, row by row
cut = len(data) - len(data) % 16           # ECB needs whole 16-byte blocks
key = os.urandom(16)

base = src.rsplit(".", 1)[0]
for mode, cipher in [("ecb", AES.new(key, AES.MODE_ECB)), ("ctr", AES.new(key, AES.MODE_CTR))]:
    enc = cipher.encrypt(data[:cut]) + data[cut:]
    Image.frombytes("RGB", (w, h), enc).save(f"{base}_{mode}.png")
print(f"wrote {base}_ecb.png and {base}_ctr.png")
