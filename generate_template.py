"""
Generate a printable handwriting template PDF.

This script creates a multi-page PDF with labeled boxes for each character so users can print
and fill them by hand, then scan or photograph the filled sheet back into the project.

Usage:
    python generate_template.py --output handwriting_template.pdf

Requires: reportlab
"""
import os
import math
import argparse
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4, landscape, portrait
from reportlab.lib.units import mm

CHARACTERS = [
    'A','B','C','D','E','F','G','H','I','J','K','L','M','N','O','P','Q','R','S','T','U','V','W','X','Y','Z',
    'a','b','c','d','e','f','g','h','i','j','k','l','m','n','o','p','q','r','s','t','u','v','w','x','y','z',
    '0','1','2','3','4','5','6','7','8','9',
    '!','@','#','$','%','^','&','*','(',')','-','_','=','+','[',']','{','}',';',':','"','\'','<','>','.',',','?','/'
]

DEFAULT_COLS = 6
DEFAULT_ROWS = 8
BOX_SIZE_MM = 35  # square box side in mm
LABEL_HEIGHT_MM = 8
MARGIN_MM = 15


def mm_to_pt(mm_val):
    return mm_val * mm


def draw_template(output_path, cols=DEFAULT_COLS, rows=DEFAULT_ROWS, page_size=A4, landscape_mode=False):
    if landscape_mode:
        page_size = landscape(page_size)
    else:
        page_size = portrait(page_size)

    c = canvas.Canvas(output_path, pagesize=page_size)
    width, height = page_size

    box_w = mm_to_pt(BOX_SIZE_MM)
    box_h = box_w
    label_h = mm_to_pt(LABEL_HEIGHT_MM)
    margin = mm_to_pt(MARGIN_MM)

    usable_w = width - 2 * margin
    usable_h = height - 2 * margin

    # compute spacing
    h_spacing = (usable_w - cols * box_w) / max(1, cols - 1) if cols > 1 else 0
    v_spacing = (usable_h - rows * (box_h + label_h)) / max(1, rows - 1) if rows > 1 else 0

    per_page = cols * rows
    pages = math.ceil(len(CHARACTERS) / per_page)

    char_index = 0
    for p in range(pages):
        # header
        c.setFont("Helvetica-Bold", 14)
        c.drawString(margin, height - margin + mm_to_pt(2), "Handwriting Template - Page %d/%d" % (p+1, pages))
        c.setFont("Helvetica", 9)
        c.drawString(margin, height - margin - mm_to_pt(2), "Write one character inside each box. Use a dark pen and keep stroke within the box.")

        # draw grid
        for r in range(rows):
            for col in range(cols):
                x = margin + col * (box_w + h_spacing)
                y = height - margin - (r + 1) * (box_h + label_h) - r * v_spacing

                # draw label area above box
                label_box_y = y + box_h
                # draw box
                c.rect(x, y, box_w, box_h)

                # draw small center guide lines (optional)
                # vertical center line
                c.setStrokeColorRGB(0.8, 0.8, 0.8)
                c.line(x + box_w / 2, y, x + box_w / 2, y + box_h)
                # baseline
                c.line(x, y + mm_to_pt(8), x + box_w, y + mm_to_pt(8))
                c.setStrokeColorRGB(0, 0, 0)

                # label character if available
                if char_index < len(CHARACTERS):
                    ch = CHARACTERS[char_index]
                    # draw the prompt label above the box, centered
                    c.setFont("Helvetica-Bold", 16)
                    text_w = c.stringWidth(ch, "Helvetica-Bold", 16)
                    c.drawString(x + (box_w - text_w) / 2, label_box_y + mm_to_pt(1), ch)
                    char_index += 1
                else:
                    # empty label
                    pass

        # footer with name/date
        c.setFont("Helvetica", 10)
        c.drawString(margin, margin / 2, "Name: ______________________    Date: _________________")

        c.showPage()

    c.save()
    print(f"Template saved to {output_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate handwriting template PDF")
    parser.add_argument("--output", "-o", default="handwriting_template.pdf", help="Output PDF path")
    parser.add_argument("--cols", type=int, default=DEFAULT_COLS, help="Number of columns per page")
    parser.add_argument("--rows", type=int, default=DEFAULT_ROWS, help="Number of rows per page")
    parser.add_argument("--landscape", action="store_true", help="Use landscape orientation")

    args = parser.parse_args()

    out_dir = os.path.dirname(args.output) or os.getcwd()
    if out_dir and not os.path.exists(out_dir):
        os.makedirs(out_dir, exist_ok=True)

    draw_template(args.output, cols=args.cols, rows=args.rows, landscape_mode=args.landscape)
