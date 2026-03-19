# CDAP - Лабораторная работа №4

Автоматизация ETL-скрипта с помощью CI/CD.

## Вариант 13 - Ритейл, Demand Forecast

Настроен пайплайн CI/CD для автоматической проверки качества кода,
тестирования и сборки Docker-образа при каждом push в репозиторий.

По заданию варианта 13: если тесты прошли, модель .pkl сохраняется как артефакт.

## Что реализовано

- GitHub Actions пайплайн (Вариант Б - облачный)
- Jenkinsfile (Вариант А - локальный, для демонстрации)
- 4 стадии: Lint -> Test -> Build Docker -> Train Model
- Quality Gate: pylint с порогом 5.0
- Юнит-тесты через pytest
- Сборка Docker-образа
- Обучение модели RandomForest и сохранение .pkl как артефакт GitHub

## Стадии пайплайна

```
┌──────────┐    ┌──────────┐    ┌──────────────┐    ┌──────────────┐
│  Lint    │───>│  Test    │───>│ Build Docker │    │ Train Model  │
│ (pylint) │    │ (pytest) │    │   Image      │    │ Save .pkl    │
└──────────┘    └──────────┘    └──────────────┘    └──────────────┘
                                      │                    │
                                      v                    v
                               docker image         model artifact
                               cdap-demand-         (GitHub Actions
                               forecast:N           Artifacts)
```

## Структура

```
├── .github/workflows/
│   └── ci.yml              # GitHub Actions пайплайн
├── src/
│   ├── __init__.py
│   ├── etl.py              # ETL скрипт (extract/transform/load)
│   └── train_model.py      # обучение модели + сохранение .pkl
├── tests/
│   └── test_etl.py         # юнит-тесты
├── Dockerfile              # образ для сборки
├── Jenkinsfile             # пайплайн для Jenkins (вариант А)
├── docker-compose-jenkins.yml  # запуск Jenkins в Docker
├── requirements.txt
├── .pylintrc               # настройки линтера
└── README.md
```

## Запуск локально

```bash
# установка зависимостей
pip install -r requirements.txt

# линтинг
pylint --fail-under=5.0 src/*.py

# тесты
pytest tests/ -v

# обучение модели
python -m src.train_model

# сборка docker
docker build -t cdap-demand-forecast .
```

## Запуск Jenkins (Вариант А)

```bash
docker-compose -f docker-compose-jenkins.yml up -d
# открыть http://localhost:8080
# пароль: docker logs <container_id>
```

## Quality Gate

Pylint проверяет код с порогом 5.0 из 10. Если оценка ниже - пайплайн падает.

Демонстрация провального запуска: внести синтаксическую ошибку в src/etl.py,
запушить -> пайплайн упадет на стадии Lint.

После исправления -> пайплайн пройдет успешно (зеленый).

## Артефакт модели

После успешного прохождения тестов, модель обучается на сгенерированных данных
и сохраняется как model.pkl. Файл доступен во вкладке Actions -> Artifacts.

## Скриншоты

В папке docs/
