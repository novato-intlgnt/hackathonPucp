"""Causal regional FiLM pilot consuming the common pipeline's Samples."""
import torch
from torch import nn
from torch.nn import functional as F


class RegionalBlock(nn.Module):
    def __init__(self, inputs, width, film):
        super().__init__()
        self.conv = nn.Sequential(nn.Conv2d(inputs, width, 3, padding=1),
                                  nn.GroupNorm(4, width), nn.SiLU(),
                                  nn.Dropout2d(.05), nn.Conv2d(width, width, 3, padding=1),
                                  nn.GroupNorm(4, width))
        self.skip = nn.Conv2d(inputs, width, 1) if inputs != width else nn.Identity()
        self.film = nn.Linear(film if type(film) is int else 16, 2 * width) if film else None

    def forward(self, x, context):
        h = self.conv(x)
        if self.film is not None:
            scale, shift = self.film(context).chunk(2, dim=1)
            h = h * (1 + scale[..., None, None]) + shift[..., None, None]
        return F.silu(h + self.skip(x))


class RFPLNet(nn.Module):
    def __init__(self, grid, terrain_channels, *, length=3, width=8, mode="integrated"):
        super().__init__()
        if mode not in ("integrated", "unet", "unet_linear", "linear"):
            raise ValueError("Unknown RFPL-Net mode")
        self.mode = mode
        shape = len(grid["wrf_lats"]), len(grid["wrf_lons"])
        lat = torch.as_tensor(grid["wrf_lats"], dtype=torch.float32)
        lon = torch.as_tensor(grid["wrf_lons"], dtype=torch.float32)
        gy, gx = grid["gfs_lats"], grid["gfs_lons"]
        y, x = torch.meshgrid(2 * (lat - gy[0]) / (gy[-1] - gy[0]) - 1,
                              2 * (lon - gx[0]) / (gx[-1] - gx[0]) - 1, indexing="ij")
        self.register_buffer("sampling_grid", torch.stack((x, y), -1)[None])
        if mode != "unet":
            self.linear = nn.Parameter(torch.zeros(length, 4, *shape))
        if mode != "linear":
            self.embedding = nn.Parameter(torch.zeros(1, 8, *shape))
            integrated = mode == "integrated"
            self.regional = nn.Sequential(nn.Conv2d(6 * length, 16, 3, padding=1), nn.SiLU(),
                                          nn.Conv2d(16, 16, 3, dilation=2, padding=2), nn.SiLU())
            self.context = nn.Linear(18, 16) if integrated else None
            self.encoder = RegionalBlock(6 * length + terrain_channels + 26, width, integrated)
            self.bottleneck = RegionalBlock(width, 2 * width, integrated)
            self.decoder = RegionalBlock(3 * width, width, integrated)
            self.thermo = nn.Sequential(nn.Conv2d(width, width, 3, padding=1),
                                        nn.SiLU(), nn.Conv2d(width, 2, 1))
            self.wind = nn.Sequential(nn.Conv2d(width, width, 3, padding=1),
                                      nn.SiLU(), nn.Conv2d(width, 2, 1))

    def project(self, x):
        return F.grid_sample(x, self.sampling_grid.expand(len(x), -1, -1, -1),
                             align_corners=True, padding_mode="border")

    def forward(self, batch):
        native = batch["x_native"]
        b, length, _, h, w = native.shape
        fine = self.project(native.flatten(1, 2))
        linear = 0
        if self.mode != "unet":
            linear = (fine.unflatten(1, (length, 4)) * self.linear).sum(1)
        if self.mode == "linear":
            return linear
        flags = torch.cat((batch["availability"].float(),
                           torch.nan_to_num(batch["age_hours"].float(), nan=-1)), 1)
        hour = batch["time_features"]
        r = self.regional(torch.cat((native.flatten(1, 2),
                                    flags[..., None, None].expand(-1, -1, h, w)), 1))
        context = self.context(torch.cat((r.mean((2, 3)), hour), 1)) if self.context else None
        shape = fine.shape[-2:]
        signals = torch.cat((flags, hour), 1)[..., None, None].expand(-1, -1, *shape)
        skip = self.encoder(torch.cat((fine, batch["terrain"], signals,
                                      self.embedding.expand(b, -1, -1, -1), self.project(r)), 1),
                            context)
        low = self.bottleneck(F.avg_pool2d(skip, 2), context)
        high = F.interpolate(low, size=shape, mode="bilinear", align_corners=False)
        d = self.decoder(torch.cat((high, skip), 1), context)
        return torch.cat((self.thermo(d), self.wind(d)), 1) + linear


class RegionalUNet(RFPLNet):
    """Width-32 ablations with shared WRF inputs and optional native GFS features."""

    def __init__(self, grid, terrain_channels, variant, width=32):
        nn.Module.__init__(self)
        if variant not in {"R10", "R11", "R12", "R13", "R14", "R15", "R14-control"}:
            raise ValueError(f"Unknown regional variant: {variant}")
        lat, lon = (
            [2 * (torch.as_tensor(grid[f"{domain}_{axis}"], dtype=torch.float32) -
                  grid[f"gfs_{axis}"][0]) /
             (grid[f"gfs_{axis}"][-1] - grid[f"gfs_{axis}"][0]) - 1
             for axis in ("lats", "lons")]
            for domain in ("wrf", "gfs")
        )
        fine_y, fine_x = torch.meshgrid(*lat, indexing="ij")
        coarse_y, coarse_x = torch.meshgrid(*lon, indexing="ij")
        fine = torch.stack((fine_x, fine_y), -1)
        self.register_buffer("sampling_grid", fine[None])
        self.register_buffer("native_position", torch.stack((coarse_x, coarse_y), -1).reshape(-1, 2))
        shape = fine.shape[:2]
        regional = variant not in {"R10", "R11"}
        film = variant in {"R13", "R15"}
        self.embedding = nn.Parameter(torch.zeros(1, 8, *shape))
        self.encoder = RegionalBlock(28 + terrain_channels + 16 * regional, width, film)
        self.middle = RegionalBlock(width, 2 * width, film)
        self.bottleneck = RegionalBlock(2 * width, 4 * width, film)
        self.up_middle = RegionalBlock(6 * width, 2 * width, film)
        self.decoder = RegionalBlock(3 * width, width, film)
        self.head = nn.Conv2d(width, 4, 1)
        self.linear = None if variant == "R10" else nn.Parameter(torch.zeros(3, 4, *shape))
        self.regional = nn.Sequential(nn.Conv2d(18, 16, 3, padding=1), nn.SiLU(),
                                      nn.Conv2d(16, 16, 3, dilation=2, padding=2),
                                      nn.SiLU()) if regional else None
        self.context = nn.Linear(18, 16) if film else None
        channels = 4 * width
        self.attention = None
        self.capacity_control = None
        if variant in {"R14", "R15", "R14-control"}:
            self.post_norm = nn.LayerNorm(channels)
        if variant in {"R14", "R15"}:
            self.query_position = nn.Linear(2, channels, bias=False)
            self.key_position = nn.Linear(2, 16, bias=False)
            self.attention = nn.MultiheadAttention(channels, 4, kdim=16, vdim=16, batch_first=True)
        if variant == "R14-control":
            self.capacity_control = nn.Sequential(nn.Linear(channels, 145), nn.SiLU(),
                                                  nn.Linear(145, channels))

    def forward(self, batch, *, diagnostic=False):
        native = batch["x_native"].flatten(1, 2)
        b, _, h, w = native.shape
        fine = self.project(native)
        shape = fine.shape[-2:]
        flags = torch.cat((batch["availability"].float(),
                           torch.nan_to_num(batch["age_hours"].float(), nan=-1)), 1)
        hour = batch["time_features"]
        signals = torch.cat((flags, hour), 1)[..., None, None].expand(-1, -1, *shape)
        inputs = [fine, batch["terrain"], signals, self.embedding.expand(b, -1, -1, -1)]
        context = None
        if self.regional is not None:
            regional = self.regional(torch.cat((native, flags[..., None, None].expand(-1, -1, h, w)), 1))
            inputs.append(self.project(regional))
            if self.context is not None:
                context = self.context(torch.cat((regional.mean((2, 3)), hour), 1))
        skip = self.encoder(torch.cat(inputs, 1), context)
        middle = self.middle(F.avg_pool2d(skip, 2, ceil_mode=True), context)
        low = self.bottleneck(F.avg_pool2d(middle, 2, ceil_mode=True), context)
        weights = None
        if self.attention is not None or self.capacity_control is not None:
            tokens = low.flatten(2).transpose(1, 2)
            if self.attention is not None:
                pos = self.sampling_grid.permute(0, 3, 1, 2)
                for _ in range(2):
                    pos = F.avg_pool2d(pos, 2, ceil_mode=True)
                queries = tokens + self.query_position(pos.flatten(2).transpose(1, 2))
                values = regional.flatten(2).transpose(1, 2)
                keys = values + self.key_position(self.native_position)
                delta, weights = self.attention(queries, keys, values, need_weights=diagnostic)
            else:
                delta = self.capacity_control(tokens)
            low = self.post_norm(tokens + delta).transpose(1, 2).reshape_as(low)
        high = F.interpolate(low, size=middle.shape[-2:], mode="bilinear", align_corners=False)
        high = self.up_middle(torch.cat((high, middle), 1), context)
        high = F.interpolate(high, size=shape, mode="bilinear", align_corners=False)
        result = self.head(self.decoder(torch.cat((high, skip), 1), context))
        effect = 0 if self.linear is None else (fine.unflatten(1, (3, 4)) * self.linear).sum(1)
        return (result + effect, effect, weights) if diagnostic else result + effect
