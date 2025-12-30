
#### Using the helper functions from ma_utils to implement moving average calculations
#### Then implementing the result into a machine learning model for stock price prediction

import pandas as pd
import psycopg2 as psy

from utils.ma_utils import add_moving_averages, plot_moving_averages 

# Henter data fra postgres databasen
conn = psy.connect(database='prod', host='localhost', port='5432')

query = """
SELECT *
FROM stock_per_day
WHERE date BETWEEN current_date - 365 AND current_date;
"""

df = pd.read_sql(query, conn)
df_aapl = df[df['symbol'] == 'AAPL'].sort_values(by='date', ascending=True)

# Legger til moving avergage indikatorer
windows = list(range(10, 101, 10))
df_aapl = add_moving_averages(df_aapl, price_column='close', windows=windows)

# Visularing av moving avergages med seperat legend plot

plot_moving_averages(df_aapl, date_column='date', price_column='close', windows=windows)
