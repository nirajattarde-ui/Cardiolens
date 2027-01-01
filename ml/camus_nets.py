import segmentation_models_pytorch as smp
import torch
from torch import nn

def block(a, b):
    return nn.Sequential(
        nn.Conv2d(a, b, 3, padding=1, bias=False), nn.BatchNorm2d(b), nn.ReLU(),
        nn.Conv2d(b, b, 3, padding=1, bias=False), nn.BatchNorm2d(b), nn.ReLU())

class UNet(nn.Module):
    def __init__(self, sizes=(32, 64, 128, 256, 512)):
        super().__init__()
        self.down = nn.ModuleList([block(a, b) for a, b in zip((3,) + sizes[:-1], sizes)])
        self.up = nn.ModuleList([nn.ConvTranspose2d(b, a, 2, 2) for a, b in zip(sizes[:-1], sizes[1:])])
        self.merge = nn.ModuleList([block(2 * a, a) for a in sizes[:-1]])
        self.out = nn.Conv2d(sizes[0], 4, 1)

    def forward(self, x):
        saved = []
        for i, layer in enumerate(self.down):
            x = layer(x if i == 0 else nn.functional.max_pool2d(x, 2))
            saved.append(x)
        for i in range(len(self.up) - 1, -1, -1):
            x = self.merge[i](torch.cat([saved[i], self.up[i](x)], dim=1))
        return self.out(x)

def build(name, pretrained=True):
    weights = "imagenet" if pretrained else None
    if name == "unet":
        return UNet()
    if name == "unet_resnet34":
        return smp.Unet("resnet34", encoder_weights=weights, classes=4)
    if name == "deeplab":
        return smp.DeepLabV3Plus("resnet34", encoder_weights=weights, classes=4)
    if name == "segformer":
        return smp.Segformer("mit_b2", encoder_weights=weights, classes=4)
    raise ValueError(name)