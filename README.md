# Black-Scholes Option Pricing

Built a Black-Scholes option pricing dashboard using market data to value European call and put options.

- Computes Greeks (Delta, Gamma, Vega, Theta, Rho) and estimates implied volatility using numerical methods.

## Features

- Fetches live stock prices and historical volatility via Yahoo Finance (`yfinance`)
- Prices European call and put options with the Black-Scholes model
- Calculates option Greeks and implied volatility (Newton-Raphson, bisection, Brent)
- Generates pricing reports and option-price sensitivity charts

## Project structure

```
.
├── app.py                 # Streamlit dashboard
├── requirements.txt
├── output/                # Generated reports and plots
└── src/
    ├── data.py            # Market data handling
    ├── models.py          # Black-Scholes pricing
    ├── greeks_volatility.py
    ├── plots.py
    ├── results.py
    └── main.py            # CLI entry point
```

## Setup

Use Python 3.11, 3.12, or 3.13.

```bash
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS/Linux
pip install -r requirements.txt
```

## Run the dashboard

```bash
streamlit run app.py
```

Open http://localhost:8501.

## Run from the command line

```bash
python src/main.py
```

## Outputs

- `output/streamlit/options_report.txt` — pricing report with Greeks and IV
- `output/streamlit/option_price_vs_stock_price.png` — sensitivity chart

## Disclaimer

This project is for educational purposes only and should not be used for trading without further validation.
