import pandas as pd
import sqlite3
import matplotlib.pyplot as plt
import seaborn as sns

conn = sqlite3.connect('vita_analytics.db')
df_users = pd.read_sql('SELECT * FROM users', conn)
df_events = pd.read_sql('SELECT * FROM events', conn)

df_users['signup_date'] = pd.to_datetime(df_users['signup_date'])
df_events['timestamp'] = pd.to_datetime(df_events['timestamp'])

# inner join (sql analog)
df_merged = df_events.merge(df_users[['user_id', 'signup_date']], on='user_id')
df_merged['cohort_month'] = df_merged['signup_date'].dt.to_period('M')
df_merged['event_month'] = df_merged['timestamp'].dt.to_period('M')

df_merged['period_number'] = (df_merged['event_month'] - df_merged['cohort_month']).apply(lambda x: x.n)

# pivot table -> cohort matrix
cohort_pivot = df_merged.pivot_table(
    index='cohort_month',
    columns='period_number',
    values='user_id',
    aggfunc=pd.Series.nunique
)

# (period 0) -> percentage
cohort_size = cohort_pivot.iloc[:, 0]
retention_matrix = cohort_pivot.divide(cohort_size, axis=0) * 100
print("retenion rate matrix (%):\n", retention_matrix.round(1))

plt.figure(figsize=(10, 6))

sns.heatmap(
    retention_matrix, 
    annot=True,          
    fmt=".1f",           
    cmap="YlGnBu",       
    vmax=100,            
    cbar_kws={'label': 'retention rate (%)'}
)

plt.title('когортний аналіз: retention rate користувачів', fontsize=14, pad=15)
plt.ylabel('місяць когорти (реєстрації)', fontsize=12)
plt.xlabel('порядковий місяць життя (period number)', fontsize=12)

plt.show()