import os
import sys
from datetime import datetime

import numpy as np
import plotly.graph_objects as go
import streamlit as st

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "src")))

from data import DataHandler
from greeks_volatility import GreeksVolatility
from models import BlackScholesModel
from plots import OptionPlots
from results import ResultsHandler

OUTPUT_FOLDER = os.path.join("output", "streamlit")


def main():
    st.set_page_config(
        page_title="Black-Scholes Option Pricing",
        page_icon="📈",
        layout="wide",
    )

    st.title("Black-Scholes Option Pricing Dashboard")
    st.markdown(
        "Value European call and put options using live market data, compute Greeks, "
        "and estimate implied volatility."
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        ticker = st.text_input("Stock ticker", "AAPL")
        option_type = st.radio("Option type", ["Call", "Put"]).lower()

    with col2:
        strike = st.number_input("Strike price", value=207.5)
        days_to_maturity = st.number_input("Days to expiration", value=7, min_value=1)
        risk_free_rate_pct = st.number_input(
            "Risk-free rate (%)", value=5.0, help="Annualised rate."
        )

    with col3:
        market_price = st.number_input("Market option price", value=22.25)
        start_date = st.date_input(
            "Historical volatility start date", datetime(2023, 1, 1)
        )
        end_date = st.date_input("Historical volatility end date", datetime.today())

    if not st.button("Calculate", type="primary"):
        st.markdown("---")
        st.caption(
            "For educational purposes only. Not intended as trading or investment advice."
        )
        return

    time_to_maturity = days_to_maturity / 365.0
    risk_free_rate = risk_free_rate_pct / 100.0

    with st.spinner("Fetching market data and running Black-Scholes..."):
        data_handler = DataHandler(ticker)
        stock_price = data_handler.get_stock_data()
        if stock_price is None:
            st.error("Could not fetch stock price.")
            return

        sigma = data_handler.calculate_historical_volatility(
            start_date.strftime("%Y-%m-%d"),
            end_date.strftime("%Y-%m-%d"),
        )
        if sigma is None:
            st.error("Could not calculate historical volatility.")
            return

        model = BlackScholesModel(
            stock_price,
            strike,
            time_to_maturity,
            risk_free_rate,
            sigma,
            option_type,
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

        os.makedirs(OUTPUT_FOLDER, exist_ok=True)
        ResultsHandler(
            ticker,
            OUTPUT_FOLDER,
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
            start_date.strftime("%Y-%m-%d"),
            end_date.strftime("%Y-%m-%d"),
        ).generate_report()

        OptionPlots(option_type, ticker, OUTPUT_FOLDER).plot_option_price_vs_stock_price(
            stock_price, strike, time_to_maturity, risk_free_rate, sigma
        )

    st.success(f"Current stock price: ${stock_price:.2f}")

    metric_cols = st.columns(3)
    metric_cols[0].metric("Black-Scholes price", f"${bs_price:.2f}")
    metric_cols[1].metric("Historical volatility", f"{sigma:.2%}")
    metric_cols[2].metric(
        "Implied volatility",
        f"{implied_vol:.2%}" if implied_vol is not None else "N/A",
    )

    greek_cols = st.columns(5)
    greek_cols[0].metric("Delta", f"{delta:.4f}")
    greek_cols[1].metric("Gamma", f"{gamma:.4f}")
    greek_cols[2].metric("Vega", f"{vega:.4f}")
    greek_cols[3].metric("Theta", f"{theta:.4f}")
    greek_cols[4].metric("Rho", f"{rho:.4f}")

    s_range = np.linspace(stock_price * 0.8, stock_price * 1.2, 100)
    strikes = [strike, strike * 1.1, strike * 0.9]
    figure = go.Figure()
    for k in strikes:
        prices = [
            BlackScholesModel(s, k, time_to_maturity, risk_free_rate, sigma, option_type).price()
            for s in s_range
        ]
        figure.add_trace(
            go.Scatter(x=s_range, y=prices, mode="lines", name=f"Strike {k:.2f}")
        )

    figure.update_layout(
        title="Black-Scholes price vs stock price",
        xaxis_title="Stock price (USD)",
        yaxis_title="Option price (USD)",
    )
    st.plotly_chart(figure, use_container_width=True)

    plot_path = os.path.join(OUTPUT_FOLDER, "option_price_vs_stock_price.png")
    if os.path.exists(plot_path):
        st.image(plot_path, caption="Option price vs stock price")

    st.markdown("---")
    st.caption(
        "For educational purposes only. Not intended as trading or investment advice."
    )


if __name__ == "__main__":
    main()
