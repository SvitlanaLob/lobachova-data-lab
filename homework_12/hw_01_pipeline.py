# Завдання 1 — перший пайплайн

from datetime import datetime # імпортуємо клас для роботи з датами
from airflow.sdk import dag, task # підключаємо інструменти створення DAG і задач

# Вхідний набір даних із назвами магазинів та сумами продажів
SALES = [
    {"store": "Київ", "amount": 1200.0},
    {"store": "Львів", "amount": 850.5},
    {"store": "Одеса", "amount": 430.25},
    {"store": "Київ", "amount": 610.0},
]

@dag(
    dag_id="hw_01_pipeline", # ідентифікатор DAG у системі Airflow
    start_date=datetime(2025, 1, 1), # початкова дата для планування запусків
    schedule=None, # дозволяємо лише ручний запуск
    catchup=False, # вимикаємо виконання пропущених запусків
    tags=["homework"], # додаємо мітку для пошуку DAG
)
def hw_01_pipeline():

    @task # перетворюємо функцію на задачу Airflow
    def extract() -> list:
        """Отримує початкові дані та повідомляє кількість рядків"""
        print(len(SALES)) # показуємо кількість записів у наборі
        return SALES # передаємо список продажів наступній задачі

    @task # створюємо задачу для розрахунку показників
    def transform(sales) -> dict:
        """Обчислює загальну виручку, кількість магазинів і записів"""

        # Створюємо словник для накопичення результатів
        summary = {
            "total": 0,
            "stores": 0,
            "rows": 0
        }

        unique_stores = set() # множина для збереження унікальних магазинів

        # Послідовно опрацьовуємо кожен запис про продаж
        for sale in sales:
            summary["total"] += sale["amount"] # додаємо суму продажу
            unique_stores.add(sale["store"]) # запам'ятовуємо магазин
            summary["rows"] += 1 # збільшуємо лічильник записів

        # Підраховуємо кількість магазинів без повторень
        summary["stores"] = len(unique_stores)

        # Округлюємо підсумкову виручку до двох знаків
        summary["total"] = round(summary["total"], 2)

        return summary # повертаємо обчислені показники

    @task # визначаємо задачу відображення результатів
    def load(summary) -> None:
        """Виводить розраховані показники продажів"""

        # Друкуємо кожен показник разом із його значенням
        for key, value in summary.items():
            print(f"{key}: {value}")

    # Формуємо послідовність виконання extract → transform → load
    load(transform(extract()))


# Реєструємо DAG для відображення в інтерфейсі Airflow
hw_01_pipeline()
