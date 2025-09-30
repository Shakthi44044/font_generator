"""
Simple Pix2Pix-style training scaffold using PyTorch.
- Uses a U-Net generator and PatchGAN discriminator.
- Saves model checkpoints to `models/`.

This is a scaffold intended to run locally (GPU recommended).
"""
import os
import torch
from torch import nn
from torch.utils.data import DataLoader
import torchvision.utils as vutils

from dataset import PairedGlyphDataset


# Simple U-Net generator (small)
class UNetGenerator(nn.Module):
    def __init__(self, in_channels=1, out_channels=1, features=64):
        super().__init__()
        self.down1 = nn.Sequential(nn.Conv2d(in_channels, features, 4, 2, 1), nn.LeakyReLU(0.2))
        self.down2 = nn.Sequential(nn.Conv2d(features, features*2, 4, 2, 1), nn.BatchNorm2d(features*2), nn.LeakyReLU(0.2))
        self.down3 = nn.Sequential(nn.Conv2d(features*2, features*4, 4, 2, 1), nn.BatchNorm2d(features*4), nn.LeakyReLU(0.2))
        self.mid = nn.Sequential(nn.Conv2d(features*4, features*4, 3, 1, 1), nn.ReLU())
        self.up3 = nn.Sequential(nn.ConvTranspose2d(features*4, features*2, 4, 2, 1), nn.BatchNorm2d(features*2), nn.ReLU())
        self.up2 = nn.Sequential(nn.ConvTranspose2d(features*2, features, 4, 2, 1), nn.BatchNorm2d(features), nn.ReLU())
        self.up1 = nn.Sequential(nn.ConvTranspose2d(features, out_channels, 4, 2, 1), nn.Tanh())

    def forward(self, x):
        d1 = self.down1(x)
        d2 = self.down2(d1)
        d3 = self.down3(d2)
        m = self.mid(d3)
        u3 = self.up3(m)
        u2 = self.up2(u3 + d2)
        u1 = self.up1(u2 + d1)
        return u1


# PatchGAN discriminator (small)
class PatchDiscriminator(nn.Module):
    def __init__(self, in_channels=2, features=64):
        super().__init__()
        self.net = nn.Sequential(
            nn.Conv2d(in_channels, features, 4, 2, 1), nn.LeakyReLU(0.2),
            nn.Conv2d(features, features*2, 4, 2, 1), nn.BatchNorm2d(features*2), nn.LeakyReLU(0.2),
            nn.Conv2d(features*2, 1, 4, 1, 1)
        )
    def forward(self, x):
        return self.net(x)


def train(data_dir_templates='templates', data_dir_hand='handwritten', epochs=5, batch_size=8, lr=2e-4):
    os.makedirs('models', exist_ok=True)
    # ensure data directories exist and provide guidance
    if not os.path.exists(data_dir_templates):
        os.makedirs(data_dir_templates, exist_ok=True)
        print(f"Created templates directory: {data_dir_templates}.\nPlease add template PNGs (e.g., A.png) and rerun.")
    if not os.path.exists(data_dir_hand):
        os.makedirs(data_dir_hand, exist_ok=True)
        print(f"Created handwritten directory: {data_dir_hand}.\nPlease add your handwritten PNGs with matching filenames (e.g., A.png) and rerun.")
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    ds = PairedGlyphDataset(data_dir_templates, data_dir_hand)
    if len(ds) == 0:
        print(f"No paired images found in '{data_dir_templates}' and '{data_dir_hand}'.")
        print("Make sure both folders contain matching PNG filenames (e.g., A.png in both). Exiting.")
        return
    dl = DataLoader(ds, batch_size=batch_size, shuffle=True)

    G = UNetGenerator().to(device)
    D = PatchDiscriminator().to(device)

    optG = torch.optim.Adam(G.parameters(), lr=lr, betas=(0.5, 0.999))
    optD = torch.optim.Adam(D.parameters(), lr=lr, betas=(0.5, 0.999))

    criterion = nn.BCEWithLogitsLoss()
    l1 = nn.L1Loss()

    for epoch in range(epochs):
        for i, (t, h) in enumerate(dl):
            t = t.to(device)
            h = h.to(device)
            # train D
            D.zero_grad()
            real_in = torch.cat([t, h], dim=1)
            real_pred = D(real_in)
            real_loss = criterion(real_pred, torch.ones_like(real_pred))

            fake = G(t)
            fake_in = torch.cat([t, fake.detach()], dim=1)
            fake_pred = D(fake_in)
            fake_loss = criterion(fake_pred, torch.zeros_like(fake_pred))

            d_loss = (real_loss + fake_loss) * 0.5
            d_loss.backward()
            optD.step()

            # train G
            G.zero_grad()
            fake_in2 = torch.cat([t, fake], dim=1)
            pred = D(fake_in2)
            adv_loss = criterion(pred, torch.ones_like(pred))
            rec_loss = l1(fake, h) * 100
            g_loss = adv_loss + rec_loss
            g_loss.backward()
            optG.step()

            if i % 10 == 0:
                print(f"Epoch {epoch} [{i}/{len(dl)}] D_loss={d_loss.item():.4f} G_loss={g_loss.item():.4f}")

        # checkpoint
        torch.save({'G': G.state_dict(), 'D': D.state_dict()}, f'models/checkpoint_epoch_{epoch}.pth')
        # save sample
        with torch.no_grad():
            sample = G(t[:4].to(device))
            vutils.save_image(sample, f'models/sample_epoch_{epoch}.png', normalize=True)

    print('Training finished')


if __name__ == '__main__':
    train()
