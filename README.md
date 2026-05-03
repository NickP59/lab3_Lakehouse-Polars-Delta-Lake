# Bid Data, lab3, Lakehouse Polars + Delta Lake

## Описание

В работе реализован пайплайн обработки данных авиарейсов:

**Bronze → Silver → Gold → ML**

---

## Архитектура

```
Bronze - сырые данные
Silver - очистка + MERGE
Gold - витрины + feature table
ML - обучение моделей + логирование
```

---

## Bronze

* Загрузка данных из parquet
* Инкрементальная загрузка по дням (`append`)
* Формируется история версий Delta таблицы

---

##  Silver


* удаление отменённых рейсов
* удаление NA и выбросов
* генерация признаков:

---

## Gold

### 1. Агрегаты:

* средняя задержка:

  * по аэропорту и часу
  * по сезону
  * по маршруту

### 2. Feature table:

* признаки для ML:

  * hour
  * day_of_week
  * Month / Year
  * season
* таргеты:

  * ArrDelay (регрессия)
  * is_delayed (классификация)

---

## Delta Lake

Использованы:

* MERGE 
* OPTIMIZE
* Z-ORDER 
* VACUUM 
* Time Travel

---

## Polars Lazy Execution

### Explain plan

```text
Parquet SCAN [data/lakehouse/silver/...]
PROJECT 2/10 COLUMNS
SELECTION: [(col("ArrDelay")) > (0.0)]
```



* **SELECTION pushdown**
  фильтр `ArrDelay > 0` применяется на этапе чтения

* **PROJECTION pushdown**
  выбираются только нужные колонки (2 из 10)

* **SCAN + partition pruning**
  читается только нужный partition (`Year/Month`)


---

## ML

### Модели:

#### Регрессия:

* RandomForestRegressor
* LinearRegression

#### Классификация:

* RandomForestClassifier

---

### Результаты:

```
RMSE (RF): 41.479
RMSE (Linear): 41.704
Accuracy: 0.775
```

---

## MLflow

Логируются:

* параметры
* метрики
* модели
* версия gold-таблицы

---

## Docker

Запуск:

```bash
docker-compose up --build
```

или:

```bash
docker-compose run app
```

MLflow:

```
http://localhost:5000
```
