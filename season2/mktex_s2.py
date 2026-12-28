# Generates Season 2 Papan Pengumuman RT texture (editable easter-egg per episode!)
import sys, os
from PIL import Image, ImageDraw, ImageFont

out_dir = sys.argv[1] if len(sys.argv) > 1 else 'tex'
os.makedirs(out_dir, exist_ok=True)

def make_papan_rt(fname='papan_rt_s2.png', header='PENGUMUMAN RT 03', lines=None):
    if lines is None:
        lines = [
            '1. Kerja Bakti Minggu 06:30',
            '2. Rapat RT TEPAT WAKTU!',
            '3. Posyandu Balita: Rabu',
            '4. Jaga Kebersihan Gang',
            '   — Pak Darto (Kades)',
        ]
    W, H = 640, 480
    im = Image.new('RGB', (W, H), (242, 236, 222))
    d = ImageDraw.Draw(im)
    # Green village header bar
    d.rectangle([0, 0, W, 92], fill=(38, 108, 76))
    d.rectangle([0, 92, W, 102], fill=(242, 193, 78))
    try:
        f_h = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 42)
        f_b = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 30)
    except Exception:
        f_h = f_b = ImageFont.load_default()
    d.text((64, 24), header, fill=(255, 250, 235), font=f_h)
    y = 132
    for ln in lines:
        d.text((38, y), ln, fill=(42, 34, 26), font=f_b)
        y += 62
    # Subtle corkboard border
    d.rectangle([4, 4, W - 5, H - 5], outline=(92, 60, 34), width=8)
    im.save(os.path.join(out_dir, fname))
    print('ok mktex_s2:', os.path.join(out_dir, fname))

if __name__ == '__main__':
    make_papan_rt()
