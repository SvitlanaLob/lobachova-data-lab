# Аналітична платформа магазину

## 1. Опис проєкту

Навчальний проєкт із побудови аналітичної платформи інтернет-магазину на базі Microsoft Fabric.

Платформа обробляє дані ShopDB, завантажує курси валют НБУ, формує аналітичні таблиці та забезпечує підготовку даних для Power BI.

Архітектура реалізована за принципом Medallion Architecture: Bronze → Silver → Gold.
## Архітектура рішення

```mermaid
flowchart TD
    A["PostgreSQL<br/>ShopDB: 17 tables"]
    B["NBU API<br/>USD and PLN"]

    C["lh_bronze<br/>Raw data"]
    D["lh_silver<br/>Cleaned data"]
    E["lh_gold<br/>6 dimensions + 2 facts"]
    F["Direct Lake<br/>sm_shop_analytics"]
    G["Power BI<br/>Analytics report"]

    A --> C
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G

    style A fill:#F0EAFF,stroke:#A78BFA
    style B fill:#F0EAFF,stroke:#A78BFA
    style C fill:#DBEAFE,stroke:#60A5FA
    style D fill:#DBEAFE,stroke:#60A5FA
    style E fill:#DBEAFE,stroke:#60A5FA
    style F fill:#D1FAE5,stroke:#34D399
    style G fill:#FEF3C7,stroke:#F59E0B
```
## 2. Технології

- Microsoft Fabric
- OneLake
- Fabric Lakehouse
- Apache Spark / PySpark
- Delta Lake
- Fabric Data Pipelines
- SQL
- Power BI Semantic Model
- Direct Lake

## 3. Архітектура

Джерела даних:
- ShopDB — 17 таблиць
- НБУ — курси USD та PLN

Потік обробки:

ShopDB + НБУ
    ↓
Bronze (lh_bronze)
    ↓
Silver (lh_silver)
    ↓
Gold (lh_gold)
    ↓
Semantic Model (sm_shop_analytics)
    ↓
Power BI

Оркестрація виконується головною pipeline:

pl_master
    ├── pl_bronze
    ├── pl_silver
    └── pl_gold

Pipeline запускаються послідовно, після успішного завершення попереднього етапу.

## 4. Bronze Layer

Lakehouse: `lh_bronze`

Bronze відповідає за первинне завантаження даних.

Реалізовано:
- завантаження 17 таблиць ShopDB;
- збереження курсів валют НБУ;
- керування завантаженням через таблицю `bronze_control`;
- реєстрацію результатів завантаження;
- використання pipeline `pl_bronze`.

Таблиця керування дозволяє визначати, які таблиці потрібно обробляти.

Основні компоненти:
- Lookup — отримання переліку таблиць;
- Filter — відбір активних таблиць;
- ForEach — послідовна обробка;
- Copy Data — завантаження даних;
- Notebook — оновлення інформації про виконання.

## 5. Silver Layer

Lakehouse: `lh_silver`

Silver призначений для підготовки очищених і структурованих даних.

Основні операції:
- очищення даних;
- приведення типів;
- підготовка таблиць для аналітики;
- перевірка зв'язків;
- оновлення Delta-таблиць через MERGE.

Основний Notebook: `nb_build_silver`

Pipeline: `pl_silver`

## 6. Gold Layer

Lakehouse: `lh_gold`

Gold містить аналітичні таблиці для побудови семантичної моделі.

### Таблиці вимірів

| Таблиця | Призначення |
|---|---|
| dim_date | Календар |
| dim_customer | Покупці |
| dim_product | Товари |
| dim_geography | Географічні дані |
| dim_carrier | Перевізники |
| dim_order_profile | Профілі замовлень |

### Таблиці фактів

| Таблиця | Призначення |
|---|---|
| fact_sales | Продажі на рівні позицій замовлень |
| fact_payments | Платежі та повернення коштів |

Основний Notebook: `nb_build_gold`

Pipeline: `pl_gold`

### Кількість записів

| Таблиця | Кількість |
|---|---:|
| dim_date | 732 |
| dim_customer | 173553 |
| dim_product | 2342 |
| dim_geography | 18762 |
| dim_carrier | 2 |
| dim_order_profile | 28 |
| fact_sales | 944516 |
| fact_payments | 762246 |

## 7. Схема «зірка»

Аналітична модель використовує таблиці фактів і вимірів.

Налаштовані зв'язки:

1. dim_date[date_key] → fact_sales[date_key]
2. dim_customer[customer_id] → fact_sales[customer_id]
3. dim_customer[customer_id] → fact_payments[customer_id]
4. dim_product[product_id] → fact_sales[product_id]
5. dim_order_profile[order_profile_key] → fact_sales[order_profile_key]

Кардинальність: один до багатьох (1:*).

Напрям фільтрації: від виміру до факту.

Таблиці dim_geography і dim_carrier присутні в Gold, але не мають прямих зв'язків із поточними таблицями фактів.

## 8. Перерахунок валют

У платформі використовуються валюти:

- UAH — Україна;
- PLN — Польща;
- USD — валюта аналітичної звітності.

Курси НБУ зберігаються в Silver.

Перерахунок UAH у USD:

amount_usd = amount_uah / usd_rate

Перерахунок PLN у USD:

amount_usd = amount_pln × pln_rate / usd_rate

Для розрахунків використовуються курси відповідної дати.

## 9. Семантична модель

Назва: `sm_shop_analytics`

Джерело: `lh_gold`

Модель створена для аналітичної роботи з даними Gold.

До моделі включено:
- 6 таблиць вимірів;
- 2 таблиці фактів.

Налаштовано 5 зв'язків між таблицями.

Для моделі передбачено використання Direct Lake.

## 10. Оркестрація

Головна pipeline: `pl_master`

Послідовність:

1. `pl_bronze`
2. `pl_silver`
3. `pl_gold`

Для виклику дочірніх pipeline використовується Invoke Pipeline.

Увімкнено Wait on completion.

Успішний повний запуск головної pipeline підтверджено 18 грудня 2026 року.

Усі три дочірні pipeline завершилися зі статусом Succeeded.

## 11. Прийняті технічні рішення

- Medallion Architecture для розділення етапів обробки.
- Delta Lake для зберігання аналітичних таблиць.
- MERGE для оновлення Silver і Gold.
- Таблиця керування для завантаження Bronze.
- Послідовна оркестрація Bronze → Silver → Gold.
- Окремі таблиці вимірів і фактів.
- Використання курсів НБУ для валютної аналітики.
- Семантична модель для підключення Power BI.

## 12. Перевірки якості

Виконувалися перевірки:
- кількості записів;
- унікальності ключів;
- відповідності замовлень і позицій;
- відповідності платежів і замовлень;
- наявності профілів замовлень;
- наявності валют;
- доступності курсів НБУ;
- коректності сум позицій замовлень.

Окремі приймальні тести, зокрема повторний запуск із порівнянням контрольних сум і ручна перевірка валютних перерахунків, потребують документального підтвердження.

## 13. Матеріали проєкту

До репозиторію додаються:

- README.md
- Експортовані Notebook у форматі .ipynb
- Визначення pipeline у форматі JSON
- Скріншот успішного виконання pl_master
- Скріншот схеми семантичної моделі
- Скріншот таблиці керування Bronze
- .gitignore

## 14. Результат

Побудовано багатошарову аналітичну платформу магазину в Microsoft Fabric.

Реалізовано завантаження, підготовку й аналітичне моделювання даних, а також автоматизовану оркестрацію трьох шарів.

Платформа містить 8 аналітичних таблиць Gold і семантичну модель для подальшої роботи з Power BI.
