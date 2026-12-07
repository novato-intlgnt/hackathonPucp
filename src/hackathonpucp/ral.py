"""Regional-local residual prediction on the official GFS and WRF grids."""
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F

from hackathonpucp.rfpl import RegionalBlock


def positions(grid, domain):
    axes = []
    for name in ("lats", "lons"):
        native = np.asarray(grid[f"gfs_{name}"], dtype=np.float64)
        points = np.asarray(grid[f"{domain}_{name}"], dtype=np.float64)
        indices = np.arange(len(native))
        if native[0] > native[-1]:
            native, indices = native[::-1], indices[::-1]
        if np.any((points < native[0]) | (points > native[-1])):
            raise ValueError("WRF coordinates must lie inside GFS")
        axes.append(torch.tensor(2 * np.interp(points, native, indices) / (len(native) - 1) - 1,
                                 dtype=torch.float32))
    y, x = torch.meshgrid(*axes, indexing="ij")
    return torch.stack((x, y), dim=-1)


class RALNet(nn.Module):
    def __init__(self, grid, terrain_channels, settings, x_std, residual_scaling):
        super().__init__()
        length = len(settings["lags"])
        self.horizons = tuple(settings["horizons"])
        width = settings["width"]
        film = settings["film"]
        embedding = settings["embedding"]
        mode = settings["attention"]
        regional = settings["regional"]
        if mode not in ("none", "cross", "mlp") or (mode == "cross" and not regional):
            raise ValueError("Invalid regional attention configuration")
        fine = positions(grid, "wrf")
        native = positions(grid, "gfs")
        self.register_buffer("sampling_grid", fine[None])
        self.register_buffer("native_position", native)
        shape = fine.shape[:2]
        self.embedding = nn.Parameter(torch.zeros(1, embedding, *shape)) if embedding else None
        self.regional = RegionalBlock(6 * length + 2, 16, False) if regional else None
        self.context = nn.Linear((16 if regional else 4 * length) + 2, 16) if film else None

        channels = 4 * width
        self.encoder = RegionalBlock(6 * length + terrain_channels + 4 + embedding + 16 * regional,
                                     width, film)
        self.middle = RegionalBlock(width, 2 * width, film)
        self.bottleneck = RegionalBlock(2 * width, channels, film)
        self.up_middle = RegionalBlock(6 * width, 2 * width, film)
        self.decoder = RegionalBlock(3 * width, width, film)
        self.attention = self.token_mlp = None
        if mode != "none":
            self.post_norm = nn.LayerNorm(channels)
        if mode == "cross":
            self.query_position = nn.Linear(2, channels, bias=False)
            self.key_position = nn.Linear(2, 16, bias=False)
            self.attention = nn.MultiheadAttention(channels, 4, kdim=16, vdim=16, batch_first=True)
        if mode == "mlp":
            hidden = (2 * channels ** 2 + 37 * channels + 32) // (2 * channels + 1)
            self.token_mlp = nn.Sequential(nn.Linear(channels, hidden), nn.SiLU(),
                                           nn.Linear(hidden, channels))

        for block in self.modules():
            if isinstance(block, RegionalBlock) and block.film is not None:
                nn.init.zeros_(block.film.weight)
                nn.init.zeros_(block.film.bias)
            if isinstance(block, nn.Dropout2d):
                block.p = settings["dropout"]

        self.heads = nn.ModuleList()
        self.group_sizes = (2, 2) if settings["specialized"] else (4,)
        for size in self.group_sizes:
            last = nn.Conv2d(width, size * len(self.horizons), 1)
            nn.init.zeros_(last.weight)
            nn.init.zeros_(last.bias)
            self.heads.append(nn.Sequential(RegionalBlock(width, width, False), last))
        self.linear = None
        if settings["linear"] != "off":
            coeff = torch.zeros(len(self.horizons), length, 4, *shape)
            if settings["linear"] in ("interpolation", "anchored"):
                if settings["formulation"] != "B":
                    raise ValueError("Interpolation initialization requires formulation B")
                ratio = torch.tensor(x_std / residual_scaling.std)
                for index, horizon in enumerate(self.horizons):
                    if horizon in settings["lags"]:
                        coeff[index, settings["lags"].index(horizon)] = ratio[:, None, None]
            offset = -residual_scaling.mean / residual_scaling.std
            intercept = torch.tensor(offset)[None, :, None, None].repeat(len(self.horizons), 1, 1, 1)
            if settings["linear"] == "anchored":
                self.register_buffer("linear_anchor", coeff, persistent=False)
                self.register_buffer("intercept_anchor", intercept, persistent=False)
                coeff, intercept = torch.zeros_like(coeff), torch.zeros_like(intercept)
            self.linear = nn.Parameter(coeff)
            self.intercept = nn.Parameter(intercept)

    def project(self, values):
        return F.grid_sample(values, self.sampling_grid.expand(len(values), -1, -1, -1),
                             align_corners=True)

    def forward(self, batch, *, diagnostic=False):
        native = batch["x_native"].flatten(1, 2)
        flags = torch.cat((batch["availability"].float(),
                           torch.nan_to_num(batch["age_hours"].float(), nan=-1)), dim=1)
        clock = batch["time_features"]
        coarse = self.native_position.permute(2, 0, 1)[None].expand(len(native), -1, -1, -1)
        fine_pos = self.sampling_grid.permute(0, 3, 1, 2).expand(len(native), -1, -1, -1)
        fine = self.project(native)
        shape = fine.shape[-2:]
        signals = torch.cat((flags, clock), dim=1)[..., None, None].expand(-1, -1, *shape)
        terrain = batch["terrain"].float()
        terrain = torch.cat((terrain[:, :1] / 1000, terrain[:, 1:]), dim=1)
        inputs = [fine, terrain, fine_pos, signals]
        if self.embedding is not None:
            inputs.append(self.embedding.expand(len(native), -1, -1, -1))
        regional = None
        if self.regional is not None:
            flags_map = flags[..., None, None].expand(-1, -1, *native.shape[-2:])
            regional = self.regional(torch.cat((native, flags_map, coarse), dim=1), None)
            inputs.append(self.project(regional))
        context = None
        if self.context is not None:
            source = native if regional is None else regional
            context = self.context(torch.cat((source.mean((2, 3)), clock), dim=1))
        high = self.encoder(torch.cat(inputs, dim=1), context)
        middle = self.middle(F.avg_pool2d(high, 2, ceil_mode=True), context)
        low = self.bottleneck(F.avg_pool2d(middle, 2, ceil_mode=True), context)
        weights = None
        if self.attention is not None or self.token_mlp is not None:
            tokens = low.flatten(2).transpose(1, 2)
            if self.attention is not None:
                quarter = F.avg_pool2d(F.avg_pool2d(fine_pos, 2, ceil_mode=True), 2, ceil_mode=True)
                query = tokens + self.query_position(quarter.flatten(2).transpose(1, 2))
                values = regional.flatten(2).transpose(1, 2)
                keys = values + self.key_position(self.native_position.reshape(-1, 2))
                delta, weights = self.attention(query, keys, values, need_weights=diagnostic)
            else:
                delta = self.token_mlp(tokens)
            low = self.post_norm(tokens + delta).transpose(1, 2).reshape_as(low)
        up = F.interpolate(low, size=middle.shape[-2:], mode="bilinear", align_corners=False)
        up = self.up_middle(torch.cat((up, middle), dim=1), context)
        up = F.interpolate(up, size=shape, mode="bilinear", align_corners=False)
        decoded = self.decoder(torch.cat((up, high), dim=1), context)
        result = torch.cat([last(block(decoded, None)).unflatten(1, (len(self.horizons), size))
                            for (block, last), size in zip(self.heads, self.group_sizes)], dim=2)
        effect = 0
        if self.linear is not None:
            coeff = self.linear + self.linear_anchor if hasattr(self, "linear_anchor") else self.linear
            intercept = (self.intercept + self.intercept_anchor
                         if hasattr(self, "intercept_anchor") else self.intercept)
            effect = (fine.unflatten(1, (-1, 4))[:, None] * coeff).sum(2) + intercept
        return (result + effect, effect, weights) if diagnostic else result + effect
