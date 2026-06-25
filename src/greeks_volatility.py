import numpy as np
from scipy.optimize import brentq
from scipy.stats import norm

from models import BlackScholesModel


class GreeksVolatility:
    def __init__(
        self,
        S: float,
        K: float,
        T: float,
        r: float,
        market_price: float,
        option_type: str,
        sigma: float | None = None,
    ):
        self.S = S
        self.K = K
        self.T = T
        self.r = r
        self.market_price = market_price
        self.option_type = option_type.lower()
        self.sigma = sigma

    def greeks(self, sigma: float | None = None, q: float = 0.0):
        sigma = sigma if sigma is not None else self.sigma
        if sigma is None:
            raise ValueError("Volatility is required to compute Greeks.")

        d1 = (
            np.log(self.S / self.K) + (self.r - q + 0.5 * sigma**2) * self.T
        ) / (sigma * np.sqrt(self.T))
        d2 = d1 - sigma * np.sqrt(self.T)

        if self.option_type == "call":
            delta = norm.cdf(d1)
            theta = (
                -(self.S * np.exp(-q * self.T) * norm.pdf(d1) * sigma)
                / (2 * np.sqrt(self.T))
                - self.r * self.K * np.exp(-self.r * self.T) * norm.cdf(d2)
            )
            rho = self.K * self.T * np.exp(-self.r * self.T) * norm.cdf(d2)
        else:
            delta = norm.cdf(d1) - 1
            theta = (
                -(self.S * np.exp(-q * self.T) * norm.pdf(d1) * sigma)
                / (2 * np.sqrt(self.T))
                + self.r * self.K * np.exp(-self.r * self.T) * norm.cdf(-d2)
            )
            rho = -self.K * self.T * np.exp(-self.r * self.T) * norm.cdf(-d2)

        gamma = norm.pdf(d1) / (self.S * sigma * np.sqrt(self.T))
        vega = self.S * np.exp(-q * self.T) * norm.pdf(d1) * np.sqrt(self.T)

        return delta, gamma, vega, theta, rho

    def _bs_price(self, sigma: float) -> float:
        model = BlackScholesModel(
            self.S, self.K, self.T, self.r, sigma, self.option_type
        )
        return model.price()

    def implied_volatility(
        self,
        max_iterations: int = 100,
        tolerance: float = 1e-6,
    ) -> float | None:
        """Estimate implied volatility via Newton-Raphson, bisection, then Brent."""
        try:
            return self._implied_volatility_newton(max_iterations, tolerance)
        except ValueError:
            pass

        try:
            return self._implied_volatility_bisection(max_iterations, tolerance)
        except ValueError:
            pass

        return self._implied_volatility_brent()

    def _implied_volatility_newton(
        self,
        max_iterations: int = 100,
        tolerance: float = 1e-6,
        relaxation_factor: float = 0.5,
    ) -> float:
        sigma = self.sigma if self.sigma is not None else 0.2

        for _ in range(max_iterations):
            price = self._bs_price(sigma)
            vega = self.greeks(sigma)[2]
            diff = price - self.market_price

            if abs(diff) < tolerance:
                return sigma

            if vega == 0:
                raise ValueError("Vega is zero; Newton-Raphson cannot continue.")

            sigma -= relaxation_factor * (diff / vega)
            sigma = max(0.001, min(5.0, sigma))

        if abs(self._bs_price(sigma) - self.market_price) < tolerance:
            return sigma

        raise ValueError("Newton-Raphson did not converge.")

    def _implied_volatility_bisection(
        self,
        max_iterations: int = 100,
        tolerance: float = 1e-6,
        lower: float = 0.001,
        upper: float = 5.0,
    ) -> float:
        f_lower = self._bs_price(lower) - self.market_price
        f_upper = self._bs_price(upper) - self.market_price

        if f_lower * f_upper > 0:
            raise ValueError("Bisection bounds do not bracket the root.")

        for _ in range(max_iterations):
            mid = (lower + upper) / 2
            f_mid = self._bs_price(mid) - self.market_price

            if abs(f_mid) < tolerance:
                return mid

            if f_lower * f_mid < 0:
                upper = mid
                f_upper = f_mid
            else:
                lower = mid
                f_lower = f_mid

        raise ValueError("Bisection did not converge.")

    def _implied_volatility_brent(self) -> float | None:
        def objective(vol: float) -> float:
            return self._bs_price(vol) - self.market_price

        low, high = 1e-6, 10.0
        if objective(low) * objective(high) > 0:
            return None

        return float(brentq(objective, low, high))
