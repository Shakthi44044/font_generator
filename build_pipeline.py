"""
build_pipeline.py

Orchestrate the full pipeline:
 1. Preprocess images (preprocess.py)
 2. Vectorize preprocessed PNGs to SVG (vectorize_to_svg.py)
 3. Build TTF from SVGs (svg_to_ttf.py)
 4. Post-process TTF (font_postprocess.py)

Each step is executed as a separate subprocess so the scripts remain standalone.
The script continues on errors but reports a summary at the end.

Usage:
    python build_pipeline.py
"""
import sys
import subprocess
import os

ROOT = os.path.dirname(__file__)

STEPS = [
    ("Preprocess images", [sys.executable, os.path.join(ROOT, 'preprocess.py')]),
    ("Vectorize to SVG", [sys.executable, os.path.join(ROOT, 'vectorize_to_svg.py')]),
    ("Build TTF from SVGs", [sys.executable, os.path.join(ROOT, 'svg_to_ttf.py')]),
    ("Post-process TTF", [sys.executable, os.path.join(ROOT, 'font_postprocess.py')]),
]


def run_step(name, cmd):
    print(f"\n=== Step: {name} ===")
    print("Running:", ' '.join(cmd))
    try:
        res = subprocess.run(cmd, check=False)
        rc = res.returncode
        if rc == 0:
            print(f"[OK] {name}")
        else:
            print(f"[WARN] {name} returned code {rc}")
        return rc
    except FileNotFoundError as e:
        print(f"[ERROR] Failed to run {name}: {e}")
        return 127


def main():
    summary = []
    for name, cmd in STEPS:
        rc = run_step(name, cmd)
        summary.append((name, rc))

    print('\n=== Pipeline summary ===')
    for name, rc in summary:
        status = 'OK' if rc == 0 else f'FAILED (rc={rc})'
        print(f" - {name}: {status}")

    failed = [s for s in summary if s[1] != 0]
    if failed:
        print('\nPipeline finished with warnings/errors. Check the messages above.')
        sys.exit(1)
    else:
        print('\nPipeline completed successfully.')


if __name__ == '__main__':
    main()
