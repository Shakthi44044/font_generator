"""
Convert SVG glyphs in `vector_glyphs/` into a single TTF using FontForge's Python scripting.

This script generates a temporary FontForge script and tries to run it via `fontforge -script`.
Requires FontForge installed and `fontforge.exe` available on PATH (Windows) or `fontforge` on Linux/Mac.

Output: `output_fonts/handwriting.ttf`
"""
import os
import glob
import shutil
import subprocess
import tempfile
import json

SVG_DIR = 'vector_glyphs'
OUT_DIR = 'output_fonts'
FONT_NAME = 'HandwritingFromSamples'
OUT_TTF = os.path.join(OUT_DIR, 'handwriting.ttf')

os.makedirs(OUT_DIR, exist_ok=True)


def find_fontforge_cli():
    # try common executable names
    ff = shutil.which('fontforge') or shutil.which('fontforge.exe')
    return ff


def generate_fontforge_script(svg_map, script_path):
    # svg_map: list of tuples (unicode_int, svg_path)
    lines = []
    lines.append('#!fontforge -script')
    lines.append('import fontforge')
    lines.append("font = fontforge.font()")
    lines.append(f"font.encoding = 'UnicodeFull'")
    lines.append(f"font.familyname = '{FONT_NAME}'")
    lines.append(f"font.fontname = '{FONT_NAME}'")
    lines.append(f"font.fullname = '{FONT_NAME}'")
    # set basic metrics (units per em = 1000)
    lines.append("font.em = 1000")
    lines.append("font.ascent = 800")
    lines.append("font.descent = 200")

    for codepoint, svg in svg_map:
        svg_escaped = svg.replace('\\', '\\\\')
        lines.append(f"glyph = font.createChar({codepoint})")
        lines.append(f"glyph.importOutlines(r'{svg_escaped}')")
        lines.append("glyph.removeOverlap()")
        lines.append("glyph.correctDirection()")
        lines.append("# set simple metrics from bounding box with small padding")
        lines.append("bb = glyph.boundingBox()")
        lines.append("width = (bb[2] - bb[0]) if bb else 500")
        lines.append("glyph.left_side_bearing = 0")
        lines.append("glyph.right_side_bearing = 0")
        lines.append("glyph.width = int(width + 50)")

    lines.append(f"font.generate(r'{OUT_TTF.replace('\\','\\\\')}')")
    lines.append('font.close()')

    with open(script_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))


def build_svg_map():
    # Map filenames to unicode codepoints. Filenames should be single characters, e.g. A.svg, a.svg, 1.svg, @.svg
    svg_files = glob.glob(os.path.join(SVG_DIR, '*.svg'))
    svg_map = []
    # load optional name map
    name_map_path = os.path.join(os.path.dirname(__file__), 'glyph_name_map.json')
    name_map = {}
    if os.path.exists(name_map_path):
        try:
            with open(name_map_path, 'r', encoding='utf-8') as f:
                name_map = json.load(f)
        except Exception:
            name_map = {}
    for p in svg_files:
        name = os.path.splitext(os.path.basename(p))[0]
        codepoint = None
        if len(name) == 1:
            codepoint = ord(name)
        else:
            # try name map
            if name in name_map:
                codepoint = int(name_map[name])
            else:
                print('Skipping', p, "— filename not a single char and not in glyph_name_map.json")
                continue
        svg_map.append((codepoint, os.path.abspath(p)))
    return svg_map


def main():
    svg_map = build_svg_map()
    if not svg_map:
        print('No SVG glyphs found in', SVG_DIR)
        return

    ff = find_fontforge_cli()
    if not ff:
        print('FontForge executable not found. To create a TTF you must install FontForge.')
        print('Windows: https://fontforge.org/en-US/downloads/windows/ (use the installer or MSYS build)')
        print('Alternatively, use Linux subsystem or a package manager to install fontforge.')
        return

    with tempfile.NamedTemporaryFile(suffix='.py', delete=False, mode='w', encoding='utf-8') as tf:
        script_path = tf.name
    try:
        generate_fontforge_script(svg_map, script_path)
        print('Generated FontForge script at', script_path)
        # run fontforge script
        subprocess.run([ff, '-script', script_path], check=True)
        if os.path.exists(OUT_TTF):
            print('TTF generated at', OUT_TTF)
        else:
            print('FontForge ran but TTF not found at expected location')
    except subprocess.CalledProcessError as e:
        print('FontForge failed:', e)
    finally:
        try:
            os.remove(script_path)
        except Exception:
            pass


if __name__ == '__main__':
    main()
