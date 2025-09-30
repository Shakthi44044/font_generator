"""
Run generator inference over all templates and save generated glyphs to `generated/`.

Usage:
    python inference.py --model models/checkpoint_epoch_4.pth --templates templates --out generated

If no model is provided, the script will attempt to find the latest checkpoint in `models/`.
"""
import os
import argparse
import glob
import torch
import torchvision.utils as vutils
from train_model import UNetGenerator
from PIL import Image
import torchvision.transforms as T


def find_latest_checkpoint(models_dir='models'):
    files = glob.glob(os.path.join(models_dir, 'checkpoint_epoch_*.pth'))
    if not files:
        return None
    files.sort(key=os.path.getmtime)
    return files[-1]


def load_image(path):
    t = Image.open(path).convert('L')
    transform = T.Compose([
        T.Resize((128,128)),
        T.ToTensor(),
        T.Normalize((0.5,), (0.5,))
    ])
    return transform(t).unsqueeze(0)


def save_tensor_as_png(tensor, path):
    # tensor is (1,1,H,W) in [-1,1]
    img = (tensor.clamp(-1,1) + 1) / 2.0
    vutils.save_image(img, path)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--model', help='Path to checkpoint', default=None)
    parser.add_argument('--templates', default='templates')
    parser.add_argument('--out', default='generated')
    args = parser.parse_args()

    if not os.path.exists(args.templates):
        print('Templates directory not found:', args.templates)
        return
    os.makedirs(args.out, exist_ok=True)

    model_path = args.model or find_latest_checkpoint()
    if not model_path:
        print('No model checkpoint found in models/. Train first or provide --model')
        return

    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    G = UNetGenerator().to(device)
    ckpt = torch.load(model_path, map_location=device)
    G.load_state_dict(ckpt['G'])
    G.eval()

    for tfile in glob.glob(os.path.join(args.templates, '*.png')):
        name = os.path.splitext(os.path.basename(tfile))[0]
        x = load_image(tfile).to(device)
        with torch.no_grad():
            out = G(x)
        out_path = os.path.join(args.out, f'{name}.png')
        save_tensor_as_png(out.cpu(), out_path)
        print('Wrote', out_path)


if __name__ == '__main__':
    main()
