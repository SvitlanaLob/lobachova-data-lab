# Завдання 6 — розгалуження виконання задач

from datetime import datetime  # для встановлення початкової дати
from airflow.sdk import dag, task  # інструменти створення DAG і задач


@dag(
    dag_id="hw_06_branch",  # назва DAG в Airflow
    start_date=datetime(2025, 1, 1),  # початкова дата запусків
    schedule=None,  # запуск тільки вручну
    catchup=False,  # вимикаємо виконання пропущених запусків
    tags=["homework"],  # мітка домашнього завдання
)
def hw_06_branch():

    # Визначаємо кількість рядків для подальшої обробки
    @task()
    def count_rows():
        print("Кількість отриманих рядків: 4820")
        return 4820

    # Гілка для випадку, коли дані відсутні
    @task()
    def no_data():
        print("Даних для завантаження немає")

    # Обробка невеликої кількості записів
    @task()
    def load_small():
        print("Виконуємо завантаження малого обсягу даних")

    # Обробка великої кількості записів
    @task()
    def load_big():
        print("Запускаємо завантаження великого обсягу даних")

    # Обираємо потрібну гілку залежно від кількості рядків
    @task.branch()
    def choose_path(rows):
        if rows == 0:
            return "no_data"  # дані відсутні
        if rows < 1000:
            return "load_small"  # невеликий обсяг даних
        return "load_big"  # великий обсяг даних

    # Отримуємо кількість рядків
    rows = count_rows()

    # Передаємо кількість рядків для вибору гілки
    branch = choose_path(rows)

    # Створюємо три можливі варіанти виконання
    no_data_task = no_data()
    load_small_task = load_small()
    load_big_task = load_big()

    # Після перевірки запускається лише обрана гілка
    branch >> [no_data_task, load_small_task, load_big_task]


hw_06_branch()  # реєструємо DAG у системі Airflow
