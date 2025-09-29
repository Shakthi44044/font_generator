# Handwriting Font Generator

This project helps users generate a font from their own handwriting.

What we added in this step:
- `generate_template.py`: creates a printable PDF template with labeled boxes for each character.
- `collect_handwriting_samples.py`: guidance for saving photographed/scanned characters into `handwriting_samples/`.
- `requirements.txt`: Python dependencies for running the template generator and later steps.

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

If you want, I can automatically create the preprocessing script next and wire it into the workflow.

Preprocessing
-------------

Run the preprocessing pipeline to convert scanned/photographed character images into normalized 128x128 PNGs:

```powershell
pip install -r requirements.txt
python preprocess.py
```

Put your scanned character images in `handwriting_samples/` named like `A.png`, `b.png`, `1.png`, `@.png`. The processed outputs will be created in `preprocessed/`.
