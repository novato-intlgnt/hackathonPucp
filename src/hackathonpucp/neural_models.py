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
    def __init__(self, length=3, channels=5, hidden=12):
        super().__init__()
        self.length, self.channels, self.hidden = length, channels, hidden
        self.gates = nn.Conv2d(channels + 2 + hidden, 4 * hidden, 3, padding=1)
        self.output = nn.Sequential(nn.Conv2d(hidden, 64, 3, padding=1), nn.GELU(),
                                    nn.Conv2d(64, 64, 3, padding=1), nn.GELU())

    def forward(self, x):
        cutoff = self.length * self.channels
        h = c = x.new_zeros((len(x), self.hidden, *x.shape[-2:]))
        for step in x[:, :cutoff].split(self.channels, dim=1):
            i, f, o, g = self.gates(torch.cat((step, x[:, cutoff:], h), dim=1)).chunk(4, dim=1)
            c_next = f.sigmoid() * c + i.sigmoid() * g.tanh()
            available = step[:, 4:5].bool()
            c = torch.where(available, c_next, c)
            h = torch.where(available, o.sigmoid() * c.tanh(), h)
        return self.output(h)


class TemporalModel(nn.Module):
    def __init__(self, starter, grid, dem, recurrent, context_channels=0):
        super().__init__()
        self.register_buffer("grid", grid, persistent=False)
        self.register_buffer("dem", dem, persistent=False)
        self.static = starter.static
        self.dec = starter.dec
        if context_channels:
            self.enc = starter.enc
            original = self.enc[0]
            expanded = nn.Conv2d(original.in_channels + context_channels, original.out_channels,
                                 3, padding=1, device=dem.device)
            with torch.no_grad():
                expanded.weight.zero_()
                expanded.weight[:, :original.in_channels].copy_(original.weight)
                expanded.bias.copy_(original.bias)
            self.enc[0] = expanded
        else:
            self.enc = TemporalEncoder() if recurrent else nn.Sequential(
                nn.Conv2d(17, 64, 3, padding=1), nn.GELU(), starter.enc[2], nn.GELU())

    def configure_encoder(self, recurrent, length, channels, hidden):
        if recurrent:
            self.enc = TemporalEncoder(length, channels, hidden).to(self.dem.device)
        else:
            self.enc[0] = nn.Conv2d(length * channels + 2, 64, 3, padding=1, device=self.dem.device)

    def forward(self, x, hour, context=None):
        batch, _, height, width, _ = x.shape
        lags = x.permute(0, 1, 4, 2, 3).flatten(1, 2)
        angle = 2 * torch.pi * hour / 24
        utc = torch.stack((angle.sin(), angle.cos()), 1)[..., None, None]
        inputs = (lags, utc.expand(-1, -1, height, width))
        if context is not None:
            inputs += (context.movedim(-1, 1),)
        features = self.enc(torch.cat(inputs, 1))
        projected = F.grid_sample(features, self.grid.expand(batch, -1, -1, -1),
                                  align_corners=True)
        return self.dec(torch.cat((projected, self.dem.expand(batch, -1, -1, -1),
                                   self.static.expand(batch, -1, -1, -1)), 1)).permute(0, 2, 3, 1)
