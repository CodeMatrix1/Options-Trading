import os

import matplotlib.pyplot as plt
import numpy as np

from models import BlackScholesModel


class OptionPlots:
    def __init__(self, option_type: str, ticker: str, output_folder: str):
        self.option_type = option_type.lower()
        self.ticker = ticker
        self.output_folder = output_folder

    def _style(self):
        plt.rcParams.update(
            {"font.size": 14, "lines.linewidth": 2, "figure.dpi": 300}
        )

    def plot_option_price_vs_stock_price(
        self, S: float, K: float, T: float, r: float, sigma: float
    ) -> str:
        self._style()
        s_range = np.linspace(S * 0.8, S * 1.2, 100)
        strikes = [K, K * 1.1, K * 0.9]

        plt.figure(figsize=(12, 6))
        for strike in strikes:
            prices = [
                BlackScholesModel(
                    price, strike, T, r, sigma, self.option_type
                ).price()
                for price in s_range
            ]
            plt.plot(s_range, prices, label=f"Strike {strike:.1f}")

        plt.title(
            f"{self.option_type.capitalize()} option price vs stock price "
            f"(Black-Scholes, {self.ticker})"
        )
        plt.xlabel("Stock price")
        plt.ylabel("Option price")
        plt.legend()
        plt.grid(True)

        os.makedirs(self.output_folder, exist_ok=True)
        path = os.path.join(self.output_folder, "option_price_vs_stock_price.png")
        plt.savefig(path)
        plt.close()
        return path
