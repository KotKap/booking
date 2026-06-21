# PostgresDBDriver

Лёгкий драйвер для PostgreSQL на основе `psycopg2`. Использует переменные окружения из `.env`.

Основное отличие от предыдущих версий: метод `create_table` теперь принимает Python `dataclass`-модель
и создаёт таблицу автоматически по аннотациям полей. Также поддерживается указание схемы.

## Возможности

- Подключение/закрытие: `connect()` / `close()`
- Универсальный `execute(query, params=None, commit=False)`
- CRUD-утилиты: `insert`, `select`, `update`, `delete`
- `create_table(model, schema=None)` — создаёт таблицу из `dataclass`-модели

## Типы и маппинг

При создании таблицы типы Python-аннотаций преобразуются в SQL:

- `int` → `INTEGER`
- `str` → `VARCHAR(255)`
- `bool` → `BOOLEAN`
- `float` → `REAL`
- `datetime` → `TIMESTAMP`
- прочие → `TEXT`

Если поле называется `id` — оно будет создано как `SERIAL PRIMARY KEY`.

Поддерживаются `Optional[...]`-аннотации (поля становятся nullable).

Для значений по умолчанию драйвер добавляет `DEFAULT` при создании столбца.

## Настройка

1. Создайте `.env` рядом с проектом (примеры в `.env.example`) и укажите параметры:

```dotenv
DB_HOST=localhost
DB_PORT=5432
DB_NAME=booking
DB_USER=user
DB_PASSWORD=your_password
# (опционально) DB_SCHEMA=your_schema
```

2. Установите зависимости:

```bash
pip install -r requirements.txt
```

## Примеры использования

Создание таблицы для `dataclass`-модели `User` (пример в `models/user.py`):

```python
from postgres_driver import PostgresDBDriver
from models.user import User

with PostgresDBDriver() as db:
    db.create_table(User)  # создаст таблицу `users`

# указание схемы (или через DB_SCHEMA в .env)
with PostgresDBDriver() as db:
    db.create_table(User, schema="booking_schema")
```

Создание строки и выборка (пример):

```python
with PostgresDBDriver() as db:
    db.insert("users", {"email": "anna@example.com", "first_name": "Anna"})
    rows = db.select("users", ["id", "email"]) 
    print(rows)
```

## Замечания

- Для работы с правами/схемами: если у пользователя нет прав на `public`, либо указывайте `DB_SCHEMA` и создайте схему вручную, либо дайте права на `public`.
- Драйвер минималистичен и ориентирован на учебный проект — для промышленных задач лучше использовать ORM.

## Интерфейс

Импорт и использование:

```python
from postgres_driver import PostgresDBDriver

with PostgresDBDriver() as db:
    db.execute("SELECT 1")
```
