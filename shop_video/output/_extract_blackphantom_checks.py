from pathlib import Path
import subprocess
from PIL import Image, ImageDraw, ImageFont

root = Path('output')
ffmpeg = Path('node_modules/@remotion/compositor-win32-x64-msvc/ffmpeg.exe').resolve()
scenes = {
    'automation': 'blackphantom_automation.mp4',
    'ecommerce': 'blackphantom_ecommerce.mp4',
    'software': 'blackphantom_software.mp4',
}
frames = [34, 58, 76, 120]
font = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 24)
for key, filename in scenes.items():
    video = root / filename
    frame_paths = []
    for frame in (34, 58, 120):
        target = root / f'check_{key}_{frame}.png'
        subprocess.run([str(ffmpeg), '-hide_banner', '-loglevel', 'error', '-y', '-i', str(video), '-ss', f'{frame/30:.9f}', '-frames:v', '1', str(target)], check=True)
        frame_paths.append(target)
    frame_paths.insert(2, root / f'check_{key}_76.png')
    sheet = Image.new('RGB', (1920, 1100), (8, 10, 13))
    draw = ImageDraw.Draw(sheet)
    for i, (frame, path) in enumerate(zip(frames, frame_paths)):
        im = Image.open(path).convert('RGB').resize((960, 540), Image.Resampling.LANCZOS)
        x, y = (i % 2) * 960, (i // 2) * 550
        sheet.paste(im, (x, y + 34))
        draw.text((x + 14, y + 4), f'Кадр {frame}', font=font, fill=(241, 242, 244))
    out = root / f'blackphantom_{key}_checks.png'
    sheet.save(out, optimize=True)
    print(f'{key}: ' + ', '.join(f'{p.name} {p.stat().st_size}' for p in frame_paths))
    print(f'{out.name} {out.stat().st_size}')
