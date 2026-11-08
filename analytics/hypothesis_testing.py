import sqlite3
import pandas as pd
from statsmodels.stats.proportion import proportions_ztest
from scipy.stats import mannwhitneyu

conn = sqlite3.connect('vita_analytics.db')
df_users = pd.read_sql('SELECT * FROM users', conn)
df_orders = pd.read_sql('SELECT * FROM orders', conn)
df_events = pd.read_sql('SELECT * FROM events', conn)
conn.close()

# cr
purchasers = df_events[df_events['event_name'] == 'purchase']['user_id'].unique()
df_users['is_purchaser'] = df_users['user_id'].isin(purchasers).astype(int)

# arpu
user_revenue = df_orders.groupby('user_id')['amount'].sum().reset_index()
df_analysis = df_users.merge(user_revenue, on='user_id', how='left').fillna({'amount': 0})

# control / treatment
control = df_analysis[df_analysis['ab_variant'] == 'control']
treatment = df_analysis[df_analysis['ab_variant'] == 'treatment']

print(f"Control size: {len(control)}, Treatment size: {len(treatment)}")


# cr test -> z-test
successes = [control['is_purchaser'].sum(), treatment['is_purchaser'].sum()]
nobs = [len(control), len(treatment)]

z_stat, p_value_cr = proportions_ztest(successes, nobs)

cr_control = successes[0] / nobs[0] * 100
cr_treatment = successes[1] / nobs[1] * 100

print(f"\n--- 1. КОНВЕРСІЯ В ПОКУПКУ (Z-test) ---")
print(f"Control CR: {cr_control:.2f}% | Treatment CR: {cr_treatment:.2f}%")
print(f"Z-statistic: {z_stat:.4f} | p-value: {p_value_cr:.5f}")
if p_value_cr < 0.05:
    print("Результат статзначущий! Різниця в конверсіях не випадкова (альтернативна гіпотеза підтверджена).")
else:
    print("Статистично значущої різниці немає (нульова гіпотеза не відхилена).")


# arpu test -> u-test (mann-whitney)
stat, p_value_rev = mannwhitneyu(control['amount'], treatment['amount'], alternative='two-sided')

mean_rev_control = control['amount'].mean()
mean_rev_treatment = treatment['amount'].mean()

print(f"\n--- 2. СЕРЕДНЯ ВИРУЧКА НА КОРИСТУВАЧА ARPU (Mann-Whitney U test) ---")
print(f"Control ARPU: ${mean_rev_control:.2f} | Treatment ARPU: ${mean_rev_treatment:.2f}")
print(f"U-statistic: {stat:.4f} | p-value: {p_value_rev:.5f}")
if p_value_rev < 0.05:
    print("Статзначуща різниця у виручці між групами підтверджена!")
else:
    print("Різниця у виручці статнезначуща.")