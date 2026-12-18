# Завдання 4 — передавання даних між задачами через XCom

from datetime import datetime  # для встановлення початкової дати
from airflow.sdk import dag, task, get_current_context  # інструменти Airflow


@dag(
    dag_id="hw_04_xcom",  # назва DAG в Airflow
    start_date=datetime(2025, 1, 1),  # дата початку запусків
    schedule=None,  # запуск лише вручну
    catchup=False,  # не виконувати пропущені запуски
    tags=["homework"],  # мітка домашньої роботи
)
def hw_04_xcom():

    # Зберігаємо інформацію про файл у XCom
    @task()
    def prepare_file() -> None:
        """Підготовка та збереження метаданих файлу."""

        # Отримуємо контекст поточного виконання
        context = get_current_context()
        task_instance = context["ti"]

        # Записуємо назву файлу та кількість рядків під окремими ключами
        task_instance.xcom_push(key="file_name", value="sales_2025_03.csv")
        task_instance.xcom_push(key="row_count", value=4820)

        print("Метадані файлу успішно записані в XCom")

    # Зчитуємо раніше збережені значення
    @task()
    def check_file():
        """Отримання інформації про файл із XCom."""

        # Звертаємося до контексту поточної задачі
        context = get_current_context()
        task_instance = context["ti"]

        # Отримуємо значення, передані задачею prepare_file
        file_name = task_instance.xcom_pull(
            task_ids="prepare_file",
            key="file_name"
        )

        row_count = task_instance.xcom_pull(
            task_ids="prepare_file",
            key="row_count"
        )

        # Виводимо отримані дані одним рядком
        print(f"Назва файлу: {file_name}, кількість рядків: {row_count}")

    # Спочатку записуємо дані, потім зчитуємо їх
    prepare_file() >> check_file()


hw_04_xcom()  # реєструємо DAG у системі Airflow
