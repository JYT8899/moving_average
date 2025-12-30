
#### Create moving average indicators for stock data 

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

def sma(data, window):
    """
    Calculate Simple Moving Average (SMA)
    
    Parameters:
    data (pd.Series): Series of stock prices
    window (int): The window size for calculating SMA
    
    Returns:
    pd.Series: Series containing the SMA values
    """
    sma = data.rolling(window=window).mean()
    return sma

def ema(data, window):
    """
    Calculate Exponential Moving Average (EMA)
    
    Parameters:
    data (pd.Series): Series of stock prices
    window (int): The window size for calculating EMA
    
    Returns:
    pd.Series: Series containing the EMA values
    """
    ema = data.ewm(span=window, adjust=False).mean()
    return ema

def wma(data, window):
    """
    Calculate Weighted Moving Average (WMA)
    
    Parameters:
    data (pd.Series): Series of stock prices
    window (int): The window size for calculating WMA
    
    Returns:
    pd.Series: Series containing the WMA values
    """
    weights = np.arange(1, window + 1)
    wma = data.rolling(window).apply(lambda prices: np.dot(prices, weights) / weights.sum(), raw=True)
    return wma

def dt_ema(data, window):
    """
    Calculate Double and Triple Exponential Moving Average (DEMA/TEMA)
    
    Parameters:
    data (pd.Series): Series of stock prices
    window (int): The window size for calculating DEMA/TEMA
    
    Returns:
    tuple: Series containing the DEMA and TEMA values
    """
    ema_ = ema(data, window)
    dema = 2 * ema_ - ema(ema_, window)
    tema = 3 * ema_ - 3 * ema(ema_, window) + ema(ema(ema_, window), window)
    return dema, tema

def ama(data, window, fast=2/(2+1), slow=2/(30+1)):
    """
    Calculate Adaptive Moving Average (AMA)
    
    Parameters:
    data (pd.Series): Series of stock prices
    window (int): The window size for calculating AMA
    fast (float): Fast smoothing constant
    slow (float): Slow smoothing constant
    
    Returns:
    pd.Series: Series containing the AMA values
    """
    ama = pd.Series(index=data.index, dtype='float64')
    ama.iloc[window - 1] = data.iloc[:window].mean()
    
    for i in range(window, len(data)):
        change = abs(data.iloc[i] - data.iloc[i - window])
        volatility = data.iloc[i - window + 1:i + 1].diff().abs().sum()
        er = change / volatility if volatility != 0 else 0
        sc = (er * (fast - slow) + slow) ** 2
        ama.iloc[i] = ama.iloc[i - 1] + sc * (data.iloc[i] - ama.iloc[i - 1])
    
    return ama

def slope(data, window):
    """
    Calculate the slope of the moving average
    
    Parameters:
    data (pd.Series): Series of stock prices
    window (int): The window size for calculating the slope
    
    Returns:
    pd.Series: Series containing the slope values
    """
    slope = data.diff(window) / window
    return slope

def distance(data, moving_average):
    """
    Calculate the distance between the price and its moving average
    
    Parameters:
    data (pd.Series): Series of stock prices
    moving_average (pd.Series): Series of moving average values
    
    Returns:
    pd.Series: Series containing the distance values
    """
    distance = data - moving_average
    return distance

def curvature(data, window):
    """
    Calculate the curvature of the moving average
    
    Parameters:
    data (pd.Series): Series of stock prices
    window (int): The window size for calculating the curvature
    
    Returns:
    pd.Series: Series containing the curvature values
    """
    first_derivative = data.diff()
    second_derivative = first_derivative.diff()
    curvature = second_derivative / (1 + first_derivative ** 2) ** 1.5
    return curvature

def crossovers(data, moving_average):
    """
    Identify crossover points between price and moving average
    
    Parameters:
    data (pd.Series): Series of stock prices
    moving_average (pd.Series): Series of moving average values
    
    Returns:
    pd.Series: Series containing crossover signals (1 for upward crossover, -1 for downward crossover, 0 otherwise)
    """
    crossover = pd.Series(index=data.index, dtype='int')
    crossover[(data > moving_average) & (data.shift(1) <= moving_average.shift(1))] = 1
    crossover[(data < moving_average) & (data.shift(1) >= moving_average.shift(1))] = -1
    crossover.fillna(0, inplace=True)
    return crossover

def spread(data, moving_average):
    """
    Calculate the spread between price and moving average as a percentage
    
    Parameters:
    data (pd.Series): Series of stock prices
    moving_average (pd.Series): Series of moving average values
    
    Returns:
    pd.Series: Series containing the spread values as percentages
    """
    spread = (data - moving_average) / moving_average * 100
    return spread

def regime(data, moving_average):
    """
    Determine the regime based on price and moving average
    
    Parameters:
    data (pd.Series): Series of stock prices
    moving_average (pd.Series): Series of moving average values
    
    Returns:
    pd.Series: Series containing regime signals (1 for above MA, -1 for below MA)
    """
    regime = pd.Series(index=data.index, dtype='int')
    regime[data > moving_average] = 1
    regime[data < moving_average] = -1
    regime.fillna(0, inplace=True)
    return regime

# Add moving average indicators to a DataFrame

def add_moving_averages(df, price_column='close', windows=[20, 50, 100]):
    """
    Add moving average indicators (SMA, EMA, WMA) to the DataFrame
    
    Parameters:
    df (pd.DataFrame): DataFrame containing stock prices
    price_column (str): The column name for stock prices
    windows (list): List of window sizes for calculating moving averages
    
    Returns:
    pd.DataFrame: DataFrame with added moving average columns
    """
    for window in windows:
        df[f'SMA_{window}'] = sma(df[price_column], window)
        df[f'EMA_{window}'] = ema(df[price_column], window)
        df[f'WMA_{window}'] = wma(df[price_column], window)
        df[f'DEMA_{window}'], df[f'TEMA_{window}'] = dt_ema(df[price_column], window)
        df[f'AMA_{window}'] = ama(df[price_column], window)

        df[f'Slope_{window}'] = slope(df[price_column], window)

       """  for name in ['EMA', 'SMA', 'WMA', 'DEMA', 'TEMA', 'AMA']:
            df[f'Distance_{name}_{window}'] = distance(df[price_column], df[f'{name}_{window}'])
            df[f'Curvature_{name}_{window}'] = curvature(df[f'{name}_{window}'], window)
            df[f'Crossover_{name}_{window}'] = crossovers(df[price_column], df[f'{name}_{window}'])
            df[f'Spread_{name}_{window}'] = spread(df[price_column], df[f'{name}_{window}'])
            df[f'Regime_{name}_{window}'] = regime(df[price_column], df[f'{name}_{window}']) """
    
    return df

# plotting function 

def plot_moving_averages(df, date_column='date', price_column='close', windows=[20, 50, 100]):
    """
    Docstring for plot_moving_averages
    
    :param df: Description
    :param date_column: Description
    :param price_column: Description
    :param windows: Description
    """
    color_palette = sns.color_palette("husl", 8)

    names = list(df.columns[11:])
    for name in names:
        plt.figure(figsize=(14, 8))
        plt.plot(df['date'], df['close'], label='Close Price', color=color_palette[0])
        for i, window in enumerate(windows):
            # Simple Moving Average
            plt.plot(df['date'], df[f'{name}_{window}'], label=f'{name} {window}', color=color_palette[(i + 1) % len(color_palette)])
            plt.title(f'Moving Averages for AAPL - {name}')
            plt.xlabel('Date')
            plt.ylabel('Price')
            plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
            plt.tight_layout()
        plt.show()
