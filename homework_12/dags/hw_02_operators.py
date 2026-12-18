# Завдання 2 — робота з класичними операторами Airflow
from datetime import datetime  # для визначення початкової дати

from airflow.sdk import dag  # декоратор для створення DAG
from airflow.providers.standard.operators.empty import EmptyOperator  # порожній оператор
from airflow.providers.standard.operators.bash import BashOperator  # виконання Bash-команд
from airflow.providers.standard.operators.python import PythonOperator  # запуск Python-функцій


@dag(
    dag_id="hw_02_operators",  # унікальна назва DAG
    start_date=datetime(2025, 1, 1),  # дата початку роботи DAG
    schedule=None,  # запуск лише вручну
    catchup=False,  # вимикаємо автоматичне виконання пропущених запусків
    tags=["homework"],  # позначка для пошуку домашнього завдання
)
def hw_02_operators():
    """Створення послідовності задач за допомогою операторів."""

    # Початкова задача без додаткових дій
    start = EmptyOperator(
        task_id="start"
    )

    # Виводимо поточну дату та час
    show_date = BashOperator(
        task_id="show_date",
        bash_command="date"
    )

    # Підраховуємо кількість файлів у папці DAG
    count_dags = BashOperator(
        task_id="count_dags",
        bash_command="find /opt/airflow/dags -maxdepth 1 -type f | wc -l"
    )

    # Функція для відображення виручки магазину
    def report(store, amount):
        print(f"Магазин: {store}, виручка: {amount}")

    # Викликаємо функцію report із заданими параметрами
    make_report = PythonOperator(
        task_id="make_report",
        python_callable=report,
        op_kwargs={"store": "Київ", "amount": 1810.0}
    )

    # Завершальна задача конвеєра
    finish = EmptyOperator(
        task_id="finish"
    )

    # Після start дві задачі виконуються паралельно
    start >> [show_date, count_dags]

    # Після завершення обох задач формуємо звіт
    [show_date, count_dags] >> make_report >> finish


hw_02_operators()  # реєструємо DAG в Airflow
