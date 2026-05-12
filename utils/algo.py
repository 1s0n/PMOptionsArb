import numpy as np
from scipy.stats import norm


def implied_probability(
    F: float,      # Stock price
    K: float,      # Strike price
    T: float,      # Time to expiration in years
    sigma: float,  # IV
    mu: float,     # Drift
    call: bool,    # call or put, True - Call, False - Put
    vrp_haircut: float = 0.10,
) -> dict:

    """
    Returns
    -------
    dict with keys:
        sigma_adjusted  : IV after VRP haircut
        d2              : Black-76 d2 value
        p_terminal      : Probability of expiring ITM
        p_touch         : Probability of touching strike before expiry
    """

    if T <= 0:
        print("T <= 0")
    if sigma <= 0:
        print("sigma must be greater than 0")
    if F <= 0 or K <= 0:
        print("F and K must be greater than 0")

    # --- Step 1: Adjust IV for volatility risk premium ---
    sigma_adj = sigma * (1 - vrp_haircut)

    # --- Step 2: Compute d2 via Black-76 ---
    d2 = (np.log(F / K) - 0.5 * sigma_adj**2 * T) / (sigma_adj * np.sqrt(T))

    # --- Step 3: P_terminal ---
    if call:
        p_terminal = norm.cdf(d2)
    else:
        p_terminal = norm.cdf(-d2)

    # --- Step 4: P_touch via barrier/reflection principle ---
    # Handles mu = 0 edge case gracefully
    log_FK = np.log(F / K)   # positive if F > K (call OTM below), negative if F < K
    log_KF = np.log(K / F)   # = -log_FK

    sqrt_T = np.sqrt(T)

    if abs(mu) < 1e-10:
        # Near-zero drift — use a small epsilon to avoid degenerate result
        mu = 1e-6

    if call:
        term1 = norm.cdf((log_FK + mu * T) / (sigma_adj * sqrt_T))
        term2 = (K / F) ** (2 * mu / sigma_adj**2) * norm.cdf((log_KF + mu * T) / (sigma_adj * sqrt_T))

    else:
        term1 = norm.cdf((log_KF + mu * T) / (sigma_adj * sqrt_T))
        term2 = (K / F) ** (2 * mu / sigma_adj ** 2) * norm.cdf((-log_FK + mu * T) / (sigma_adj * sqrt_T))

    # term1_input = (log_KF + mu * T) / (sigma_adj * sqrt_T)
    # term2_input = (log_FK + mu * T) / (sigma_adj * sqrt_T)
    #
    # term1 = norm.cdf(term1_input)
    # term2 = (K / F) ** (2 * mu / sigma_adj ** 2) * norm.cdf(term2_input)
    #
    # print(f"log_KF: {log_KF}")
    # print(f"log_FK: {log_FK}")
    # print(f"mu: {mu}")
    # print(f"T: {T}")
    # print(f"sigma_adj: {sigma_adj}")
    # print(f"sqrt_T: {sqrt_T}")
    #
    # print("\n--- Term 1 ---")
    # print(f"term1_input: {term1_input}")
    # print(f"norm.cdf(term1_input): {term1}")
    #
    # print("\n--- Term 2 ---")
    # print(f"term2_input: {term2_input}")
    # print(f"(K/F)^(2mu/sigma^2): {(K / F) ** (2 * mu / sigma_adj ** 2)}")
    # print(f"norm.cdf(term2_input): {norm.cdf(term2_input)}")
    # print(f"term2: {term2}")

    p_touch = term1 + term2
    # Clip to [0, 1] — numerical edge cases can push slightly outside
    p_touch = float(np.clip(p_touch, 0.0, 1.0))

    return {
        "sigma_adjusted": round(sigma_adj, 4),
        "d2": round(d2, 4),
        "p_terminal": round(p_terminal, 4),
        "p_touch": round(p_touch, 4),
    }


# --- Example Usage ---
if __name__ == "__main__":

    # WTI example:
    # May futures at $72, strike $75 call, 1 month to expiry
    # Broker IV = 35%, forward curve drift = -0.083 (contango)

    result = implied_probability(
        F=95.58,
        K=90,
        T=1/12,
        sigma=0.7473,
        mu=-0.083,
        call=False,
        vrp_haircut=0
    )

    print("=== WTI Implied Probability ===")
    print(f"  Adjusted IV     : {result['sigma_adjusted']:.2%}")
    print(f"  d2              : {result['d2']:.4f}")
    print(f"  P_terminal      : {result['p_terminal']:.2%}  (prob of closing above strike)")
    print(f"  P_touch         : {result['p_touch']:.2%}  (prob of touching strike before expiry)")