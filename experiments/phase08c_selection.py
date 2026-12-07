"""Compare frozen 08C ensembles using archived chronological forecasts."""
import argparse
from pathlib import Path

import numpy as np

from phase08b_session8 import FULL
from phase08b_session13 import ROOT, audit, bootstrap, load_fit, p, predictions, read, transfer, write
from phase08b_session11 import parity


def score(control, candidate, target, times):
    metrics = p.metrics(candidate, target, times)
    baseline = p.metrics(control, target, times)
    assert metrics["count"] == [len(times) * 2450] * 4
    return dict(skill=metrics["skill"], delta=metrics["skill"] - baseline["skill"],
                rmse=metrics["rmse"],
                rmse_gain=(np.asarray(baseline["rmse"]) - metrics["rmse"]).tolist(),
                ci={days: bootstrap(control, candidate, target, times, days) for days in (1, 3, 5)})


def omit(base, member, weight):
    # Retain the original prediction wherever the removed member had all the weight.
    remaining = 1 - weight
    return base + np.divide(weight * (base - member), remaining,
                            out=np.zeros_like(base), where=remaining > 1e-7)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    data, runs = ROOT / "data", ROOT / ".local-runs"
    pinned = read(ROOT / "experiments/configs/phase08b_production_v2.json")
    for name in ("train.npz", "static.npz"):
        assert audit.inventory(data / name)["sha256"] == pinned["input_sha256"][name]
    x, y, dates, grid = load_fit(data, False)
    np.testing.assert_allclose(omit(np.array([4.]), np.array([10.]), .25), [2.])
    np.testing.assert_array_equal(omit(np.array([4.]), np.array([4.]), 1.), [4.])
    args.out.mkdir(parents=True)
    aggregate, selection = [], {}
    for fold in ("F1", "F2", "F3"):
        prefix, outer = p.fold_masks(dates, fold)
        times, target = dates[outer], y[outer]
        reference, fields, members = predictions(runs, fold, times, target)
        sk = fields[reference if fold == "F1" else "SK02-replace"]
        if fold == "F1":
            weights = {name: np.float32(FULL.get(name, 0)) for name in members}
        else:
            groups = read(runs / "phase08b-s3/session6-regimes.json")["folds"][fold]
            groups = groups["pilots"]["regimes"]["fitted"]["utc"]
            bands = np.array([[np.pad(v, (0, 8 - len(v))) for v in groups[str(i)]]
                              for i in range(4)], dtype=np.float32)
            weights = dict(zip(members, bands[p.utc_hour(times) // 6].transpose(2, 0, 1)[:, :, None, None, :]))
            members["kernel_residual"] = fields["SK02"]
        np.testing.assert_allclose(sum(weights.values()), 1, atol=1e-6)
        np.testing.assert_allclose(sum(members[n] * weights[n] for n in members), sk, atol=1e-4, rtol=0)
        override = transfer(x, y, dates, grid, prefix, outer, sk)
        keep = p.utc_hour(times) % 3 == 0
        times, target, sk = times[keep], target[keep], sk[keep]
        zero = p.utc_hour(times) == 0

        def finalize(candidate):
            result = candidate.copy()
            result[..., 0] = result[..., 0].clip(0, 100)
            result[zero] = override[keep][zero]
            assert np.isfinite(result).all()
            return result

        def load_ral(name, seed):
            folder = runs / f"phase08c-{name}-{fold}-cpu-s{seed}"
            with np.load(folder / "outer.npz") as archive:
                np.testing.assert_array_equal(archive["dates"], dates[outer])
                result = archive["prediction"][keep]
            parity(p.metrics(result, target, times), read(folder / f"{fold}.json")["metrics"])
            return result

        ral = {name: load_ral(name, 0) for name in ("C02", "C03")}
        m03_raw = .75 * sk + .125 * ral["C02"] + .125 * ral["C03"]
        stacks = {"M00": finalize(sk), "M03": finalize(m03_raw)}
        old = runs / ("phase08c-session5-mixes-F1" if fold == "F1" else "phase08c-session5-mixes-F2F3")
        for name, pred in stacks.items():
            parity(p.metrics(pred, target, times), read(old / f"{fold}.json")["clipped_blends"][name])
        result = {"reference": reference, "hours": len(times), "baseline": {}, "drops": {}}
        for name, base in stacks.items():
            result["baseline"][name] = p.metrics(base, target, times)
            raw = sk if name == "M00" else m03_raw
            drops = {}
            result["drops"][name] = drops
            # Drop a SK02 constituent inside its own stack so the 75/25 stage stays fixed.
            for member, weight in weights.items():
                weight = weight[keep] if np.ndim(weight) else weight
                if not np.any(weight):
                    continue
                reduced = omit(sk, members[member][keep], weight)
                drops[member] = {}
                for scope, channels in (("all", slice(None)), ("RH/T", slice(2)), ("U/V", slice(2, None))):
                    candidate = raw.copy()
                    candidate[..., channels] += (1 if name == "M00" else .75) * (
                        reduced[..., channels] - sk[..., channels])
                    drops[member][scope] = score(base, finalize(candidate), target, times)
            if name == "M03":
                for member, field in ral.items():
                    candidate = omit(raw, field, .125)
                    drops[member] = {}
                    for scope, channels in (("all", slice(None)), ("RH/T", slice(2)), ("U/V", slice(2, None))):
                        partial = raw.copy()
                        partial[..., channels] = candidate[..., channels]
                        drops[member][scope] = score(base, finalize(partial), target, times)
            if fold == "F2":
                options = [(member, scope, metric) for member, variants in drops.items()
                           for scope, metric in variants.items() if metric["ci"][3][0] > 0]
                if options:
                    member, scope, _ = max(options, key=lambda row: row[2]["delta"])
                    selection[name] = [member, scope]
        if fold != "F1":
            seed1 = {name: load_ral(name, 1) for name in ral}
            ms0 = stacks["M03"]
            ms1 = finalize(.75 * sk + .125 * seed1["C02"] + .125 * seed1["C03"])
            parity(p.metrics(ms1, target, times),
                   read(runs / "phase08c-session5-mixes-seed1" / f"{fold}.json")["clipped_blends"]["M03"])
            ms2 = finalize(.75 * sk + .0625 * (ral["C02"] + seed1["C02"])
                           + .0625 * (ral["C03"] + seed1["C03"]))
            result["seeds"] = {name: score(base, ms2, target, times)
                               for name, base in {"M00": stacks["M00"], "MS0": ms0, "MS1": ms1}.items()}
            result["correlation"] = {}
            for name, a, b in (("MS0/MS1", ms0, ms1), *((n, ral[n], seed1[n]) for n in ral)):
                result["correlation"][name] = [
                    float(np.corrcoef((a[~zero, ..., i] - target[~zero, ..., i]).ravel(),
                                      (b[~zero, ..., i] - target[~zero, ..., i]).ravel())[0, 1])
                    for i in range(4)]
            aggregate.append((stacks["M00"], ms0, ms1, ms2, target, times))
        write(args.out / f"{fold}.json", result)
    m00, ms0, ms1, ms2, target, times = map(np.concatenate, zip(*aggregate))
    later = read(args.out / "F3.json")["drops"]
    write(args.out / "F2-F3.json", dict(
        seeds={name: score(base, ms2, target, times)
               for name, base in {"M00": m00, "MS0": ms0, "MS1": ms1}.items()},
        transferred={name: dict(member=member, scope=scope, result=later[name][member][scope])
                     for name, (member, scope) in selection.items()}))


if __name__ == "__main__":
    main()
