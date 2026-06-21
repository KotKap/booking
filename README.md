# Mini Booking System

Учебный проект — простая мини-система бронирования столиков в ресторане.

Структура проекта:

- `backend.py` — функции уровня приложения (CRUD для пользователей, столиков, бронирований)
- `frontend.py` — простой GUI на `tkinter` с вкладками для управления
- `postgres_driver.py` — лёгкий драйвер для PostgreSQL (psycopg2)
- `models/` — dataclass-модели: `user.py`, `tables.py`, `booking.py`
- `main.py` — точка входа: запускает GUI

Требования

```bash
pip install -r requirements.txt
```

Настройка БД

Создайте `.env` рядом с проектом и укажите параметры подключения:

```dotenv
DB_HOST=localhost
DB_PORT=5432
DB_NAME=booking
DB_USER=user
DB_PASSWORD=your_password
# Optional: DB_SCHEMA=your_schema
```

Запуск GUI

```bash
python3 main.py
```

Примечания

- `create_table` в `PostgresDBDriver` может принимать dataclass-модель и создаст таблицу автоматически.
- GUI — базовый, предназначен для демонстрации и ручного тестирования CRUD-возможностей.
