"""
train_model.py - обучение модели прогнозирования спроса.
Вариант 13: сохранение модели .pkl как артефакт.
"""

import os
import pickle
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score

from src.etl import run_etl, generate_sample_data, transform_data


def prepare_features(df):
    """Подготовка фичей для модели."""
    df = df.copy()
    df["date"] = pd.to_datetime(df["date"])

    # временные фичи
    df["day_of_week"] = df["date"].dt.dayofweek
    df["month"] = df["date"].dt.month
    df["day_of_year"] = df["date"].dt.dayofyear
    df["week_of_year"] = df["date"].dt.isocalendar().week.astype(int)

    # синус/косинус для сезонности
    df["sin_day"] = np.sin(2 * np.pi * df["day_of_year"] / 365)
    df["cos_day"] = np.cos(2 * np.pi * df["day_of_year"] / 365)

    feature_cols = ["day_of_week", "month", "day_of_year",
                    "week_of_year", "sin_day", "cos_day"]

    if "quantity" in df.columns:
        feature_cols.append("quantity")

    return df[feature_cols], df["sales"]


def train_model(df=None):
    """Обучение модели RandomForest."""
    if df is None:
        raw = generate_sample_data()
        df = transform_data(raw)

    print(f"Данные для обучения: {len(df)} записей")

    X, y = prepare_features(df)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    model = RandomForestRegressor(
        n_estimators=100,
        max_depth=10,
        random_state=42,
        n_jobs=-1
    )

    print("Обучение модели...")
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    mae = mean_absolute_error(y_test, y_pred)
    r2 = r2_score(y_test, y_pred)

    print(f"MAE: {mae:.2f}")
    print(f"R2:  {r2:.4f}")

    return model, {"mae": mae, "r2": r2}


def save_model(model, filepath="model.pkl"):
    """Сохранение модели в .pkl файл."""
    os.makedirs(os.path.dirname(filepath) if os.path.dirname(filepath) else ".", exist_ok=True)
    with open(filepath, "wb") as f:
        pickle.dump(model, f)
    print(f"Модель сохранена: {filepath}")
    return filepath


def load_model(filepath="model.pkl"):
    """Загрузка модели из .pkl файла."""
    with open(filepath, "rb") as f:
        model = pickle.load(f)
    print(f"Модель загружена: {filepath}")
    return model


if __name__ == "__main__":
    print("=== Обучение модели Demand Forecast ===")
    data = run_etl()
    model, metrics = train_model(data)
    save_model(model, "model.pkl")
    print(f"\nИтого: MAE={metrics['mae']:.2f}, R2={metrics['r2']:.4f}")
    print("=== Готово ===")
