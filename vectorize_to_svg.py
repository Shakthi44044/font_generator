"""
Vectorize preprocessed glyph PNGs into SVG outlines using potrace (via py_potrace wrapper).

Outputs go to `vector_glyphs/`.

Notes:
- This requires either `potrace` binary or a Python binding like `potrace` (py-potrace).
- If not installed, the script will instruct the user how to install potrace.
"""
import os
import glob
import shutil
import subprocess
import tempfile
from PIL import Image

import argparse

INPUT_DIR = 'preprocessed'
OUTPUT_DIR = 'vector_glyphs'


def parse_args():
    p = argparse.ArgumentParser(description='Vectorize PNGs to SVG using potrace')
    p.add_argument('--input', '-i', default=INPUT_DIR, help='Input directory with PNG files')
    p.add_argument('--output', '-o', default=OUTPUT_DIR, help='Output directory for SVG files')
    return p.parse_args()


args = None


def ensure_dirs(out_dir):
    os.makedirs(out_dir, exist_ok=True)


def find_potrace_cli():
    # check common binary name in PATH
    exe = shutil.which('potrace')
    if exe:
        return exe
    # on some systems binary may be potrace.exe
    exe = shutil.which('potrace.exe')
    return exe


def run_potrace_cli(potrace_exe, in_pbm, out_svg):
    # call: potrace input.pbm -s -o output.svg
    cmd = [potrace_exe, in_pbm, '-s', '-o', out_svg]
    subprocess.run(cmd, check=True)


def png_to_pbm(in_png, out_pbm):
    # Write an ASCII PBM (P1) file manually to avoid platform-specific Pillow PBM issues.
    img = Image.open(in_png).convert('L')
    w, h = img.size
    pixels = img.load()
    with open(out_pbm, 'w', encoding='ascii') as f:
        f.write('P1\n')
        f.write(f'{w} {h}\n')
        for y in range(h):
            row_vals = []
            for x in range(w):
                # treat dark pixels as foreground (1), light as background (0)
                v = pixels[x, y]
                bit = '1' if v < 128 else '0'
                row_vals.append(bit)
            f.write(' '.join(row_vals) + '\n')


def write_placeholder_svg(in_png, out_svg):
    img = Image.open(in_png)
    w, h = img.size
    with open(out_svg, 'w', encoding='utf-8') as f:
        f.write('<?xml version="1.0"?>\n')
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">\n')
        # embed image by relative path
        rel_path = os.path.relpath(in_png, os.path.dirname(out_svg)).replace('\\', '/')
        f.write(f'<image href="{rel_path}" width="{w}" height="{h}" />\n')
        f.write('</svg>\n')


def main():
    global args
    args = parse_args()
    potrace_exe = find_potrace_cli()
    input_dir = args.input
    output_dir = args.output
    ensure_dirs(output_dir)
    png_files = glob.glob(os.path.join(input_dir, '*.png'))
    if not png_files:
        print(f'No PNGs found in {input_dir}.')
        return

    if not potrace_exe:
        print('potrace CLI not found in PATH. Falling back to SVG placeholders.')
        for p in png_files:
            basename = os.path.basename(p)
            dest = os.path.join(output_dir, basename.replace('.png', '.svg'))
            write_placeholder_svg(p, dest)
            print('Wrote placeholder', dest)
        print('To enable true vectorization, install potrace and add it to PATH: http://potrace.sourceforge.net/')
        return

    print('Found potrace executable at', potrace_exe)
    for p in png_files:
        basename = os.path.basename(p)
        out_svg = os.path.join(output_dir, basename.replace('.png', '.svg'))
        # create temporary PBM
        with tempfile.NamedTemporaryFile(suffix='.pbm', delete=False) as tf:
            pbm_path = tf.name
        try:
            png_to_pbm(p, pbm_path)
            run_potrace_cli(potrace_exe, pbm_path, out_svg)
            print('Vectorized', p, '->', out_svg)
        except subprocess.CalledProcessError as e:
            print('potrace failed for', p, e)
            write_placeholder_svg(p, out_svg)
            print('Wrote placeholder', out_svg)
        except Exception as e:
            print('Failed to vectorize', p, e)
        finally:
            try:
                os.remove(pbm_path)
            except Exception:
                pass


if __name__ == '__main__':
    main()
