# Завдання 3 — паралельне виконання задач

from datetime import datetime  # для встановлення початкової дати
from airflow.sdk import dag, task  # інструменти для створення DAG і задач


@dag(
    dag_id="hw_03_parallel",  # назва DAG у системі Airflow
    start_date=datetime(2025, 1, 1),  # початкова дата запусків
    schedule=None,  # запуск виконується вручну
    catchup=False,  # не запускати пропущені виконання
    tags=["homework"],  # категорія домашнього завдання
)
def hw_03_parallel():

    # Перша задача повідомляє про початок роботи
    @task
    def start() -> None:
        print("Запускаємо процес обробки даних")

    # Завантажуємо умовні дані про продажі
    @task
    def load_sales() -> int:
        sales_value = 1200
        print(f"Отримано дані продажів: {sales_value}")
        return sales_value

    # Отримуємо кількість магазинів
    @task
    def load_stores() -> int:
        stores_count = 15
        print(f"Завантажено інформацію про магазини: {stores_count}")
        return stores_count

    # Завантажуємо інформацію про товари
    @task
    def load_products() -> int:
        products_count = 340
        print(f"Отримано кількість товарів: {products_count}")
        return products_count

    # Об'єднуємо результати трьох незалежних задач
    @task
    def summarize(sales_result, stores_count, products_count) -> None:
        total = sales_result + stores_count + products_count
        print(f"Загальна сума отриманих значень: {total}")

    # Створюємо початкову задачу
    start_task = start()

    # Формуємо три незалежні задачі завантаження
    sales_result = load_sales()
    stores_count = load_stores()
    products_count = load_products()

    # Після старту запускаємо три паралельні гілки
    start_task >> [sales_result, stores_count, products_count]

    # Підсумкова задача очікує завершення всіх трьох завантажень
    summarize(sales_result, stores_count, products_count)


hw_03_parallel()  # додаємо DAG до списку Airflow
