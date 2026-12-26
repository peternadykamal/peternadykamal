"""Render the README artwork with Python 3, Chromium, and FFmpeg.

Run python3 design/render.py from the repository. CHROMIUM and FFMPEG can
point to alternate executables. The artwork uses Noto Serif Display and Noto Sans.
"""

import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory


DESIGN = Path(__file__).resolve().parent
ASSETS = DESIGN.parent / 'assets'
ARTWORK = (DESIGN / 'components.html').as_uri()
FRAMES = (
    ('masthead', 'profile-masthead', 752, 170),
    ('masthead', 'profile-masthead-compact', 370, 128),
    ('skills', 'skills', 752, 115),
    ('skills', 'skills-compact', 370, 240),
    ('projects', 'projects-section', 752, 110),
    ('writing', 'writing-section', 752, 110),
    ('nixos', 'nixos-config', 370, 285),
)


def main():
    chromium = os.environ.get('CHROMIUM', 'chromium')
    ffmpeg = os.environ.get('FFMPEG', 'ffmpeg')
    with TemporaryDirectory(prefix='readme-render-') as temp:
        temp_path = Path(temp)
        for section, filename, width, height in FRAMES:
            png_path = temp_path / f'{filename}.png'
            image_path = temp_path / f'{filename}.webp'
            subprocess.run([
                chromium, '--headless', '--disable-gpu', '--hide-scrollbars',
                '--no-first-run', '--force-device-scale-factor=2',
                '--default-background-color=00000000',
                f'--user-data-dir={temp_path / "browser"}',
                f'--window-size={width},{height}', f'--screenshot={png_path}',
                f'{ARTWORK}#{section}',
            ], check=True, timeout=25, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            subprocess.run([
                ffmpeg, '-hide_banner', '-loglevel', 'error', '-i', str(png_path),
                '-frames:v', '1', '-c:v', 'libwebp', '-quality', '88', str(image_path),
            ], check=True, timeout=15)
        for _, filename, _, _ in FRAMES:
            image_name = f'{filename}.webp'
            (ASSETS / image_name).write_bytes((temp_path / image_name).read_bytes())
            print(f'Rendered assets/{image_name}')


if __name__ == '__main__':
    main()
