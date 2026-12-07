"""Profile resident SK02/Z06 and frozen RAL mixtures, one development query at a time."""
import argparse
from pathlib import Path
from time import perf_counter

import numpy as np
import torch
from torch import nn

import phase08b_production_v2 as uv8
from phase08b import features, ridge_weights
from phase08b_session12 import corners, fit_local_ridge, predict_local_ridge
from phase08b_session13 import midnight
from phase08b_session7 import load_fit
from phase08c import load_bundle
from phase08c_mix_profile import predict as predict_ral


def factor(x, alpha, kernel=False):
    gram = x @ x.T
    norm = x.square().sum(1)
    if kernel:
        gram = torch.exp(-(norm[:, None] + norm - 2 * gram).clamp_min(0) / x.shape[1])
    gram.diagonal().add_(alpha * len(x))
    return torch.linalg.cholesky(gram)


def row_weights(train, row, chol, kernel=False):
    cross = row @ train.T
    if kernel:
        cross = torch.exp(-(row.square().sum(1)[:, None] + train.square().sum(1)
                            - 2 * cross).clamp_min(0) / train.shape[1])
    return torch.cholesky_solve(cross.T.contiguous(), chol).T


def single_input(x, dates, lags, scale):
    window = uv8.p.windows(dates, length=len(lags), policy="exact")
    values = window.values(scale.normalize(x))[-1].reshape(-1)
    angle = uv8.p.utc_hour(dates[-1:])[0] * (np.pi / 12)
    return torch.from_numpy(np.r_[values, window.availability[-1], np.sin(angle),
                                 np.cos(angle)].astype(np.float32)[None])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--omit-e04", action="store_true", help="Time M03 with E04 omitted and SK02 weights renormalized")
    args = parser.parse_args()
    if args.out.exists():
        raise FileExistsError(args.out)
    uv8.settings("cpu")
    runs = uv8.ROOT / ".local-runs"
    data = uv8.ROOT / "data"
    cfg = uv8.read(uv8.CONFIG)
    uv8.check_weights(cfg)
    previous = uv8.previous
    stat = uv8.read(previous.CONFIG)["statistics"]
    folders = uv8.resolve_b(runs / "phase08b-production/bundles", runs / "phase08/full", cfg)
    x, y, dates, grid = load_fit(data, True)
    for name in ("train.npz", "static.npz"):
        assert uv8.hashes(data, [name])[name] == cfg["input_sha256"][name]
    sk02_folder = runs / "phase08b-production-sk02"
    sk02_path = sk02_folder / "sk02.npz"
    assert uv8.hashes(sk02_folder, [sk02_path.name])[sk02_path.name] == uv8.read(
        sk02_folder / "validation.json")["bundle_sha256"]

    def arrays(path):
        with np.load(path, allow_pickle=False) as saved:
            return dict(saved)

    tick = perf_counter()
    sk02 = arrays(sk02_path)
    statistics = arrays(folders["statistical"] / "statistics.npz")
    np.testing.assert_array_equal(sk02["dates"], dates)
    np.testing.assert_array_equal(statistics["dates"], dates)
    lags = stat["lags_hours"]
    scaler = uv8.p.Scaling.fit(x)
    xf = features(x, dates, np.ones(len(x), dtype=bool), lags)
    mean = xf.mean(0)
    linear = factor(xf - mean, stat["ridge_alpha_per_row"])
    kernel = factor(xf, stat["kernel_alpha_per_row"], kernel=True)
    select_zero = uv8.p.utc_hour(dates) == 0
    zeros = fit_local_ridge(corners(x[select_zero], grid), y[select_zero], 1)
    ridge_coefficients = torch.from_numpy(statistics["coefficients"])
    basis = torch.from_numpy(statistics["basis"])
    kernel_target = torch.from_numpy(sk02["target"])
    nets = {name: (*uv8.cnn.load_bundle(folders[name], "cpu"), slice(None)) for name in uv8.NETS}
    for name in uv8.WIND:
        folder = runs / "phase08b-production-v2/bundles" / name
        policy = cfg["specialist"][name]
        assert uv8.read(folder / "config.json") == policy
        assert uv8.read(folder / "training.json")["bundle_sha256"] == uv8.hashes(
            folder, (*uv8.CHECKPOINT, "epochs.jsonl"))
        prep = arrays(folder / "processing.npz")
        model = uv8.cnn.network(prep, "cpu", architecture=policy["architecture"])
        model.dec[-1] = nn.Conv2d(64, 2, 1)
        model.load_state_dict(torch.load(folder / "weights.pt", map_location="cpu", weights_only=True))
        nets[name] = (model.eval(), prep, policy, slice(2, 4))
    setup_seconds = perf_counter() - tick

    def ensemble(raw, times, omit_e04=False):
        hours = uv8.p.utc_hour(times[-1:])
        row = single_input(raw, times, lags, scaler)
        ridge = row_weights(xf - mean, row - mean, linear)
        field = ((ridge @ ridge_coefficients) @ basis.T).numpy().reshape(1, *y.shape[1:])
        base = uv8.cnn.fields(raw[-1:], times[-1:], statistics, {"baseline": "anomaly"})
        members = {"ridge_eof": base + (field * statistics["eof_scale"] + statistics["eof_mean"])}
        weights = row_weights(xf, row, kernel, kernel=True)
        field = (weights @ kernel_target).numpy().reshape(1, *y.shape[1:])
        base = uv8.cnn.fields(raw[-1:], times[-1:], sk02, {"baseline": "anomaly"})
        members["kernel_residual"] = base + (field + sk02["mean"])
        for name, (model, prep, policy, channels) in nets.items():
            if omit_e04 and name == "E04":
                continue
            window = uv8.cnn.prepare(raw, times, prep, policy)[-1:]
            base = uv8.cnn.fields(raw[-1:], times[-1:], prep, policy)[..., channels]
            members[name] = uv8.cnn.predict(model, window, hours, base, prep, "cpu", batch=1)
        weights = cfg["weights"]["UV8_UTC"].get(str(hours[0] // 6), cfg["weights"]["UV8"])
        if omit_e04:
            weights = np.asarray([np.pad(v, (0, len(uv8.MEMBERS) - len(v))) for v in weights])
            index = uv8.MEMBERS.index("E04")
            remaining = 1 - weights[:, index:index+1]
            assert np.all(remaining > 1e-7)
            weights[:, index] = 0
            weights /= remaining
            # mix expects an E04-shaped entry even when its contribution is zero.
            members["E04"] = np.zeros_like(members["ridge_eof"])
        return uv8.mix(members, weights, np.ones(1, dtype=bool))[0][0]

    weights_by_mix = {"M00": (0., 0.), "M01": (.25, 0.), "M02": (0., .25), "M03": (.125, .125)}
    if args.omit_e04:
        weights_by_mix = {"M03": (.125, .125), "M03-without-E04": (.125, .125)}
    output = {}
    indices = uv8.p.hourly_index(dates)
    hours = uv8.p.utc_hour(dates)
    for fold in ("F2", "F3"):
        _, outer = uv8.p.fold_masks(dates, fold)
        ral = [load_bundle(runs / f"phase08c-{name}-{fold}-cpu-s0") for name in ("C02", "C03")]
        groups = [np.flatnonzero(outer & (hours == 0)),
                  np.flatnonzero(outer & (hours % 3 == 0) & (hours != 0))]
        results = {}
        parity_max = None
        for midnight_only, group in zip((True, False), groups):
            rows = group[np.linspace(0, len(group)-1, 24, dtype=int)]
            choices = ["M00"] if midnight_only else list(weights_by_mix)
            timings = {name: [] for name in choices}
            for rep in range(5):
                for i in rows:
                    first = np.searchsorted(indices, indices[i] - max(2, lags[0]))
                    raw, times = x[first:i+1], dates[first:i+1]
                    for name in choices:
                        tick = perf_counter()
                        if midnight_only:
                            field = predict_local_ridge(corners(raw[-1:], grid), zeros)[0]
                        else:
                            field = ensemble(raw, times, omit_e04=name == "M03-without-E04")
                            if name != "M00":
                                field *= .75
                                for weight, bundle in zip(weights_by_mix[name], ral):
                                    if weight:
                                        value = predict_ral(bundle, raw, times)
                                        value[..., 0] = value[..., 0].clip(0, 100)
                                        field += weight * value
                        field[..., 0] = field[..., 0].clip(0, 100)
                        if rep:
                            timings[name].append((perf_counter() - tick) * 1000)
                        assert np.isfinite(field).all()
                    if rep == 0 and i == rows[0]:
                        if midnight_only:
                            expected = midnight(x, y, grid, select_zero, raw[-1:])
                            np.testing.assert_array_equal(field, expected[0])
                        else:
                            row = single_input(raw, times, lags, scaler)
                            expected = ridge_weights(xf, row, stat["kernel_alpha_per_row"], kernel=True)
                            np.testing.assert_allclose(row_weights(xf, row, kernel, True), expected,
                                                       atol=1e-7, rtol=0)
                            query = dict(X=raw, times=np.array(["2025" + value[4:] for value in times]))
                            train = dict(X=x, times=dates)
                            reference = previous.predict_stats(folders["statistical"], train, query, stat)
                            _, val = previous.stat_context(train, query, stat)
                            np.testing.assert_allclose(val[-1:], row, atol=1e-7, rtol=0)
                            base = uv8.cnn.fields(raw[-1:], times[-1:], sk02, {"baseline": "anomaly"})
                            reference["kernel_residual"] = base + (
                                (expected @ kernel_target).numpy().reshape(base.shape) + sk02["mean"])
                            for member in uv8.NETS:
                                reference[member], _ = previous.predict_net(folders[member], query, "cpu")
                            for member in uv8.WIND:
                                folder = runs / "phase08b-production-v2/bundles" / member
                                reference[member], _ = uv8.predict_wind(folder, query, cfg)
                            weights = cfg["weights"]["UV8_UTC"].get(str(hours[i] // 6), cfg["weights"]["UV8"])
                            saved = uv8.mix({key: values[-1:] for key, values in reference.items()},
                                            weights, np.ones(1, dtype=bool))[0][0]
                            actual = ensemble(raw, times)
                            if args.omit_e04:
                                e04 = reference["E04"][-1]
                                weight = np.asarray([v[uv8.MEMBERS.index("E04")] for v in weights])
                                reduced = actual + weight * (actual - e04) / (1 - weight)
                                np.testing.assert_allclose(ensemble(raw, times, omit_e04=True), reduced,
                                                           atol=2e-4, rtol=0)
                            # Convolution accumulations differ slightly between batch sizes.
                            np.testing.assert_allclose(actual, saved, atol=2e-4, rtol=0)
                            parity_max = float(np.abs(actual - saved).max())
            results["00_utc_shared" if midnight_only else "outside_00_utc"] = {
                name: dict(samples=len(lat), milliseconds=np.percentile(lat, [50, 95]).tolist())
                for name, lat in timings.items()}
        output[fold] = results | {"reference_max_abs": parity_max}
    uv8.write(args.out, dict(profile=output, setup_seconds=setup_seconds,
                             threads=torch.get_num_threads(), scope="Timing replay on F2/F3 GFS; no skill"))


if __name__ == "__main__":
    main()
