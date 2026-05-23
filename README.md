# Fashion Sales Analytics

BI-платформа для анализа розничных продаж с ML-прогнозированием выручки.  
Разработана как выпускная квалификационная работа.

---

## Стек технологий

| Уровень | Технологии |
|---|---|
| Backend | Python 3.11, FastAPI, SQLAlchemy, SQLite |
| ML | scikit-learn, XGBoost, statsmodels (ARIMA) |
| Frontend | React 19, Recharts, Vite 7 |
| Развёртывание | Docker, Docker Compose |

---

## Возможности системы

- **Дашборд** — KPI-карточки (выручка, количество продаж, MAE/MAPE/RMSE), динамика продаж с переключателем день/неделя/месяц, выявление аномалий по правилу 2σ
- **Прогнозирование** — 6 моделей: Naive baseline, Linear Regression, Ridge, Random Forest, XGBoost, ARIMA(1,1,1); горизонт 7/14/30 дней; TTL-кэш результатов
- **Доверительные интервалы** — 90% CI для Random Forest (разброс деревьев) и ARIMA
- **Аналитика** — топ-5 товаров по выручке, разбивка по магазинам, анализ типов оплаты
- **ML-инструменты** — кросс-валидация TimeSeriesSplit, важность признаков Random Forest, сравнение всех моделей по MAE/RMSE/MAPE
- **Загрузка данных** — CSV (UTF-8 / CP1251 / UTF-8-BOM) и PDF-отчёты кассовых систем; валидация с русскими сообщениями об ошибках
- **Качество данных** — эндпоинт `/analytics/data-quality` с метриками пропусков
- **AI-анализ** — текстовые выводы через OpenAI API
- **Авторизация** — PIN-экран (sessionStorage)

---

## Локальный запуск

### Требования

- Python **3.11+**
- Node.js **20+**

### 1. Backend

```bash
cd backend

# Создать и активировать виртуальное окружение
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS / Linux

# Установить зависимости
pip install -r requirements.txt

# Создать .env (см. раздел «Переменные окружения»)
# Запустить сервер
uvicorn app.main:app --reload --port 8000
```

API доступно по адресу: **http://127.0.0.1:8000**  
Swagger-документация: **http://127.0.0.1:8000/docs**

### 2. Frontend

```bash
cd frontend/vite-project
npm install
npm run dev
```

Приложение: **http://localhost:5173**

### Переменные окружения

Создайте файл `backend/.env`:

```env
# Ключ OpenRouter для AI-анализа (опционально, бесплатный план на openrouter.ai)
OPENROUTER_API_KEY=sk-or-v1-...

# URL базы данных (по умолчанию SQLite)
DATABASE_URL=sqlite:///./app.db
```

---

## Запуск через Docker

```bash
# Собрать и запустить оба контейнера
docker compose up --build
```

| Сервис | Адрес |
|---|---|
| Frontend | http://localhost |
| Backend API | http://localhost:8000 |
| Swagger | http://localhost:8000/docs |

База данных создаётся автоматически при первом запуске.

**Остановка:**
```bash
docker compose down
```

---

## Запуск тестов

```bash
cd backend
pytest -v
```

Тесты расположены в `backend/tests/` и покрывают:

| Файл | Что тестируется |
|---|---|
| `test_validators.py` | Валидация CSV, кодировки, размер файла, расширение |
| `test_pdf_parser.py` | Парсинг денежных значений из PDF |
| `test_metrics.py` | Корректность MAE, MAPE, RMSE |

---

## Структура проекта

```
fashion-sales-analytics/
├── backend/
│   ├── app/
│   │   ├── api/routes/        # FastAPI роуты (sales, analytics, forecast, events)
│   │   ├── ml/
│   │   │   ├── models/        # LR, Ridge, RF, XGBoost, ARIMA, Naive
│   │   │   ├── pipeline.py    # Основной ML-пайплайн
│   │   │   ├── features.py    # Feature engineering
│   │   │   └── cross_validation.py
│   │   ├── services/          # Бизнес-логика
│   │   ├── schemas/           # Pydantic-схемы ответов
│   │   ├── models/            # SQLAlchemy ORM (Sale, Forecast, Event)
│   │   └── utils/             # Кэш, валидаторы, утилиты
│   ├── tests/                 # pytest-тесты
│   ├── requirements.txt
│   ├── pytest.ini
│   └── Dockerfile
├── frontend/
│   └── vite-project/
│       ├── src/
│       │   ├── components/    # React-компоненты (графики, форма загрузки)
│       │   ├── pages/         # Dashboard, Upload, Sales
│       │   └── hooks/         # useDashboardData
│       ├── Dockerfile
│       └── nginx.conf
├── docker-compose.yml
└── README.md
```

---

## Основные API-эндпоинты

### Аналитика
| Метод | Путь | Описание |
|---|---|---|
| GET | `/analytics/summary` | KPI: выручка и количество продаж |
| GET | `/analytics/sales-dynamics?period=day\|week\|month` | Динамика продаж |
| GET | `/analytics/top-products?limit=5` | Топ товаров по выручке |
| GET | `/analytics/by-store` | Выручка по точкам продаж |
| GET | `/analytics/payment-stats` | Разбивка наличные / карта / предоплата |
| GET | `/analytics/data-quality` | Метрики качества данных |

### Прогнозирование
| Метод | Путь | Описание |
|---|---|---|
| GET | `/forecast/predict?days=7&model_name=ridge` | Прогноз выручки |
| GET | `/forecast/compare` | Факт vs прогноз с аномалиями |
| GET | `/forecast/compare-models` | Все 6 моделей: MAE, RMSE, MAPE |
| GET | `/forecast/cross-validate?model_name=ridge` | TimeSeriesSplit CV |
| GET | `/forecast/feature-importance` | Важность признаков (RF) |
| GET | `/forecast/ai-explain` | AI-анализ тренда |

### Данные
| Метод | Путь | Описание |
|---|---|---|
| POST | `/sales/upload` | Загрузка CSV или PDF |
| GET | `/sales/` | Список продаж |
| GET | `/health` | Проверка работоспособности |

---

## Модели прогнозирования

| Модель | Тип | Особенности |
|---|---|---|
| Naive baseline | Статистика | Прогноз = значение той же недели |
| Linear Regression | Линейная | Быстро, интерпретируемо |
| Ridge | Линейная + L2 | Устойчива к коллинеарности |
| Random Forest | Ансамбль деревьев | Доверительный интервал 90% из разброса деревьев |
| XGBoost | Градиентный бустинг | Высокая точность на табличных данных |
| **SARIMA(1,1,1)(1,0,1,7)** | Временны́е ряды | Box-Jenkins с недельной сезонностью, 90% CI |

### Признаки для ML-моделей

```
day_number, day_of_week, month, week_of_year, weekend,
lag1, lag7, rolling_mean_7, rolling_std_7,
dow_0 … dow_6  (one-hot кодирование дня недели)
```

---

## Вход в систему

При открытии приложения запрашивается PIN-код.  
Сессия сохраняется до закрытия вкладки браузера.

---

## Автор

Выпускная квалификационная работа  
Направление: Программная инженерия / Информационные системы
