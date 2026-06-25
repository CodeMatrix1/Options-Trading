import numpy as np
from scipy.stats import norm


class BlackScholesModel:
    """Black-Scholes pricing for European call and put options."""

    def __init__(self, S, K, T, r, sigma, option_type):
        self.S = np.asarray(S, dtype=float)
        self.K = np.asarray(K, dtype=float)
        self.T = np.asarray(T, dtype=float)
        self.r = float(r)
        self.sigma = np.asarray(sigma, dtype=float)
        self.option_type = np.asarray(option_type)

    def _d1_d2(self, q: float = 0.0):
        d1 = (
            np.log(self.S / self.K)
            + (self.r - q + 0.5 * self.sigma**2) * self.T
        ) / (self.sigma * np.sqrt(self.T))
        d2 = d1 - self.sigma * np.sqrt(self.T)
        return d1, d2

    def price(self, q: float = 0.0):
        d1, d2 = self._d1_d2(q)
        call = self.S * np.exp(-q * self.T) * norm.cdf(d1) - self.K * np.exp(
            -self.r * self.T
        ) * norm.cdf(d2)
        put = self.K * np.exp(-self.r * self.T) * norm.cdf(-d2) - self.S * np.exp(
            -q * self.T
        ) * norm.cdf(-d1)

        is_call = np.where(
            np.char.lower(self.option_type.astype(str)) == "call", call, put
        )
        return float(is_call) if is_call.ndim == 0 else is_call
