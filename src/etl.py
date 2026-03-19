"""
etl.py - ETL скрипт для загрузки и обработки данных ритейла.
Вариант 13: Demand Forecast (прогнозирование спроса).
"""

import os
import pandas as pd
import numpy as np


DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")


def extract_data(filepath=None):
    """Извлечение данных из CSV файла или генерация тестовых."""
    if filepath and os.path.exists(filepath):
        print(f"Читаем данные из {filepath}")
        df = pd.read_csv(filepath)
        return df

    print("Файл не найден, генерируем тестовые данные...")
    return generate_sample_data()


def generate_sample_data(n_days=365):
    """Генерация тестовых данных продаж."""
    np.random.seed(42)
    dates = pd.date_range("2024-01-01", periods=n_days, freq="D")

    # сезонность - зимой и летом больше продаж
    seasonal = 30 * np.sin(np.arange(n_days) * 2 * np.pi / 365)
    trend = np.linspace(100, 150, n_days)
    noise = np.random.normal(0, 10, n_days)

    sales = trend + seasonal + noise

    df = pd.DataFrame({
        "date": dates,
        "sales": np.round(sales, 2),
        "quantity": np.random.randint(10, 200, n_days),
        "product_category": np.random.choice(
            ["Электроника", "Одежда", "Продукты", "Товары для дома"],
            n_days
        ),
        "region": np.random.choice(
            ["Москва", "СПб", "Новосибирск", "Екатеринбург"],
            n_days
        )
    })
    return df


def transform_data(df):
    """Трансформация данных: очистка, агрегация."""
    if df is None or df.empty:
        raise ValueError("Пустой датафрейм")

    df = df.copy()

    # приводим дату к datetime
    if "date" in df.columns:
        df["date"] = pd.to_datetime(df["date"])

    # убираем отрицательные продажи если есть
    if "sales" in df.columns:
        df = df[df["sales"] > 0]

    # убираем дубликаты
    df = df.drop_duplicates()

    # агрегация по дням (на случай если несколько записей в день)
    if "date" in df.columns and "sales" in df.columns:
        daily = df.groupby("date").agg({
            "sales": "sum",
            "quantity": "sum" if "quantity" in df.columns else "first"
        }).reset_index()
        return daily

    return df


def load_data(df, output_path=None):
    """Сохранение обработанных данных."""
    if output_path is None:
        output_path = os.path.join(DATA_DIR, "processed_sales.csv")

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_csv(output_path, index=False)
    print(f"Данные сохранены: {output_path} ({len(df)} записей)")
    return output_path


def run_etl(input_path=None, output_path=None):
    """Запуск полного ETL пайплайна."""
    print("=== Запуск ETL ===")

    # Extract
    raw_data = extract_data(input_path)
    print(f"Извлечено {len(raw_data)} записей")

    # Transform
    clean_data = transform_data(raw_data)
    print(f"После обработки: {len(clean_data)} записей")

    # Load
    saved_path = load_data(clean_data, output_path)

    print(f"=== ETL завершен: {saved_path} ===")
    return clean_data


if __name__ == "__main__":
    run_etl()
