"""Capacity-matched experiments using the starter's geographic projection."""

import torch
from torch import nn
from torch.nn import functional as F


class DilatedResidual(nn.Sequential):
    def forward(self, x):
        return F.gelu(x + super().forward(x))


class UNetDecoder(nn.Module):
    def __init__(self):
        super().__init__()
        self.skip = nn.Sequential(nn.Conv2d(73, 32, 3, padding=1), nn.GELU())
        self.coarse = nn.Sequential(nn.Conv2d(32, 62, 3, padding=1), nn.GELU(),
                                    nn.Conv2d(62, 62, 3, padding=1), nn.GELU())
        self.finish = nn.Sequential(nn.Conv2d(94, 34, 3, padding=1), nn.GELU(),
                                    nn.Conv2d(34, 4, 1))

    def forward(self, x):
        height, width = x.shape[-2:]
        skip = self.skip(F.pad(x, (0, width % 2, 0, height % 2), mode="replicate"))
        coarse = self.coarse(F.avg_pool2d(skip, 2))
        up = F.interpolate(coarse, size=skip.shape[-2:], mode="bilinear", align_corners=False)
        return self.finish(torch.cat((skip, up), dim=1))[..., :height, :width]


class TemporalEncoder(nn.Module):
    def __init__(self):
        super().__init__()
        self.gates = nn.Conv2d(7 + 12, 4 * 12, 3, padding=1)
        self.output = nn.Sequential(nn.Conv2d(12, 64, 3, padding=1), nn.GELU(),
                                    nn.Conv2d(64, 64, 3, padding=1), nn.GELU())

    def forward(self, x):
        h = c = x.new_zeros((len(x), 12, *x.shape[-2:]))
        for step in x[:, :15].split(5, dim=1):
            i, f, o, g = self.gates(torch.cat((step, x[:, 15:], h), dim=1)).chunk(4, dim=1)
            c_next = f.sigmoid() * c + i.sigmoid() * g.tanh()
            available = step[:, 4:5].bool()
            c = torch.where(available, c_next, c)
            h = torch.where(available, o.sigmoid() * c.tanh(), h)
        return self.output(h)


class TemporalModel(nn.Module):
    def __init__(self, starter, grid, dem, recurrent):
        super().__init__()
        self.register_buffer("grid", grid, persistent=False)
        self.register_buffer("dem", dem, persistent=False)
        self.static = starter.static
        self.dec = starter.dec
        self.enc = TemporalEncoder() if recurrent else nn.Sequential(
            nn.Conv2d(17, 64, 3, padding=1), nn.GELU(), starter.enc[2], nn.GELU())

    def forward(self, x, hour):
        batch, _, height, width, _ = x.shape
        lags = x.permute(0, 1, 4, 2, 3).reshape(batch, 15, height, width)
        angle = 2 * torch.pi * hour / 24
        utc = torch.stack((angle.sin(), angle.cos()), 1)[..., None, None]
        features = self.enc(torch.cat((lags, utc.expand(-1, -1, height, width)), 1))
        projected = F.grid_sample(features, self.grid.expand(batch, -1, -1, -1),
                                  align_corners=True)
        return self.dec(torch.cat((projected, self.dem.expand(batch, -1, -1, -1),
                                   self.static.expand(batch, -1, -1, -1)), 1)).permute(0, 2, 3, 1)
