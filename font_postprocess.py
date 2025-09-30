"""
Post-process a generated TTF with FontForge to improve metrics and kerning.

This script generates a FontForge script that:
- opens the TTF produced by `svg_to_ttf.py`
- normalizes glyph metrics (units per em, ascent/descent)
- auto-generates side bearings based on bounding boxes
- runs auto-hinting and simplifies outlines
- runs a basic pairwise kerning pass for common pairs (AV, To, Ty, WA, etc.) using a heuristic

Requires `fontforge` on PATH. Run with:
    python font_postprocess.py
"""
import os
import shutil
import subprocess
import tempfile

IN_TTF = 'output_fonts/handwriting.ttf'
OUT_TTF = 'output_fonts/handwriting-processed.ttf'


def find_fontforge_cli():
    return shutil.which('fontforge') or shutil.which('fontforge.exe')


COMMON_PAIRS = ['AV', 'To', 'Ty', 'WA', 'VA', 'Yo', 'Yo', 'Te', 'Ta', 'To']


def generate_postprocess_script(in_ttf, out_ttf, script_path):
    lines = []
    lines.append('#!fontforge -script')
    lines.append('import fontforge')
    lines.append(f"font = fontforge.open(r'{in_ttf.replace('\\','\\\\')}')")
    lines.append("font.selection.all()")
    lines.append("font.removeOverlap()")
    lines.append("font.simplify()")
    lines.append("font.selection.none()")
    lines.append("font.em = 1000")
    lines.append("font.ascent = 800")
    lines.append("font.descent = 200")
    lines.append("# set side bearings from bbox")
    lines.append("for g in font.glyphs():")
    lines.append("    try:")
    lines.append("        bb = g.boundingBox()")
    lines.append("        if bb:")
    lines.append("            w = bb[2] - bb[0]")
    lines.append("            g.left_side_bearing = int(w * 0.08)")
    lines.append("            g.right_side_bearing = int(w * 0.08)")
    lines.append("            g.width = int(w + g.left_side_bearing + g.right_side_bearing)")
    lines.append("    except Exception:")
    lines.append("        pass")
    lines.append("# basic kerning heuristics for common pairs")
    lines.append("pairs = ['AV','To','Ty','WA','VA','Yo','Te','Ta']")
    lines.append("for p in pairs:")
    lines.append("    try:")
    lines.append("        left = font[p[0]]")
    lines.append("        right = font[p[1]]")
    lines.append("        kern = -int(min(left.width, right.width) * 0.06)")
    lines.append("        font.addKerningPair(left, right, kern)")
    lines.append("    except Exception:")
    lines.append("        pass")
    lines.append("# autohint and generate output")
    lines.append("font.autoHint()")
    lines.append(f"font.generate(r'{out_ttf.replace('\\','\\\\')}')")
    lines.append('font.close()')

    with open(script_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))


def main():
    if not os.path.exists(IN_TTF):
        print('Input TTF not found:', IN_TTF)
        return
    ff = find_fontforge_cli()
    if not ff:
        print('FontForge not found. Install FontForge to run post-processing.')
        return
    with tempfile.NamedTemporaryFile(suffix='.py', delete=False, mode='w', encoding='utf-8') as tf:
        script_path = tf.name
    try:
        generate_postprocess_script(IN_TTF, OUT_TTF, script_path)
        print('Generated postprocess script at', script_path)
        subprocess.run([ff, '-script', script_path], check=True)
        if os.path.exists(OUT_TTF):
            print('Processed TTF written to', OUT_TTF)
        else:
            print('FontForge ran but processed TTF not found at expected location')
    except subprocess.CalledProcessError as e:
        print('FontForge postprocess failed:', e)
    finally:
        try:
            os.remove(script_path)
        except Exception:
            pass


if __name__ == '__main__':
    main()
