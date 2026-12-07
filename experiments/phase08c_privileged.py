"""Privileged WRF diagnostic for development only. Emits metrics, never predictions."""
import argparse
from pathlib import Path
from time import perf_counter

import numpy as np

from phase08c_field import design, hourly_center, select
from phase08c_exposure import inputs, paired_mse, smooth, summaries, wind_scores
from phase08b_session13 import p, peak_ram, write


def regional_support(grid):
    near_lat = np.abs(grid["wrf_lats"][:,None]-grid["gfs_lats"]).argmin(1)
    near_lon = np.abs(grid["wrf_lons"][:,None]-grid["gfs_lons"]).argmin(1)
    iy, ix = np.meshgrid(near_lat,near_lon,indexing="ij")
    groups, ids = np.unique(np.stack((iy.ravel(),ix.ravel()),axis=1),axis=0,return_inverse=True)
    weights = np.eye(len(groups))[ids]
    weights /= weights.sum(0)
    np.testing.assert_allclose(weights.sum(0),1)
    return groups, ids, weights


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    raw, y, dates, grid = inputs()
    develop = (dates < "2024061600") & (p.utc_hour(dates)%3==0)
    raw, y, dates = raw[develop], y[develop,...,2:], dates[develop]
    groups, _, weights = regional_support(grid)
    gfs_fine = p.interpolate(raw,grid)[...,2:]
    def project(field):
        return (field.reshape(len(field),-1,2).transpose(0,2,1) @ weights).reshape(len(field),-1)
    sources = {"GFS": project(gfs_fine), "WRF_PRIVILEGED": project(y)}
    labels = y.reshape(len(y),-1).astype(float)
    args.out.mkdir(parents=True)
    for fold, cutoff in (("F2","2024041600"),("F3","2024051600")):
        tick = perf_counter()
        fit, query = p.fold_masks(dates,fold)
        alpha = select(sources["GFS"],labels,dates,fit,cutoff)
        yy, _, center = hourly_center(labels,fit,query,dates)
        threshold = float(np.quantile(np.linalg.norm(y[fit],axis=-1),.9))
        out = {}
        errors = []
        for name, source in sources.items():
            x, q = design(source,fit,query,dates)
            weights = np.linalg.solve(x.T@x+alpha*np.eye(x.shape[1]),x.T@yy)
            pred = (q@weights+center).reshape(y[query].shape)
            error = y[query]-center.reshape(pred.shape)
            errors.append(y[query]-pred)
            out[name] = dict(wind=wind_scores(pred,y[query],threshold),
                             bands=summaries(error,pred-center.reshape(pred.shape)))
        regional = [smooth(error,8) for error in errors]
        local = [error-low for error,low in zip(errors,regional)]
        write(args.out/f"{fold}.json",dict(fold=fold,alpha=alpha,groups=len(groups),results=out,
                                           paired_24km=dict(regional=paired_mse(*regional,dates[query]),
                                                            local=paired_mse(*local,dates[query])),
                                           seconds=perf_counter()-tick,peak_ram_bytes=peak_ram()))


if __name__ == "__main__":
    main()
