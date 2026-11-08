import sqlite3
import pandas as pd
import streamlit as st
from statsmodels.stats.proportion import proportions_ztest
from scipy.stats import mannwhitneyu

# Налаштування сторінки
st.set_page_title_page_config = st.set_page_config(
    page_title="Vita Analytics Hub",
    page_icon="💊",
    layout="wide"
)

st.title("💊 Vita: E-Commerce & A/B Testing Analytics Hub")
st.markdown("Інтерактивна панель моніторингу продуктових метрик, когорт та результатів експериментів.")

@st.cache_data
def load_data():
    conn = sqlite3.connect('vita_analytics.db')
    users = pd.read_sql('SELECT * FROM users', conn)
    orders = pd.read_sql('SELECT * FROM orders', conn)
    events = pd.read_sql('SELECT * FROM events', conn)
    subs = pd.read_sql('SELECT * FROM subscriptions', conn)
    conn.close()
    return users, orders, events, subs

df_users, df_orders, df_events, df_subs = load_data()

# sidebar
st.sidebar.header("Фільтри даних")
selected_source = st.sidebar.multiselect(
    "Джерело трафіку (Traffic Source)",
    options=df_users['traffic_source'].unique(),
    default=df_users['traffic_source'].unique()
)

filtered_users = df_users[df_users['traffic_source'].isin(selected_source)]
filtered_user_ids = filtered_users['user_id']

# kpi metrics
st.header("1. Загальні показники бізнесу (KPIs)")

total_users = len(filtered_users)
filtered_orders = df_orders[df_orders['user_id'].isin(filtered_user_ids)]
total_revenue = filtered_orders['amount'].sum()
aov = filtered_orders['amount'].mean() if len(filtered_orders) > 0 else 0

col1, col2, col3, col4 = st.columns(4)
col1.metric("Користувачів", f"{total_users:,}")
col2.metric("Загальна виручка", f"${total_revenue:,.2f}")
col3.metric("Середній чек (AOV)", f"${aov:.2f}")
col4.metric("Замовлень", f"{len(filtered_orders):,}")

st.divider()

# a/b
st.header("2. Результати A/B тестування (Control vs Treatment)")

purchasers = df_events[df_events['event_name'] == 'purchase']['user_id'].unique()
filtered_users['is_purchaser'] = filtered_users['user_id'].isin(purchasers).astype(int)
user_rev = filtered_orders.groupby('user_id')['amount'].sum().reset_index()
ab_analysis = filtered_users.merge(user_rev, on='user_id', how='left').fillna({'amount': 0})

control = ab_analysis[ab_analysis['ab_variant'] == 'control']
treatment = ab_analysis[ab_analysis['ab_variant'] == 'treatment']

# z-test
succ = [control['is_purchaser'].sum(), treatment['is_purchaser'].sum()]
nobs = [len(control), len(treatment)]
z_stat, p_val_cr = proportions_ztest(succ, nobs) if nobs[0] > 0 and nobs[1] > 0 else (0, 1)

cr_c = (succ[0] / nobs[0] * 100) if nobs[0] > 0 else 0
cr_t = (succ[1] / nobs[1] * 100) if nobs[1] > 0 else 0

col_ab1, col_ab2 = st.columns(2)

with col_ab1:
    st.subheader("Конверсія в покупку (CR)")
    st.write(f"**Control:** {cr_c:.2f}% | **Treatment:** {cr_t:.2f}%")
    st.write(f"**p-value:** `{p_val_cr:.4f}`")
    if p_val_cr < 0.05:
        st.success("Статистично значуща різниця на користь Treatment! 🎉")
    else:
        st.info("Різниця статнезначуща.")

# mann-whitney
stat_m, p_val_rev = mannwhitneyu(control['amount'], treatment['amount'], alternative='two-sided') if len(control) > 0 and len(treatment) > 0 else (0, 1)
arpu_c = control['amount'].mean()
arpu_t = treatment['amount'].mean()

with col_ab2:
    st.subheader("Середня виручка на користувача (ARPU)")
    st.write(f"**Control:** ${arpu_c:.2f} | **Treatment:** ${arpu_t:.2f}")
    st.write(f"**p-value:** `{p_val_rev:.4f}`")
    if p_val_rev < 0.05:
        st.success("Статистично значуща різниця у виручці! 💰")
    else:
        st.info("Різниця статнезначуща.")

st.divider()

# arpu per days
st.header("3. Динаміка виручки")
filtered_orders['order_date'] = pd.to_datetime(filtered_orders['order_date'])
daily_revenue = filtered_orders.groupby(filtered_orders['order_date'].dt.date)['amount'].sum().reset_index()
st.line_chart(daily_revenue.set_index('order_date'))