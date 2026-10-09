# Handwriting Font Generator

This project helps users generate a font from their own handwriting.

The project contains two workflows:

- **Font generation:** the Flask UI and the preprocessing/vectorization/FontForge pipeline.
- **Style-transfer experiment:** the optional PyTorch training and inference scripts.

Generated working files are intentionally kept out of version control. The pipeline recreates
`preprocessed/`, `vector_glyphs/`, `generated/`, and `pipeline.log` when needed.

Quick start
1. Install dependencies:

   pip install -r requirements.txt

2. Generate a printable template:

   python generate_template.py --output handwriting_template.pdf

3. Print the PDF, fill each box with your handwriting, scan or photograph each filled character, and save the images into the `handwriting_samples/` folder. File names should match the labeled character (e.g. `A.png`, `b.png`, `1.png`, `@.png`).

Next steps
- Preprocess the images (resize, deskew, binarize).
- Train an image-to-image model (e.g., Pix2Pix) to translate template characters into the user's handwriting style.
- Generate all font glyphs and package them into a TTF using `fonttools`.

Preprocessing
-------------

Run the preprocessing pipeline to convert scanned/photographed character images into normalized 128x128 PNGs:

```powershell
pip install -r requirements.txt
python preprocess.py
```

Put your scanned character images in `handwriting_samples/` named like `A.png`, `b.png`, `1.png`, `@.png`. The processed outputs will be created in `preprocessed/`.

SVG -> TTF (FontForge)
----------------------

Once you have `vector_glyphs/*.svg`, convert them into an installable TTF using FontForge:

1. Install FontForge and ensure `fontforge` (or `fontforge.exe` on Windows) is on your PATH.
2. Run:

```powershell
python svg_to_ttf.py
```

The script maps single-character SVG filenames (e.g., `A.svg`) to Unicode codepoints and generates `output_fonts/handwriting.ttf`.

Post-processing the TTF
----------------------

After generating `output_fonts/handwriting.ttf`, run postprocessing to improve metrics and add basic kerning:

```powershell
python font_postprocess.py
```

This will create `output_fonts/handwriting-processed.ttf`.

Run in Docker
-------------

There is a `Dockerfile` that installs `potrace` and `fontforge` and runs the Flask app. To build and run the container:

```powershell
docker build -t handwriting-font-generator .
docker run -p 5000:5000 handwriting-font-generator
```

Browse to http://127.0.0.1:5000 to use the web UI.

View logs
--------

The pipeline writes `pipeline.log` in the project root. You can view it via the web UI Logs page or open the file directly. The log is a runtime file and is ignored by Git.

Project layout
--------------

| Path | Purpose |
| --- | --- |
| `app.py` | Flask web interface |
| `build_pipeline.py` | Runs the four font-generation stages |
| `preprocess.py`, `vectorize_to_svg.py` | Normalize images and create SVG glyphs |
| `svg_to_ttf.py`, `font_postprocess.py` | Build and improve the TTF |
| `generate_template.py` | Create the printable handwriting sheet |
| `train_model.py`, `dataset.py`, `inference.py` | Optional PyTorch workflow |
| `templates/`, `handwritten/` | Training data |
| `models/` | Trained model checkpoints |
| `handwriting_samples/` | User-provided handwriting images |
| `output_fonts/` | Downloadable font artifacts |
| `tests/` | Automated tests |

The old `collect_handwriting_samples.py` helper was removed because it only printed the same
instructions already shown in the web UI and this README.
