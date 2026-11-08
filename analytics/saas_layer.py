import pandas as pd
import sqlite3

conn = sqlite3.connect('vita_analytics.db')
df_subs = pd.read_sql('SELECT * FROM subscriptions', conn)

plan_prices = {'basic_pack': 29.0, 'premium_pack': 59.0}
df_subs['monthly_revenue'] = df_subs['plan_type'].map(plan_prices)

# churn rate
total_subs = len(df_subs)
cancelled_subs = len(df_subs[df_subs['status'] == 'cancelled'])
churn_rate = cancelled_subs / total_subs if total_subs > 0 else 0

# arpu (arppu - per paying user)
arpu = df_subs['monthly_revenue'].mean()

# ltv
ltv = arpu / churn_rate if churn_rate > 0 else arpu * 12

print(f"arpu (щомісячний дохід з клієнта): ${arpu:.2f}")
print(f"churn rate (відтік): {churn_rate * 100:.1f}%")
print(f"орієнтовний LTV клієнта: ${ltv:.2f}")

conn.close()