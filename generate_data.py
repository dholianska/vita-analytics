import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import random
import sqlite3

np.random.seed(42)
random.seed(42)

NUM_USERS = 5000
START_DATE = datetime(2026, 1, 1)
END_DATE = datetime(2026, 9, 30)

user_ids = np.arange(1, NUM_USERS + 1)
signup_dates = [START_DATE + timedelta(days=int(np.random.exponential(scale=30))) for _ in range(NUM_USERS)]
traffic_sources = np.random.choice(['google_ads', 'instagram', 'organic', 'referral'], size=NUM_USERS, p=[0.4, 0.3, 0.2, 0.1])
devices = np.random.choice(['mobile_ios', 'mobile_android', 'desktop'], size=NUM_USERS, p=[0.5, 0.3, 0.2])
ab_variants = np.random.choice(['control', 'treatment'], size=NUM_USERS, p=[0.5, 0.5])

df_users = pd.DataFrame({
    'user_id': user_ids,
    'signup_date': signup_dates,
    'traffic_source': traffic_sources,
    'device_type': devices,
    'ab_variant': ab_variants
})

events = []
orders = []
subscriptions = []

event_id_counter = 1
order_id_counter = 1
sub_id_counter = 1

for idx, row in df_users.iterrows():
    u_id = row['user_id']
    base_time = row['signup_date']
    variant = row['ab_variant']
    
    p_quiz = 0.70 if variant == 'control' else 0.75
    p_cart = 0.40 if variant == 'control' else 0.45
    p_purchase = 0.20 if variant == 'control' else 0.24
    p_sub = 0.10 if variant == 'control' else 0.14

    # подія 1: page_view
    events.append({'event_id': event_id_counter, 'user_id': u_id, 'event_name': 'page_view', 'timestamp': base_time})
    event_id_counter += 1

    # подія 2: quiz_complete
    if np.random.rand() < p_quiz:
        quiz_time = base_time + timedelta(minutes=random.randint(2, 5))
        events.append({'event_id': event_id_counter, 'user_id': u_id, 'event_name': 'quiz_complete', 'timestamp': quiz_time})
        event_id_counter += 1

        # подія 3: add_to_cart
        if np.random.rand() < p_cart:
            cart_time = quiz_time + timedelta(minutes=random.randint(1, 3))
            events.append({'event_id': event_id_counter, 'user_id': u_id, 'event_name': 'add_to_cart', 'timestamp': cart_time})
            event_id_counter += 1

            # подія 4: purchase (разова покупка)
            if np.random.rand() < p_purchase:
                purchase_time = cart_time + timedelta(minutes=random.randint(2, 10))
                events.append({'event_id': event_id_counter, 'user_id': u_id, 'event_name': 'purchase', 'timestamp': purchase_time})
                event_id_counter += 1
                
                # лог покупки
                amount = round(float(np.random.lognormal(mean=3.5, sigma=0.4)), 2)
                orders.append({'order_id': order_id_counter, 'user_id': u_id, 'amount': amount, 'order_date': purchase_time})
                order_id_counter += 1

                # подія 5: SaaS
                if np.random.rand() < p_sub:
                    plan = 'premium_pack' if amount > 50 else 'basic_pack'
                    duration_days = int(np.random.exponential(scale=90)) + 30
                    cancel_date = purchase_time.date() + timedelta(days=duration_days)
                    is_active = cancel_date > datetime.now().date()
                    
                    subscriptions.append({
                        'subscription_id': sub_id_counter,
                        'user_id': u_id,
                        'plan_type': plan,
                        'start_date': purchase_time.date(),
                        'status': 'active' if is_active else 'cancelled',
                        'cancellation_date': None if is_active else cancel_date
                    })
                    sub_id_counter += 1

    # Симуляція повернення користувача у наступні місяці (для Retention)
    current_month = (base_time.replace(day=1) + pd.DateOffset(months=1))
    retention_prob = 0.50 if variant == 'control' else 0.58 
    
    while current_month <= END_DATE:
        if np.random.rand() < retention_prob:
            days_in_month = (current_month + pd.DateOffset(months=1) - pd.DateOffset(days=1)).day
            random_day = random.randint(1, days_in_month)
            event_time = current_month + timedelta(days=random_day - 1, hours=random.randint(8, 20))
            
            if event_time <= END_DATE:
                events.append({
                    'event_id': event_id_counter, 
                    'user_id': u_id, 
                    'event_name': 'page_view', 
                    'timestamp': event_time
                })
                event_id_counter += 1
                
        retention_prob *= 0.70 
        current_month += pd.DateOffset(months=1)

df_events = pd.DataFrame(events)
df_orders = pd.DataFrame(orders)
df_subs = pd.DataFrame(subscriptions)

print(f"users generated: {len(df_users)}")
print(f"events generated: {len(df_events)}")
print(f"orders generated: {len(df_orders)}")
print(f"subscriptions generated: {len(df_subs)}")

conn = sqlite3.connect('vita_analytics.db')

df_users.to_sql('users', conn, if_exists='replace', index=False)
df_events.to_sql('events', conn, if_exists='replace', index=False)
df_orders.to_sql('orders', conn, if_exists='replace', index=False)
df_subs.to_sql('subscriptions', conn, if_exists='replace', index=False)

conn.close()