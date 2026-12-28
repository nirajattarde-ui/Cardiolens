import torch.nn as nn
import torch
def conv(i, o, k, s=1):
    return nn.Sequential(nn.Conv1d(i, o, k, s, k // 2, bias=False),
                         nn.BatchNorm1d(o), nn.ReLU())

def head(c):
    return nn.Sequential(nn.AdaptiveAvgPool1d(1), nn.Flatten(),
                         nn.Dropout(0.3), nn.Linear(c, 5))

def cnn():
    return nn.Sequential(conv(12, 64, 15, 2), nn.MaxPool1d(2),
                         conv(64, 128, 11), nn.MaxPool1d(2),
                         conv(128, 256, 7), nn.MaxPool1d(2),
                         conv(256, 256, 5), head(256))

class Block(nn.Module):
    def __init__(self, i, o, s):
        super().__init__()
        self.body = nn.Sequential(conv(i, o, 7, s), nn.Conv1d(o, o, 7, 1, 3, bias=False),
                                  nn.BatchNorm1d(o))
        self.skip = nn.Identity() if i == o and s == 1 else nn.Sequential(
            nn.Conv1d(i, o, 1, s, bias=False), nn.BatchNorm1d(o))
        self.act = nn.ReLU()

    def forward(self, x):
        return self.act(self.body(x) + self.skip(x))

def resnet():
    return nn.Sequential(conv(12, 64, 15, 2),
                         Block(64, 64, 1), Block(64, 64, 1),
                         Block(64, 128, 2), Block(128, 128, 1),
                         Block(128, 256, 2), Block(256, 256, 1),
                         head(256))

class CNNTransformer(nn.Module):
    def __init__(self):
        super().__init__()
        self.stem = nn.Sequential(conv(12, 64, 15, 2), nn.MaxPool1d(2),
                                  conv(64, 128, 7), nn.MaxPool1d(2),
                                  conv(128, 128, 5), nn.MaxPool1d(2))
        self.pos = nn.Parameter(torch.randn(1, 62, 128) * 0.02)
        layer = nn.TransformerEncoderLayer(128, 4, 256, 0.2,
                                           batch_first=True, norm_first=True)
        self.encoder = nn.TransformerEncoder(layer, 2)
        self.out = nn.Sequential(nn.Dropout(0.3), nn.Linear(128, 5))

    def forward(self, x):
        x = self.stem(x).transpose(1, 2) + self.pos
        return self.out(self.encoder(x).mean(1))

def cnn_transformer():
    return CNNTransformer()