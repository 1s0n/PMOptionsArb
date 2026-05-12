# Calcualtes IV cus the one provided by moomoo is shit

import numpy as np
from scipy.stats import norm
from scipy.optimize import brentq, newton


def black76_price(F, K, r, T, sigma, option_type="call"):
    """
    Black-76 price for a European option on a futures/forward.
    """
    option_type = option_type.lower()
    if option_type not in ("call", "put"):
        raise ValueError("option_type must be 'call' or 'put'")

    F = float(F); K = float(K); r = float(r); T = float(T); sigma = float(sigma)

    if T <= 0.0:
        return max(F - K, 0.0) if option_type == "call" else max(K - F, 0.0)

    df = np.exp(-r * T)

    if sigma <= 0.0:
        intrinsic = max(F - K, 0.0) if option_type == "call" else max(K - F, 0.0)
        return df * intrinsic

    volT = sigma * np.sqrt(T)
    d1 = (np.log(F / K) + 0.5 * sigma * sigma * T) / volT
    d2 = d1 - volT

    if option_type == "call":
        return df * (F * norm.cdf(d1) - K * norm.cdf(d2))
    else:
        return df * (K * norm.cdf(-d2) - F * norm.cdf(-d1))


def black76_vega(F, K, r, T, sigma):
    """
    dPrice/dSigma under Black-76 (same for call and put).
    """
    F = float(F); K = float(K); r = float(r); T = float(T); sigma = float(sigma)
    if T <= 0.0 or sigma <= 0.0:
        return 0.0
    df = np.exp(-r * T)
    volT = sigma * np.sqrt(T)
    d1 = (np.log(F / K) + 0.5 * sigma * sigma * T) / volT
    return df * F * norm.pdf(d1) * np.sqrt(T)


def black76_implied_vol(
    price, F, K, r, T, option_type="call",
    *,
    method="brentq",
    initial_sigma=0.2,
    sigma_low=1e-12,
    sigma_high=3.0,
    tol=1e-12,
    max_iter=200
):
    """
    Compute Black-76 implied volatility from a call/put price.

    method:
      - "brentq" (recommended): robust bracketing root-finder
      - "newton": fast, uses vega; falls back to brentq if needed
    """
    option_type = option_type.lower()
    if option_type not in ("call", "put"):
        raise ValueError("option_type must be 'call' or 'put'")

    price = float(price); F = float(F); K = float(K); r = float(r); T = float(T)
    if price < 0.0:
        raise ValueError("price must be >= 0")
    if T < 0.0:
        raise ValueError("T must be >= 0")

    df = float(np.exp(-r * T))

    intrinsic = max(F - K, 0.0) if option_type == "call" else max(K - F, 0.0)
    lower = df * intrinsic
    upper = df * (F if option_type == "call" else K)  # Black-76 upper bound

    if price < lower - 1e-14 or price > upper + 1e-14:
        raise ValueError(f"Price {price} outside no-arbitrage bounds [{lower}, {upper}]")

    if abs(price - lower) <= tol:
        return 0.0

    def f(sig):
        return black76_price(F, K, r, T, sig, option_type) - price

    method = method.lower()

    if method == "newton":
        try:
            return float(newton(
                f,
                x0=float(initial_sigma),
                fprime=lambda s: black76_vega(F, K, r, T, s),
                tol=tol,
                maxiter=max_iter
            ))
        except Exception:
            # fall back to brentq
            method = "brentq"

    if method in ("brentq", "brent"):
        lo = float(sigma_low)
        hi = float(sigma_high)

        flo = f(lo)
        fhi = f(hi)

        # Expand hi until bracketed (or give up)
        for _ in range(60):
            if flo * fhi <= 0.0:
                break
            hi *= 2.0
            fhi = f(hi)

        if flo * fhi > 0.0:
            raise ValueError("Failed to bracket implied vol; increase sigma_high")

        return float(brentq(f, lo, hi, xtol=tol, rtol=np.finfo(float).eps * 10, maxiter=max_iter))

    raise ValueError("method must be 'brentq' or 'newton'")

if __name__ == "__main__":
    print(black76_implied_vol(2.63, 96.27, 100, 0, 7/365, option_type="call"))