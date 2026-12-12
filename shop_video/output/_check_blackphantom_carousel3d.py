from pathlib import Path
import subprocess
from PIL import Image, ImageDraw, ImageFont, ImageChops

root = Path('output')
video = root / 'blackphantom_carousel3d.mp4'
ffmpeg = Path('node_modules/@remotion/compositor-win32-x64-msvc/ffmpeg.exe').resolve()
frames = [18, 78, 138, 198, 258, 318, 378, 438, 59, 60, 119, 120, 479, 0]
paths = {}
for frame in frames:
    out = root / f'check_blackphantom_carousel3d_{frame}.png'
    subprocess.run([str(ffmpeg), '-hide_banner', '-loglevel', 'error', '-y', '-i', str(video), '-ss', f'{frame/30:.9f}', '-frames:v', '1', str(out)], check=True)
    paths[frame] = out
font = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 21)
tw, th, label = 480, 270, 28
sheet = Image.new('RGB', (tw * 4, (th + label) * 4), (8, 10, 13))
draw = ImageDraw.Draw(sheet)
for i, frame in enumerate(frames):
    im = Image.open(paths[frame]).convert('RGB').resize((tw, th), Image.Resampling.LANCZOS)
    x, y = (i % 4) * tw, (i // 4) * (th + label)
    sheet.paste(im, (x, y + label))
    draw.text((x + 12, y + 4), f'Кадр {frame}', font=font, fill=(241, 242, 244))
sheet_path = root / 'blackphantom_carousel3d_checks.png'
sheet.save(sheet_path, optimize=True)

# Quantify boundary transitions against adjacent frames from the rendered movie.
def extract(frame, out):
    subprocess.run([str(ffmpeg), '-hide_banner', '-loglevel', 'error', '-y', '-i', str(video), '-ss', f'{frame/30:.9f}', '-frames:v', '1', str(out)], check=True)
def mean_diff(a, b):
    x=Image.open(a).convert('RGB'); y=Image.open(b).convert('RGB')
    return sum(ImageChops.difference(x,y).convert('L').getdata())/(x.width*y.height)
for a,b in [(59,60),(119,120),(478,479),(479,0)]:
    pa=paths.get(a); pb=paths.get(b)
    if pa is None: pa=root/f'_boundary_{a}.png'; extract(a,pa)
    if pb is None: pb=root/f'_boundary_{b}.png'; extract(b,pb)
    print(f'frame {a}->{b}: mean grayscale difference {mean_diff(pa,pb):.3f}')
    for p in (root/f'_boundary_{a}.png',root/f'_boundary_{b}.png'):
        if p.exists(): p.unlink()
print(f'{sheet_path.name}: {sheet_path.stat().st_size} bytes; checked {len(paths)} frames')
