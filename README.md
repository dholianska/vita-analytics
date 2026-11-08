# 💊 Vita-Commerce Analytics Engine

> Комплексна система продуктової та SaaS-аналітики для вигаданого e-commerce магазину вітамінів і біодобавок. Проєкт створено для демонстрації навичок роботи з даними, побудови когортних моделей, аналізу метрик утримання, A/B-тестування та бізнес-показників.

---

## Архітектура проєкту та структура даних

Проєкт побудований на базі Python, SQLite та аналітичних бібліотек (Pandas, NumPy, SciPy, Statsmodels, Matplotlib, Seaborn, Streamlit). База даних симулює повний життєвий цикл користувача: від первинного візиту до оформлення підписки (SaaS-шар) та участі в A/B-експерименті.

```text
vita-commerce/
│
├── analytics/
│   ├── iqr.py                  # Статистична обробка та очищення даних (фільтрація аномалій методом IQR)
│   ├── retention_rate.py       # Когортний аналіз та теплова карта (Retention Matrix)
│   ├── saas_layer.py           # Ключові SaaS-метрики (ARPU, Churn Rate, LTV)
│   ├── hypothesis_testing.py   # Частотне A/B-тестування (Z-test для CR, Mann-Whitney U-test для ARPU)
│   └── bayesian_testing.py     # Баєсівське A/B-тестування (Beta-Binomial, Monte Carlo, Bootstrap)
│
├── app/
│   └── app.py                  # Інтерактивний дашборд на Streamlit (BI-шар)
│
├── src/
│   └── generate_data.py        # Генератор синтетичних даних (5000+ користувачів, події, замовлення, підписки)
│
├── main.py                     # Головний файл оркестрації: генерація БД та меню інструментів аналізу
└── vita_analytics.db           # SQLite база даних (таблиці: users, events, orders, subscriptions)
```

---

## Можливості

| Модуль | Що робить | Методи |
|---|---|---|
| `iqr.py` | Виявляє аномальні замовлення та порівнює середній чек до й після очищення | IQR (Q1 − 1.5·IQR, Q3 + 1.5·IQR), mean / median AOV |
| `retention_rate.py` | Будує когортну матрицю утримання та візуалізує її теплою картою | Когортний аналіз, heatmap |
| `saas_layer.py` | Рахує щомісячний дохід з клієнта, відтік та LTV підписників | ARPU (ARPPU), Churn Rate, LTV |
| `hypothesis_testing.py` | Перевіряє, чи відрізняються Control і Treatment за конверсією та виручкою | Z-test (CR), Mann-Whitney U-test (ARPU) |
| `bayesian_testing.py` | Оцінює ймовірність того, що Treatment кращий, та очікуваний приріст (lift) | Beta-Binomial, Monte Carlo (100 000 семплів), Bootstrap (10 000 ітерацій) |
| `app.py` | Інтерактивна панель з KPI, фільтром за джерелом трафіку, результатами A/B-тесту та динамікою виручки | Streamlit |

### A/B-тестування: два підходи

- **Частотний** (`hypothesis_testing.py`) — відповідає на питання «чи статистично значуща різниця?» через p-value (поріг 0.05). Z-test застосовується до конверсії, а U-test Манна-Вітні — до виручки на користувача, бо розподіл виручки несиметричний.
- **Баєсівський** (`bayesian_testing.py`) — відповідає на питання «з якою ймовірністю Treatment кращий і наскільки?». Для конверсії використано слабкоінформативний prior Beta(1, 1), для ARPU — bootstrap-симуляцію апостеріорного розподілу середнього. Результат зручніший для бізнес-рішень, ніж p-value.

### Дашборд (Streamlit)

Дашборд містить три блоки:
1. **KPI** — кількість користувачів, загальна виручка, середній чек (AOV), кількість замовлень.
2. **A/B-тест** — конверсія та ARPU для Control і Treatment із p-value (Z-test та Mann-Whitney).
3. **Динаміка виручки** — графік денної виручки.

Бічна панель дозволяє фільтрувати дані за джерелом трафіку (`google_ads`, `instagram`, `organic`, `referral`).

---

## 🚀 Запуск

1. Встановіть залежності:

```bash
pip install pandas numpy scipy statsmodels matplotlib seaborn streamlit
```

2. Запустіть головний файл. Він згенерує базу даних і відкриє меню:

```bash
python main.py
```

Меню інструментів аналізу:

```text
1. iqr (outliers + aov)
2. retention rate (cohort)
3. saas layer (arpu, ltv, churn rate)
4. statistic hypothesis a/b testing (z-test, u-test)
5. bayesian a/b testing (business logic instead of p-value)
6. exit
```

3. Запустіть інтерактивний дашборд (із кореня проєкту, щоб підхопилась `vita_analytics.db`):

```bash
streamlit run app/app.py
```

> ⚠️ Усі скрипти відкривають `vita_analytics.db` за відносним шляхом, тому запускайте їх із кореневої папки проєкту.