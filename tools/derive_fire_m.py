"""男生火形臉：照《麻衣神相》「下闊上頭尖」，用男生鵝蛋臉改出來。
額頭往內收、下半臉往外撐（每一列各自水平縮放，中線不動），脖子以下不動。
用法：python3 tools/derive_fire_m.py  → 產生 raw/head/face_fire_m.jpg，再跑 build_assets.py
使用者原本畫的倒三角版本留在 raw/unused/face_fire_m_user.jpg。"""
import sys, os
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
sys.path.insert(0, os.path.dirname(__file__))
import build_assets as B

SRC, DST = 'raw/head/face_oval_m.jpg', 'raw/head/face_fire_m.jpg'
TOP_K, LOW_K = .86, 1.20          # 額頭寬度倍率、下半臉寬度倍率

img = np.asarray(Image.open(SRC).convert('RGB')).astype(np.float32)
H, W = img.shape[:2]
a, al = B.key(B.load(SRC, (1024, 1024)))
g = B.face_geo(a, al)
s = H / 1024
top, chin, cx = g['top'] * s, g['chin'] * s, g['cx'] * s

def smooth(t):
    t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)

y = np.arange(H, dtype=np.float32)
t = (y - top) / (chin - top)
f = TOP_K + (LOW_K - TOP_K) * smooth((t - .15) / .6)   # 頭頂到眼睛附近慢慢變寬，下顎最寬
f[y > chin + 6 * s] = 1.0                              # 下巴以下（脖子、肩膀）不動
f = ndi.gaussian_filter1d(f, 3 * s)
Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
srcX = cx + (X - cx) / f[:, None]
out = np.dstack([ndi.map_coordinates(img[..., c], [Y, srcX], order=1, mode='nearest') for c in range(3)])
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(DST, quality=95)
print('寫出', DST, '倍率', TOP_K, '→', LOW_K)
