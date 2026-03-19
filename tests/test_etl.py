"""
Тесты для ETL скрипта и модели.
"""

import pytest
import pandas as pd
import numpy as np
import os
import tempfile

from src.etl import extract_data, transform_data, load_data, generate_sample_data
from src.train_model import prepare_features, train_model, save_model, load_model


class TestExtract:
    """Тесты извлечения данных."""

    def test_generate_sample_data(self):
        """Проверяем что генерация данных работает."""
        df = generate_sample_data(30)
        assert len(df) == 30
        assert "date" in df.columns
        assert "sales" in df.columns

    def test_generate_has_required_columns(self):
        df = generate_sample_data(10)
        required = ["date", "sales", "quantity", "product_category", "region"]
        for col in required:
            assert col in df.columns, f"Нет колонки {col}"

    def test_extract_nonexistent_file(self):
        """Если файла нет - генерируем данные."""
        df = extract_data("/tmp/nonexistent_file_12345.csv")
        assert df is not None
        assert len(df) > 0


class TestTransform:
    """Тесты трансформации."""

    def test_transform_removes_negative_sales(self):
        df = pd.DataFrame({
            "date": pd.date_range("2024-01-01", periods=5),
            "sales": [100, -50, 200, 300, -10],
            "quantity": [10, 5, 20, 30, 2]
        })
        result = transform_data(df)
        assert all(result["sales"] > 0)

    def test_transform_removes_duplicates(self):
        df = pd.DataFrame({
            "date": ["2024-01-01", "2024-01-01", "2024-01-02"],
            "sales": [100, 100, 200],
            "quantity": [10, 10, 20]
        })
        result = transform_data(df)
        assert len(result) == 2

    def test_transform_empty_raises(self):
        with pytest.raises(ValueError):
            transform_data(pd.DataFrame())

    def test_transform_none_raises(self):
        with pytest.raises(ValueError):
            transform_data(None)


class TestLoad:
    """Тесты загрузки данных."""

    def test_load_saves_file(self):
        df = pd.DataFrame({"date": ["2024-01-01"], "sales": [100], "quantity": [10]})
        with tempfile.NamedTemporaryFile(suffix=".csv", delete=False) as f:
            path = f.name
        try:
            load_data(df, path)
            assert os.path.exists(path)
            loaded = pd.read_csv(path)
            assert len(loaded) == 1
        finally:
            os.unlink(path)


class TestModel:
    """Тесты модели."""

    def test_prepare_features(self):
        df = pd.DataFrame({
            "date": pd.date_range("2024-01-01", periods=10),
            "sales": np.random.uniform(50, 200, 10),
            "quantity": np.random.randint(5, 50, 10)
        })
        X, y = prepare_features(df)
        assert len(X) == 10
        assert "day_of_week" in X.columns
        assert "month" in X.columns
        assert "sin_day" in X.columns

    def test_train_model_returns_metrics(self):
        model, metrics = train_model()
        assert model is not None
        assert "mae" in metrics
        assert "r2" in metrics
        assert metrics["r2"] > 0

    def test_save_load_model(self):
        model, _ = train_model()
        with tempfile.NamedTemporaryFile(suffix=".pkl", delete=False) as f:
            path = f.name
        try:
            save_model(model, path)
            assert os.path.exists(path)
            loaded = load_model(path)
            assert loaded is not None
        finally:
            os.unlink(path)
