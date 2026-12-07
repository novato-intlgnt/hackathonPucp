"""Causal deep regional U-Net with per-pixel anomaly coefficients."""
import torch
from torch import nn
from torch.nn import functional as F

from hackathonpucp.ral import positions
from hackathonpucp.rfpl import RegionalBlock


class ReferenceUNet(nn.Module):
    linear = None  # The runner's RAL elimination diagnostic uses a different parameter layout.

    def __init__(self, grid, terrain_channels, settings):
        super().__init__()
        width = settings["width"]
        length = len(settings["lags"])
        fine, coarse = positions(grid, "wrf"), positions(grid, "gfs")
        self.register_buffer("projection", fine[None])
        self.register_buffer("fine_xy", fine.permute(2, 0, 1)[None])
        self.register_buffer("coarse_xy", coarse.permute(2, 0, 1)[None])
        self.embedding = nn.Parameter(torch.zeros(1, 8, *fine.shape[:2]))
        self.noise = settings["noise"]
        native_channels = 6 * length + 2
        self.regional = nn.Sequential(nn.Conv2d(native_channels, 64, 3, padding=1), nn.GELU(),
                                      nn.Conv2d(64, 64, 3, padding=1), nn.GELU(),
                                      nn.Conv2d(64, 64, 3, dilation=2, padding=2), nn.GELU(),
                                      nn.Conv2d(64, 16, 1))
        self.global_encoder = nn.Sequential(nn.Conv2d(native_channels, 64, 3, padding=1), nn.GELU(),
                                            nn.Conv2d(64, 64, 3, stride=2, padding=1), nn.GELU(),
                                            nn.Conv2d(64, 64, 3, padding=1), nn.GELU(),
                                            nn.AdaptiveAvgPool2d(1), nn.Flatten())
        self.context = nn.Sequential(nn.Linear(66, 128), nn.GELU(), nn.Linear(128, 128))
        c = 6 * length + terrain_channels + 2 + 2 + 4 + 16 + 8
        self.encoders = nn.ModuleList([RegionalBlock(c, width, 128),
                                       RegionalBlock(width, 2 * width, 128),
                                       RegionalBlock(2 * width, 4 * width, 128)])
        self.bottom = RegionalBlock(4 * width, 4 * width, 128)
        self.upsample = nn.ModuleList(nn.ConvTranspose2d(c, c, 2, stride=2)
                                      for c in (4 * width, 2 * width, width))
        self.decoders = nn.ModuleList([RegionalBlock(8 * width, 2 * width, 128),
                                       RegionalBlock(4 * width, width, 128),
                                       RegionalBlock(2 * width, width, 128)])
        self.heads = nn.ModuleList(nn.Sequential(nn.Conv2d(width, width, 3, padding=1),
                                                nn.GELU(), nn.Conv2d(width, 6, 1))
                                   for _ in range(2))
        self.linear_indices = tuple(settings["lags"].index(lag) for lag in settings["linear_lags"])
        self.coefficients = nn.Parameter(torch.zeros(3, len(self.linear_indices), 4, *fine.shape[:2]))
        for block in self.modules():
            if isinstance(block, RegionalBlock) and block.film is not None:
                nn.init.zeros_(block.film.weight)
                nn.init.zeros_(block.film.bias)
            if isinstance(block, nn.Dropout2d):
                block.p = settings["dropout"]

    def project(self, values):
        return F.grid_sample(values.float(), self.projection.expand(len(values), -1, -1, -1),
                             align_corners=True)

    def forward(self, batch, *, diagnostic=False):
        native = batch["x_native"]
        age = batch["age_hours"].float()
        if self.training:
            native = native + self.noise * torch.randn_like(native) * age.isfinite()[..., None, None, None]
        fine = self.project(native.flatten(1, 2))
        flags = torch.cat((batch["availability"].float(), age.nan_to_num(nan=-1)), dim=1)
        clock = batch["time_features"]
        n, _, h, w = fine.shape
        terrain = batch["terrain"].float()
        terrain = torch.cat((terrain[:, :1] / 1000, terrain[:, 1:]), dim=1)
        climate = batch["baseline"]
        climate = (climate - climate.new_tensor([50, 280, 0, 0])[None, :, None, None]) / (
            climate.new_tensor([25, 10, 5, 5])[None, :, None, None])
        coarse = torch.cat((native.flatten(1, 2), self.coarse_xy.expand(n, -1, -1, -1),
                            flags[..., None, None].expand(-1, -1, *native.shape[-2:])), dim=1)
        context = self.context(torch.cat((self.global_encoder(coarse), clock), dim=1))
        signals = torch.cat((flags, clock), dim=1)[..., None, None].expand(-1, -1, h, w)
        state = torch.cat((fine, terrain, climate, self.fine_xy.expand(n, -1, -1, -1), signals,
                           self.project(self.regional(coarse)), self.embedding.expand(n, -1, -1, -1)), dim=1)
        state = F.pad(state, (0, -w % 8, 0, -h % 8), mode="replicate")
        skips = []
        for block in self.encoders:
            state = block(state, context)
            skips.append(state)
            state = F.max_pool2d(state, 2)
        state = self.bottom(state, context)
        for up, block, skip in zip(self.upsample, self.decoders, reversed(skips), strict=True):
            state = block(torch.cat((up(state), skip), dim=1), context)
        anomaly = torch.cat([head(state)[..., :h, :w].unflatten(1, (3, 2)) for head in self.heads], dim=2)
        linear = fine.unflatten(1, (-1, 4))[:, self.linear_indices]
        anomaly = anomaly + torch.einsum("blcyx,tlcyx->btcyx", linear, self.coefficients)
        return (anomaly, 0, None) if diagnostic else anomaly
