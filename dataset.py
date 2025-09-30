"""
Paired dataset loader for template->handwriting images.
Expects a directory with paired images named like 'A_template.png' and 'A_hand.png' or two folders 'templates/' and 'handwritten/'.
"""
import os
from PIL import Image
from torch.utils.data import Dataset
import torchvision.transforms as T


class PairedGlyphDataset(Dataset):
    def __init__(self, templates_dir, handwritten_dir, transform=None):
        self.templates_dir = templates_dir
        self.hand_dir = handwritten_dir
        self.transform = transform or T.Compose([
            T.Resize((128,128)),
            T.ToTensor(),
            T.Normalize((0.5,), (0.5,))
        ])
        # find common basenames
        t_files = {os.path.splitext(f)[0]: os.path.join(templates_dir, f) for f in os.listdir(templates_dir) if f.lower().endswith('.png')}
        h_files = {os.path.splitext(f)[0]: os.path.join(handwritten_dir, f) for f in os.listdir(handwritten_dir) if f.lower().endswith('.png')}
        self.keys = sorted(list(set(t_files.keys()) & set(h_files.keys())))
        self.t_files = t_files
        self.h_files = h_files

    def __len__(self):
        return len(self.keys)

    def __getitem__(self, idx):
        k = self.keys[idx]
        t_path = self.t_files[k]
        h_path = self.h_files[k]
        t = Image.open(t_path).convert('L')
        h = Image.open(h_path).convert('L')
        t = self.transform(t)
        h = self.transform(h)
        # concat channels to create 3-channel images if needed
        return t, h
