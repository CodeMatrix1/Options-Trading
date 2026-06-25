import numpy as np
import yfinance as yf


class DataHandler:
    def __init__(self, ticker: str):
        self.ticker = ticker
        self.data = None
        self.S = None

    def _flatten_columns(self, df):
        if hasattr(df.columns, "levels"):
            df.columns = df.columns.get_level_values(0)
        return df

    def get_stock_data(self) -> float | None:
        """Fetch the latest stock price from Yahoo Finance."""
        try:
            self.data = yf.download(
                self.ticker, period="1d", auto_adjust=True, progress=False
            )
            if self.data.empty:
                raise ValueError("No data found for the given ticker.")

            self.data = self._flatten_columns(self.data)

            if "Close" in self.data.columns and not self.data["Close"].empty:
                self.S = float(self.data["Close"].iloc[-1])
                return self.S

            raise ValueError("Close data is not available.")
        except Exception as e:
            print(f"Error fetching stock data: {e}")
            return None

    def calculate_historical_volatility(
        self, start_date: str, end_date: str
    ) -> float | None:
        """Calculate annualised historical volatility from daily returns."""
        try:
            self.data = yf.download(
                self.ticker,
                start=start_date,
                end=end_date,
                auto_adjust=True,
                progress=False,
            )
            if self.data.empty:
                raise ValueError("No data found for the given ticker.")

            self.data = self._flatten_columns(self.data)

            if "Close" in self.data.columns and not self.data["Close"].empty:
                returns = self.data["Close"].pct_change()
                return float(returns.std() * np.sqrt(252))

            raise ValueError("Close data is not available.")
        except Exception as e:
            print(f"Error fetching stock data: {e}")
            return None
