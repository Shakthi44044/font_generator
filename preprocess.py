"""
Preprocessing pipeline for handwriting images.

- Loads images from handwriting_samples/
- Converts to grayscale
- Binarizes using Otsu's threshold (fallback to fixed threshold)
- Crops to content bounding box
- Centers content on a square canvas
- Resizes to 128x128
- Saves to preprocessed/ with same filename

Usage:
    python preprocess.py

Requires: Pillow, numpy
"""
import os
from PIL import Image, ImageOps, ImageFilter
import numpy as np

INPUT_DIR = "handwriting_samples"
OUTPUT_DIR = "preprocessed"
TARGET_SIZE = (128, 128)
PADDING = 10  # pixels of padding around content after crop

os.makedirs(OUTPUT_DIR, exist_ok=True)


def otsu_threshold(np_img):
    # np_img expected uint8 grayscale
    pixel_counts = np.bincount(np_img.flatten(), minlength=256)
    total = np_img.size
    sum_total = np.dot(np.arange(256), pixel_counts)

    sum_bg = 0
    weight_bg = 0
    max_var = 0
    threshold = 0

    for t in range(256):
        weight_bg += pixel_counts[t]
        if weight_bg == 0:
            continue
        weight_fg = total - weight_bg
        if weight_fg == 0:
            break
        sum_bg += t * pixel_counts[t]
        mean_bg = sum_bg / weight_bg
        mean_fg = (sum_total - sum_bg) / weight_fg
        var_between = weight_bg * weight_fg * (mean_bg - mean_fg) ** 2
        if var_between > max_var:
            max_var = var_between
            threshold = t
    return threshold


def preprocess_image(in_path, out_path, target_size=TARGET_SIZE):
    img = Image.open(in_path).convert('L')  # grayscale

    # enhance contrast slightly
    img = ImageOps.autocontrast(img, cutoff=0)

    np_img = np.array(img)

    # compute threshold using Otsu
    try:
        t = otsu_threshold(np_img)
    except Exception:
        t = 128

    # Binarize: foreground (ink) -> black (0), background -> white (255)
    bw = (np_img < t).astype(np.uint8) * 255
    bw_img = Image.fromarray(bw).convert('L')

    # find bounding box of content
    bbox = bw_img.getbbox()
    if bbox is None:
        # empty image - create blank target
        canvas = Image.new('L', target_size, 255)
        canvas.save(out_path)
        return out_path

    left, upper, right, lower = bbox
    left = max(0, left - PADDING)
    upper = max(0, upper - PADDING)
    right = min(img.width, right + PADDING)
    lower = min(img.height, lower + PADDING)

    cropped = img.crop((left, upper, right, lower))

    # Make content black on white and invert if needed (ensure strokes darker)
    cropped_np = np.array(cropped)
    if np.mean(cropped_np) < 127:
        # likely dark background, invert
        cropped = ImageOps.invert(cropped)

    # Resize while preserving aspect ratio into square canvas
    cropped = ImageOps.autocontrast(cropped)
    cropped = cropped.filter(ImageFilter.SHARPEN)

    w, h = cropped.size
    scale = min((target_size[0] - 4) / w, (target_size[1] - 4) / h)
    new_w = max(1, int(w * scale))
    new_h = max(1, int(h * scale))
    resized = cropped.resize((new_w, new_h), Image.LANCZOS)

    canvas = Image.new('L', target_size, 255)
    paste_x = (target_size[0] - new_w) // 2
    paste_y = (target_size[1] - new_h) // 2
    canvas.paste(resized, (paste_x, paste_y))

    # optional: apply light blur to smooth
    canvas = canvas.filter(ImageFilter.GaussianBlur(radius=0))

    canvas.save(out_path)
    return out_path


if __name__ == '__main__':
    files = [f for f in os.listdir(INPUT_DIR) if f.lower().endswith(('.png', '.jpg', '.jpeg', '.tiff', '.bmp'))]
    if not files:
        print(f"No images found in {INPUT_DIR}. Put scanned/photographed characters named like A.png, b.png there.")
    for fname in files:
        in_path = os.path.join(INPUT_DIR, fname)
        out_path = os.path.join(OUTPUT_DIR, fname)
        try:
            preprocess_image(in_path, out_path)
            print(f"Processed {fname} -> {out_path}")
        except Exception as e:
            print(f"Failed {fname}: {e}")
