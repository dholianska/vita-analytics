import sqlite3
import pandas as pd
import numpy as np

conn = sqlite3.connect('vita_analytics.db')
df_orders = pd.read_sql('SELECT * FROM orders', conn)

# iqr
Q1 = df_orders['amount'].quantile(0.25)
Q3 = df_orders['amount'].quantile(0.75)
IQR = Q3 - Q1

# limits
lower_bound = Q1 - 1.5 * IQR
upper_bound = Q3 + 1.5 * IQR

# outlies
df_orders_clean = df_orders[(df_orders['amount'] >= lower_bound) & (df_orders['amount'] <= upper_bound)]

print(f"середній чек до очищення (mean aov): ${df_orders['amount'].mean():.2f}")
print(f"медіанний чек (median): ${df_orders['amount'].median():.2f}")
print(f"середній чек після очищення викидів: ${df_orders_clean['amount'].mean():.2f}")