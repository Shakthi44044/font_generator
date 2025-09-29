import os
from PIL import Image, ImageDraw, ImageFont

# create sample directory and an example image
os.makedirs('handwriting_samples', exist_ok=True)
img = Image.new('RGB', (400, 400), 'white')
draw = ImageDraw.Draw(img)
# use default font - draw a big letter A
try:
    font = ImageFont.truetype('arial.ttf', 200)
except Exception:
    font = ImageFont.load_default()

# compute text bbox and draw centered
bbox = draw.textbbox((0, 0), 'A', font=font)
text_w = bbox[2] - bbox[0]
text_h = bbox[3] - bbox[1]
draw.text(((400-text_w)//2, (400-text_h)//2), 'A', fill='black', font=font)
img.save('handwriting_samples/A.png')

# run preprocessing
import preprocess
out = preprocess.preprocess_image('handwriting_samples/A.png', 'preprocessed/A.png')
print('Output written to', out)
assert os.path.exists(out)
print('Test passed')
