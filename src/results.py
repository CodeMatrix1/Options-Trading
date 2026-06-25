import os


class ResultsHandler:
    def __init__(
        self,
        ticker: str,
        output_folder: str,
        S: float,
        K: float,
        T: float,
        r: float,
        sigma: float,
        option_type: str,
        delta: float,
        gamma: float,
        vega: float,
        theta: float,
        rho: float,
        iv: float | None,
        market_price: float,
        bs_price: float,
        start_date: str,
        end_date: str,
    ):
        self.ticker = ticker
        self.output_folder = output_folder
        self.S = S
        self.K = K
        self.T = T
        self.r = r
        self.sigma = sigma
        self.option_type = option_type
        self.delta = delta
        self.gamma = gamma
        self.vega = vega
        self.theta = theta
        self.rho = rho
        self.iv = iv
        self.market_price = market_price
        self.bs_price = bs_price
        self.start_date = start_date
        self.end_date = end_date

    def generate_report(self) -> str:
        os.makedirs(self.output_folder, exist_ok=True)

        iv_text = (
            f"{self.iv * 100:.2f}%"
            if self.iv is not None
            else "Not found (check market price)"
        )

        report = f"""
Black-Scholes Option Pricing Report

1. Inputs:
   - Option type: {self.option_type}
   - Stock ticker: {self.ticker}
   - Stock price (S): {self.S:.2f}
   - Strike price (K): {self.K:.2f}
   - Days to expiration: {int(self.T * 365)}
   - Risk-free rate (r): {self.r * 100:.2f}%
   - Market option price: {self.market_price:.2f}
   - Historical volatility window: {self.start_date} to {self.end_date}

2. Intermediate values:
   - Time to maturity (T): {self.T:.4f} years
   - Historical volatility (sigma): {self.sigma * 100:.2f}%

3. Black-Scholes price:
   - Option price: {self.bs_price:.2f}

4. Greeks:
   - Delta: {self.delta:.4f}
   - Gamma: {self.gamma:.4f}
   - Vega: {self.vega:.4f}
   - Theta: {self.theta:.4f}
   - Rho: {self.rho:.4f}

5. Implied volatility:
   - IV: {iv_text}
"""

        report_path = os.path.join(self.output_folder, "options_report.txt")
        with open(report_path, "w", encoding="utf-8") as file:
            file.write(report.strip() + "\n")

        return report_path
