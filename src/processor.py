"""Processor module for financial data handling."""
import os
import pandas as pd


def resample_monthly(df):
    """Aggregates daily data into monthly OHLCV."""
    monthly = (
        df.set_index('date')
        .groupby('ticker')
        .resample('ME')
        .agg(
            open=('open', 'first'),
            high=('high', 'max'),
            low=('low', 'min'),
            close=('close', 'last'),
            volume=('volume', 'sum')
        )
        .reset_index()
    )
    return monthly

def calculate_manual_indicators(group):
    """Calculates SMA and EMA using exact manual formulas."""
    close = group['close']

    # Manual SMA
    # Formula: Sum of closing prices (over 'N' periods) / N
    group['SMA_10'] = close.rolling(window=10).sum() / 10
    group['SMA_20'] = close.rolling(window=20).sum() / 20

    # Manual EMA
    # Step 1: Multiplier = 2 / (N + 1)
    m10 = 2 / (10 + 1)
    m20 = 2 / (20 + 1)

    # Initialize EMA columns with NaN
    group['EMA_10'] = float('nan')
    group['EMA_20'] = float('nan')

    # Recursive Logic
    # Note: For the first EMA, we use the SMA as the "Previous Day's EMA"
    # because EMA needs a starting point.

    # Manual calculation for EMA_10
    ema_10_values = []
    current_ema_10 = None

    for i in range(len(close)):
        price = close.iloc[i]
        sma_10 = group['SMA_10'].iloc[i]

        if current_ema_10 is None:
            # Seed the EMA: Use SMA once it becomes available
            if not pd.isna(sma_10):
                current_ema_10 = sma_10
            ema_10_values.append(current_ema_10)
        else:
            # Formula: (Current Price - Prev EMA) * Multiplier + Prev EMA
            current_ema_10 = (price - current_ema_10) * m10 + current_ema_10
            ema_10_values.append(current_ema_10)

    group['EMA_10'] = ema_10_values

    # Manual calculation for EMA_20
    ema_20_values = []
    current_ema_20 = None

    for i in range(len(close)):
        price = close.iloc[i]
        sma_20 = group['SMA_20'].iloc[i]

        if current_ema_20 is None:
            if not pd.isna(sma_20):
                current_ema_20 = sma_20
            ema_20_values.append(current_ema_20)
        else:
            current_ema_20 = (price - current_ema_20) * m20 + current_ema_20
            ema_20_values.append(current_ema_20)

    group['EMA_20'] = ema_20_values

    return group

def write_files(df, output_dir="output"):
    """Writes separate CSV files for each ticker."""
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    for ticker, group in df.groupby('ticker'):
        path = os.path.join(output_dir, f"result_{ticker}.csv")
        group.to_csv(path, index=False)
        print(f"File created: {path}")
