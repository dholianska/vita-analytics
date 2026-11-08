import sqlite3
import pandas as pd
import numpy as np
from scipy.stats import beta

# 1. Підключення та підготовка даних
conn = sqlite3.connect('vita_analytics.db')
df_users = pd.read_sql('SELECT * FROM users', conn)
df_orders = pd.read_sql('SELECT * FROM orders', conn)
df_events = pd.read_sql('SELECT * FROM events', conn)
conn.close()

# Отримуємо конверсії
purchasers = df_events[df_events['event_name'] == 'purchase']['user_id'].unique()
df_users['is_purchaser'] = df_users['user_id'].isin(purchasers).astype(int)

# Отримуємо ARPU
user_revenue = df_orders.groupby('user_id')['amount'].sum().reset_index()
df_analysis = df_users.merge(user_revenue, on='user_id', how='left').fillna({'amount': 0})

control = df_analysis[df_analysis['ab_variant'] == 'control']
treatment = df_analysis[df_analysis['ab_variant'] == 'treatment']

# --- 1. БАЄСІВСЬКИЙ АНАЛІЗ КОНВЕРСІЇ (Beta-Binomial Model) ---
# Апріорні параметри (Prior) — слабкоінформативний Beta(1, 1)
alpha_prior = 1
beta_prior = 1

# Дані конверсій
c_purchases = control['is_purchaser'].sum()
c_total = len(control)

t_purchases = treatment['is_purchaser'].sum()
t_total = len(treatment)

# Оновлення параметрів (Posterior Beta Distribution)
alpha_c, beta_c = alpha_prior + c_purchases, beta_prior + (c_total - c_purchases)
alpha_t, beta_t = alpha_prior + t_purchases, beta_prior + (t_total - t_purchases)

# Симуляція Монте-Карло (100,000 семплів з Beta-розподілу)
n_samples = 100_000
samples_c = np.random.beta(alpha_c, beta_c, n_samples)
samples_t = np.random.beta(alpha_t, beta_t, n_samples)

# Розрахунок ймовірності того, що Treatment кращий за Control
prob_t_better_cr = (samples_t > samples_c).mean()
expected_lift_cr = ((samples_t - samples_c) / samples_c).mean() * 100

print("--- 1. БАЄСІВСЬКИЙ АНАЛІЗ КОНВЕРСІЇ (CR) ---")
print(f"Control CR (mean posterior): {samples_c.mean()*100:.2f}%")
print(f"Treatment CR (mean posterior): {samples_t.mean()*100:.2f}%")
print(f"Імовірність того, що Treatment кращий: {prob_t_better_cr * 100:.2f}%")
print(f"Очікуваний приріст (Lift): {expected_lift_cr:+.2f}%\n")


# --- 2. БАЄСІВСЬКИЙ АНАЛІЗ ARPU (Bootstrap Simulation) ---
# Використовуємо Bootstrap для отримання апостеріорного розподілу середньої виручки
samples_arpu_c = [np.random.choice(control['amount'], size=len(control), replace=True).mean() for _ in range(10_000)]
samples_arpu_t = [np.random.choice(treatment['amount'], size=len(treatment), replace=True).mean() for _ in range(10_000)]

samples_arpu_c = np.array(samples_arpu_c)
samples_arpu_t = np.array(samples_arpu_t)

prob_t_better_arpu = (samples_arpu_t > samples_arpu_c).mean()
expected_lift_arpu = ((samples_arpu_t - samples_arpu_c) / samples_arpu_c).mean() * 100

print("--- 2. БАЄСІВСЬКИЙ АНАЛІЗ ARPU ---")
print(f"Control ARPU (posterior mean): ${samples_arpu_c.mean():.2f}")
print(f"Treatment ARPU (posterior mean): ${samples_arpu_t.mean():.2f}")
print(f"Імовірність того, що Treatment дає вищий ARPU: {prob_t_better_arpu * 100:.2f}%")
print(f"Очікуваний приріст ARPU (Lift): {expected_lift_arpu:+.2f}%")