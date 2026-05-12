import numpy as np
import yfinance as yf
from datetime import datetime

# WTI futures contract month codes
# Format used by yfinance: CL + month_code + year + .NYM
MONTH_CODES = {
    1: "F",  # January
    2: "G",  # February
    3: "H",  # March
    4: "J",  # April
    5: "K",  # May
    6: "M",  # June
    7: "N",  # July
    8: "Q",  # August
    9: "U",  # September
    10: "V",  # October
    11: "X",  # November
    12: "Z",  # December
}


def _build_ticker(month: int, year: int) -> str:
    """Build yfinance WTI futures ticker for a given month and year.

    Example: month=5, year=2026 -> 'CLK26.NYM'
    """
    code = MONTH_CODES[month]
    year_short = str(year)[-2:]  # 2026 -> '26'
    return f"CL{code}{year_short}.NYM"


def _get_futures_price(month: int, year: int) -> float:
    """Fetch the current price of a WTI futures contract from yfinance."""
    ticker = _build_ticker(month, year)
    data = yf.Ticker(ticker)
    price = data.fast_info.last_price
    if price is None or price <= 0:
        raise ValueError(f"Could not fetch price for {ticker} — contract may be expired or illiquid")
    return price


def _months_between(m1: int, y1: int, m2: int, y2: int) -> float:
    """Time in years between two contract months."""
    return ((y2 - y1) * 12 + (m2 - m1)) / 12


def forward_curve_drift(
        near_month: int,
        near_year: int,
        far_month: int,
        far_year: int,
) -> dict:
    """
    Calculate annualised drift from the WTI futures forward curve slope.

    Fetches two WTI futures contract prices from yfinance and computes
    the log drift between them, annualised. Used as the mu input for
    the implied_probability barrier formula.

    Parameters
    ----------
    near_month  : Month of the nearer futures contract (1-12)
    near_year   : Year of the nearer futures contract
    far_month   : Month of the further futures contract (1-12)
    far_year    : Year of the further futures contract

    Returns
    -------
    dict with keys:
        near_ticker   : Ticker used for near contract
        far_ticker    : Ticker used for far contract
        near_price    : Price of near contract
        far_price     : Price of far contract
        T_between     : Time between contracts in years
        mu            : Annualised drift (use this as mu input)
        curve_shape   : 'contango' if far > near, 'backwardation' if far < near
    """

    if (far_year, far_month) <= (near_year, near_month):
        raise ValueError("Far contract must be later than near contract")

    near_ticker = _build_ticker(near_month, near_year)
    far_ticker = _build_ticker(far_month, far_year)

    near_price = _get_futures_price(near_month, near_year)
    far_price = _get_futures_price(far_month, far_year)

    T_between = _months_between(near_month, near_year, far_month, far_year)

    # Log drift annualised — same formula as documented
    # mu = ln(F_T2 / F_T1) / (T2 - T1)
    mu = np.log(far_price / near_price) / T_between

    curve_shape = "contango" if far_price > near_price else "backwardation"

    return {
        "near_ticker": near_ticker,
        "far_ticker": far_ticker,
        "near_price": round(near_price, 4),
        "far_price": round(far_price, 4),
        "T_between": round(T_between, 4),
        "mu": round(mu, 6),
        "curve_shape": curve_shape,
    }


def auto_forward_curve_drift(polymarket_resolution: datetime) -> dict:
    """
    Automatically select the two most appropriate WTI futures contracts
    for a given Polymarket resolution date and calculate drift.

    Picks the contract expiring at/just after the resolution date as the
    near contract, and the following month as the far contract.

    Parameters
    ----------
    polymarket_resolution : datetime of Polymarket question resolution

    Returns
    -------
    Same dict as forward_curve_drift(), plus:
        resolution_date : The Polymarket resolution date used
    """
    now = datetime.now()

    near_month = polymarket_resolution.month
    near_year = polymarket_resolution.year

    # If the near contract has already expired, roll to next month
    if polymarket_resolution < now:
        raise ValueError("Polymarket resolution date is in the past")

    # Far contract is always the following month
    if near_month == 12:
        far_month = 1
        far_year = near_year + 1
    else:
        far_month = near_month + 1
        far_year = near_year

    result = forward_curve_drift(near_month, near_year, far_month, far_year)
    result["resolution_date"] = polymarket_resolution.strftime("%Y-%m-%d")

    return result


# --- Example Usage ---
if __name__ == "__main__":
    print("=== Manual Contract Selection ===")
    result = forward_curve_drift(
        near_month=6, near_year=2026,  # June 2026
        far_month=7, far_year=2026,  # July 2026
    )
    print(f"  Near contract   : {result['near_ticker']} @ ${result['near_price']}")
    print(f"  Far contract    : {result['far_ticker']} @ ${result['far_price']}")
    print(f"  Curve shape     : {result['curve_shape']}")
    print(f"  T between       : {result['T_between']} years")
    print(f"  Annualised mu   : {result['mu']:.4f} ({result['mu'] * 100:.2f}%)")
    print()

    print("=== Auto Selection from Polymarket Resolution Date ===")
    resolution = datetime(2026, 6, 30)
    result2 = auto_forward_curve_drift(resolution)
    print(f"  Resolution date : {result2['resolution_date']}")
    print(f"  Near contract   : {result2['near_ticker']} @ ${result2['near_price']}")
    print(f"  Far contract    : {result2['far_ticker']} @ ${result2['far_price']}")
    print(f"  Curve shape     : {result2['curve_shape']}")
    print(f"  Annualised mu   : {result2['mu']:.4f} ({result2['mu'] * 100:.2f}%)")
    print()
    print(f"  --> Use mu = {result2['mu']} in implied_probability()")