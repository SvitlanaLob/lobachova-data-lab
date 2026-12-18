# Завдання 5 — використання контексту запуску та логічної дати

from datetime import datetime  # для визначення початкової дати

from airflow.sdk import dag, task, get_current_context  # інструменти роботи з DAG і контекстом
from airflow.providers.standard.operators.bash import BashOperator  # оператор виконання Bash-команд


@dag(
    dag_id="hw_05_context",  # ідентифікатор DAG в Airflow
    start_date=datetime(2025, 1, 1),  # початкова дата запусків
    schedule=None,  # запуск тільки вручну
    catchup=False,  # не виконувати пропущені запуски
    tags=["homework"],  # мітка для домашньої роботи
)
def hw_05_context():

    # Виводимо основні параметри поточного запуску
    @task
    def show_context() -> None:
        """Відображення інформації про поточне виконання."""

        # Отримуємо контекст задачі
        context = get_current_context()

        # Зчитуємо ідентифікатори та тип запуску
        dag_id = context["dag"].dag_id
        task_id = context["ti"].task_id
        run_type = context["dag_run"].run_type.value

        # Логічна дата може бути відсутньою
        logical_date = context.get("logical_date")

        # Виводимо інформацію в журнал
        print(f"DAG ID: {dag_id}")
        print(f"Task ID: {task_id}")
        print(f"Тип запуску: {run_type}")
        print(f"Логічна дата: {logical_date}")

    # Відображаємо логічну дату за допомогою шаблону Airflow
    echo_date = BashOperator(
        task_id="echo_date",  # назва задачі
        bash_command='echo "Логічна дата: {{ ds or \'відсутня\' }}"'  # підставляємо дату або повідомлення
    )

    # Створюємо шлях до CSV-файлу на основі дати запуску
    @task
    def build_path() -> str | None:
        """Формування шляху до файлу продажів."""

        # Отримуємо логічну дату з контексту
        context = get_current_context()
        logical_date = context.get("logical_date")

        # Перевіряємо наявність дати
        if logical_date is None:
            print("Логічна дата відсутня, шлях не сформовано")
            return None

        # Перетворюємо дату в потрібний формат
        date_str = logical_date.strftime("%Y-%m-%d")

        # Формуємо та виводимо шлях до файлу
        file_path = f"/data/sales/{date_str}.csv"
        print(f"Шлях до файлу: {file_path}")

        return file_path

    # Встановлюємо послідовність виконання трьох задач
    show_context() >> echo_date >> build_path()


hw_05_context()  # реєструємо DAG в Airflow
