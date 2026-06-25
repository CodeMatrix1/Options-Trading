import os
import sys
from datetime import datetime

sys.path.append(os.path.abspath(os.path.dirname(__file__)))

from data import DataHandler
from greeks_volatility import GreeksVolatility
from models import BlackScholesModel
from plots import OptionPlots
from results import ResultsHandler


def run_pricing(
    ticker: str = "AAPL",
    option_type: str = "call",
    strike: float = 207.5,
    days_to_maturity: int = 10,
    risk_free_rate: float = 0.05,
    market_price: float = 22.25,
    start_date: str = "2023-01-01",
    end_date: str | None = None,
    output_folder: str | None = None,
):
    end_date = end_date or datetime.today().strftime("%Y-%m-%d")
    output_folder = output_folder or os.path.join(
        os.path.dirname(os.path.dirname(__file__)), "output"
    )

    data_handler = DataHandler(ticker)
    stock_price = data_handler.get_stock_data()
    if stock_price is None:
        raise RuntimeError(f"Could not fetch stock price for {ticker}")

    sigma = data_handler.calculate_historical_volatility(start_date, end_date)
    if sigma is None:
        raise RuntimeError("Could not calculate historical volatility")

    time_to_maturity = days_to_maturity / 365.0
    model = BlackScholesModel(
        stock_price, strike, time_to_maturity, risk_free_rate, sigma, option_type
    )
    bs_price = model.price()

    greeks = GreeksVolatility(
        stock_price,
        strike,
        time_to_maturity,
        risk_free_rate,
        market_price,
        option_type,
        sigma=sigma,
    )
    delta, gamma, vega, theta, rho = greeks.greeks(sigma)
    implied_vol = greeks.implied_volatility()

    plots = OptionPlots(option_type, ticker, output_folder)
    plots.plot_option_price_vs_stock_price(
        stock_price, strike, time_to_maturity, risk_free_rate, sigma
    )

    report_path = ResultsHandler(
        ticker,
        output_folder,
        stock_price,
        strike,
        time_to_maturity,
        risk_free_rate,
        sigma,
        option_type,
        delta,
        gamma,
        vega,
        theta,
        rho,
        implied_vol,
        market_price,
        bs_price,
        start_date,
        end_date,
    ).generate_report()

    print(f"Stock price: {stock_price:.2f}")
    print(f"Historical volatility: {sigma:.2%}")
    print(f"Black-Scholes {option_type} price: {bs_price:.2f}")
    print(
        f"Greeks: delta={delta:.4f}, gamma={gamma:.4f}, "
        f"vega={vega:.4f}, theta={theta:.4f}, rho={rho:.4f}"
    )
    if implied_vol is not None:
        print(f"Implied volatility: {implied_vol:.2%}")
    print(f"Report saved to {report_path}")


if __name__ == "__main__":
    run_pricing()
