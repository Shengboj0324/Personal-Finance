"""Fixed candidate rules; all forecasts and targets are dated at decision close."""
from itertools import combinations
import numpy as np
import pandas as pd
from scipy.optimize import minimize
from sklearn.covariance import LedoitWolf
from statsmodels.tsa.stattools import coint
from .engine import monthly_flags, validate_target, simulate


def variance_proxy(fields, floor=1e-12):
    o, h, l, c = (fields[k]["SPY"] for k in ["Open", "High", "Low", "Close"])
    gk = (0.5*np.log(h/l)**2-(2*np.log(2)-1)*np.log(c/o)**2).clip(lower=0)
    return (gk+np.log(o/c.shift(1))**2).clip(lower=floor)


def har_forecasts(fields, config):
    rv = variance_proxy(fields, config["variance_floor"])
    features = pd.concat([np.log(rv.rolling(n).mean()) for n in config["har_means"]], axis=1)
    features.columns = ["daily", "weekly", "monthly"]
    features.insert(0, "intercept", 1.0)
    label = np.log(rv.shift(-1))
    forecast = pd.DataFrame({"naive": rv})
    squared = np.log(fields["Close"]["SPY"]).diff()**2
    forecast["ewma"] = squared.ewm(alpha=1-config["ewma_lambda"], adjust=False).mean().clip(lower=config["variance_floor"])
    forecast["har"] = np.nan
    last_fit, coef, sigma2 = None, None, None
    x, y = features.to_numpy(), label.to_numpy()
    for i in range(len(rv)):
        # Row j predicts j+1; j must be strictly earlier than current close i.
        valid = np.isfinite(x[:i]).all(axis=1) & np.isfinite(y[:i])
        if valid.sum() < config["har_first_fit"] or not np.isfinite(x[i]).all():
            continue
        if last_fit is None or i-last_fit >= config["refit"]:
            xx, yy = x[:i][valid], y[:i][valid]
            coef = np.linalg.lstsq(xx, yy, rcond=None)[0]
            residuals = yy-xx@coef
            sigma2 = residuals@residuals/(len(yy)-len(coef))
            last_fit = i
        forecast.iloc[i, 2] = max(config["variance_floor"], float(np.exp(x[i]@coef + 0.5*sigma2)))
    return forecast, rv


def forecast_scores(forecast, rv):
    data = forecast.join(rv.shift(-1).rename("actual")).dropna()
    result = {}
    for name in forecast.columns:
        f, y = data[name].to_numpy(), data.actual.to_numpy()
        coef = np.linalg.lstsq(np.column_stack([np.ones(len(f)), f]), y, rcond=None)[0]
        ratio = y/f
        result[name] = {"n":len(f), "first_decision":str(data.index[0].date()), "last_decision":str(data.index[-1].date()), "qlike":float(np.mean(ratio-np.log(ratio)-1)), "annualised_vol_mse":float(np.mean((np.sqrt(252*f)-np.sqrt(252*y))**2)), "mz_intercept":float(coef[0]), "mz_slope":float(coef[1])}
    return result


def c1_targets(primary, forecast, config):
    scale = (config["vol_target"]/np.sqrt(252*forecast.har)).clip(upper=1)
    scale = np.floor(scale/config["scale_step"]+1e-12)*config["scale_step"]
    return primary.mul(scale, axis=0)


def pairs_targets(close, config, start):
    logs = np.log(close)
    first = close.index.get_loc(start)
    targets = pd.DataFrame(np.nan, index=close.index, columns=close.columns)
    models, held, counts = {}, {}, []
    names = list(close.columns)
    for i in range(first, len(close)):
        if (i-first) % config["trading"] == 0:
            models, held = {}, {}
            formation = logs.iloc[i-config["formation"]+1:i+1]
            for a, b in combinations(names, 2):
                av, bv = formation[a].to_numpy(), formation[b].to_numpy()
                _, pvalue, _ = coint(av, bv, trend="c", autolag="aic")
                if pvalue < config["p_threshold"]:
                    alpha, beta = np.linalg.lstsq(np.column_stack([np.ones(len(bv)), bv]), av, rcond=None)[0]
                    spread = av-alpha-beta*bv
                    mu, sigma = spread.mean(), spread.std(ddof=1)
                    if sigma > 1e-12:
                        models[(a,b)] = (alpha, beta, mu, sigma)
            counts.append({"formation_close":str(close.index[i].date()), "passed":len(models), "tested":45, "expected_by_chance":45*config["p_threshold"]})
        zscores = {pair: (logs.iloc[i][pair[0]]-m[0]-m[1]*logs.iloc[i][pair[1]]-m[2])/m[3] for pair, m in models.items()}
        exited = set()
        for pair, name in list(held.items()):
            if (name == pair[0] and zscores[pair] >= 0) or (name == pair[1] and zscores[pair] <= 0):
                del held[pair]
                exited.add(pair)
        w = pd.Series(0.0, index=names)
        for name in held.values():
            w[name] += config["position_size"]
        for pair, z in zscores.items():
            if pair in held or pair in exited or len(held) >= config["max_positions"]:
                continue
            name = pair[0] if z < -config["entry_z"] else pair[1] if z > config["entry_z"] else None
            if name is not None and w[name]+config["position_size"] <= config["max_name"]+1e-12:
                held[pair] = name
                w[name] += config["position_size"]
        targets.iloc[i] = w
    return targets, counts


def shrunk_covariance(returns):
    return LedoitWolf(assume_centered=False).fit(np.asarray(returns)).covariance_


def min_variance(cov, sleeve=1.0, cap=0.5, ftol=1e-12, maxiter=1000):
    cov = np.atleast_2d(cov)
    n = len(cov)
    if sleeve < 0 or sleeve > 1+1e-10 or n*cap < sleeve-1e-10:
        raise ValueError("Infeasible minimum variance sleeve")
    if sleeve == 0:
        return np.zeros(n)
    if not np.isfinite(cov).all():
        raise ValueError("Invalid covariance")
    scale = max(float(np.trace(cov)/n), 1e-16)
    normalized = cov/scale
    fit = minimize(lambda w: w@normalized@w, np.full(n,sleeve/n), jac=lambda w: 2*normalized@w,
                   method="SLSQP", bounds=[(0,cap)]*n,
                   constraints=[{"type":"eq", "fun":lambda w:w.sum()-sleeve, "jac":lambda w:np.ones(n)}],
                   options={"ftol":ftol, "maxiter":maxiter})
    if not fit.success or abs(fit.x.sum()-sleeve) > 1e-8:
        raise RuntimeError(f"SLSQP failed: {fit.message}")
    validate_target(fit.x, cap)
    return fit.x


def c3_targets(close, primary, config):
    returns = close.pct_change(fill_method=None)
    monthly = monthly_flags(close.index)
    result = primary.copy()*np.nan
    previous = None
    w = pd.Series(0.0, index=close.columns)
    for date, row in primary.dropna().iterrows():
        selected = tuple(row.index[row > 0])
        if selected != previous or monthly.loc[date]:
            w[:] = 0
            if selected:
                sample = returns.loc[:date, list(selected)].tail(config["window"])
                if len(sample) != config["window"] or sample.isna().any().any():
                    raise ValueError("C3 incomplete history")
                w.loc[list(selected)] = min_variance(shrunk_covariance(sample), row.sum(), config["cap"], config["slsqp_ftol"], config["slsqp_maxiter"])
        result.loc[date] = w
        previous = selected
    return result


def covariance_oos(market, config):
    close = market.close
    returns = close.pct_change(fill_method=None)
    ready = returns.notna().rolling(max(config["oos_windows"])).sum().eq(max(config["oos_windows"])).all(axis=1)
    first = np.flatnonzero(ready)[0]
    horizon = config["oos_horizon"]
    rows = []
    for i in range(first, len(close)-horizon, horizon):
        for window in config["oos_windows"]:
            sample = returns.iloc[i-window+1:i+1]
            allocations = {"sample": min_variance(sample.cov().to_numpy()), "shrunk":min_variance(shrunk_covariance(sample)), "equal":np.full(close.shape[1], 1/close.shape[1])}
            for method, w in allocations.items():
                # Small local slice, preserving one pre-fill close.
                idx = close.index[i:i+horizon+1]
                tg = pd.DataFrame(np.tile(w, (len(idx),1)), index=idx, columns=close.columns)
                book = simulate(market.open.loc[idx], close.loc[idx], market.cash.loc[idx], tg)
                rows.append({"decision_close":str(close.index[i].date()), "first_return":str(idx[1].date()), "last_return":str(idx[-1].date()), "window":window, "method":method, "realised_vol":float(book.daily["return"].std(ddof=1)*np.sqrt(252))})
    df = pd.DataFrame(rows)
    summary = {}
    for window in config["oos_windows"]:
        sub = df[df.window == window]
        pivot = sub.pivot(index="decision_close", columns="method", values="realised_vol")
        summary[str(window)] = {"windows":len(pivot), "mean_vol":pivot.mean().to_dict(), "median_vol":pivot.median().to_dict(), "shrunk_lower_than_sample":float((pivot.shrunk < pivot["sample"]).mean()), "shrunk_lower_than_equal":float((pivot.shrunk < pivot.equal).mean())}
    return {"summary":summary, "windows":rows}
