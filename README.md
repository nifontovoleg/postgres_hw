# Postgres HW — учебный проект на Python + PostgreSQL

Небольшой учебный проект для работы с PostgreSQL из Python: драйвер подключения, создание таблиц, CRUD-операции и агрегирующий SQL-запрос. Демонстрирует типичный сценарий «магазин» — пользователи и их заказы с подсчётом суммы по каждому клиенту.

## О проекте

Проект состоит из двух частей:

- **`PostgresDriver`** — класс-обёртка над `psycopg2`, инкапсулирующий подключение к БД и базовые операции.
- **`main.py`** — демонстрационный сценарий: создаёт схему, наполняет тестовыми данными и выводит итоговую статистику.

Подходит как домашнее задание или стартовый шаблон для изучения:

- подключения к PostgreSQL через переменные окружения;
- транзакций и context manager (`with`);
- параметризованных SQL-запросов (защита от SQL-инъекций);
- связей между таблицами (`FOREIGN KEY`, `ON DELETE CASCADE`);
- агрегации данных (`JOIN`, `GROUP BY`, `COALESCE`).

## Стек технологий

| Компонент | Назначение |
|-----------|------------|
| Python 3.10+ | Язык приложения |
| PostgreSQL | СУБД |
| [psycopg2-binary](https://www.psycopg.org/) | Драйвер PostgreSQL для Python |
| [python-dotenv](https://github.com/theskumar/python-dotenv) | Загрузка настроек из `.env` |

## Схема базы данных

```
users                          orders
┌────────────────────┐         ┌─────────────────────────┐
│ id      SERIAL PK  │◄────────│ user_id  INT FK         │
│ name    TEXT       │         │ id       SERIAL PK      │
│ age     INT        │         │ amount   NUMERIC(10,2)  │
└────────────────────┘         │ created_at TIMESTAMP    │
                               └─────────────────────────┘
```

**Таблица `users`**

| Поле | Тип | Описание |
|------|-----|----------|
| `id` | `SERIAL` | Первичный ключ |
| `name` | `TEXT NOT NULL` | Имя пользователя |
| `age` | `INT` | Возраст (ограничение `age >= 0`) |

**Таблица `orders`**

| Поле | Тип | Описание |
|------|-----|----------|
| `id` | `SERIAL` | Первичный ключ |
| `user_id` | `INT NOT NULL` | Ссылка на `users(id)`, каскадное удаление |
| `amount` | `NUMERIC(10,2)` | Сумма заказа |
| `created_at` | `TIMESTAMP` | Дата создания (по умолчанию `NOW()`) |

DDL также вынесен в отдельный файл [`create_tables.sql`](create_tables.sql) — его можно выполнить вручную через `psql`, если не используете метод `create_tables()`.

## Структура проекта

```
postgres_hw/
├── main.py              # Точка входа, демо-сценарий
├── postgres_driver.py   # Класс PostgresDriver
├── create_tables.sql    # SQL-схема (справочно)
├── requirements.txt     # Зависимости Python
├── .env.example         # Шаблон переменных окружения
├── .gitignore
└── README.md
```

## Быстрый старт

### Требования

- Python 3.10 или новее
- PostgreSQL (локально или удалённо)
- Git (опционально, для клонирования)

### 1. Клонирование и окружение

```powershell
git clone https://github.com/nifontovoleg/postgres_hw.git
cd postgres_hw

python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2. Настройка `.env`

Скопируйте шаблон и укажите свои параметры подключения:

```powershell
Copy-Item .env.example .env
```

Пример содержимого `.env`:

```env
DB_NAME=shop_db
DB_USER=your_db_user
DB_PASSWORD=your_db_password
DB_HOST=localhost
DB_PORT=5432
```

> **Важно:** файл `.env` не коммитится в репозиторий. Не храните пароли в git.

### 3. Подготовка PostgreSQL

Если база или пользователь ещё не созданы, выполните от имени суперпользователя (`postgres`):

```powershell
# Создать базу данных
psql -U postgres -c "CREATE DATABASE shop_db;"

# Создать пользователя (если нужно)
psql -U postgres -c "CREATE USER your_db_user WITH PASSWORD 'your_db_password';"

# Выдать права
psql -U postgres -c "GRANT ALL PRIVILEGES ON DATABASE shop_db TO your_db_user;"
psql -U postgres -d shop_db -c "GRANT ALL ON SCHEMA public TO your_db_user;"
```

На PostgreSQL 15+ у новых баз может не быть прав на схему `public`. Если видите ошибку доступа — см. раздел [Устранение неполадок](#устранение-неполадок).

### 4. Запуск

```powershell
python main.py
```

**Ожидаемый вывод:**

```
Сумма заказов по пользователям:

ID=2, Имя=Мария, Сумма заказов=3200.00
ID=1, Имя=Иван, Сумма заказов=1500.50
ID=3, Имя=Алексей, Сумма заказов=0
```

Пользователи без заказов тоже попадают в выборку — для них сумма равна `0` благодаря `LEFT JOIN` и `COALESCE`.

## API класса `PostgresDriver`

### Подключение

```python
from postgres_driver import PostgresDriver

# Параметры берутся из .env
with PostgresDriver() as db:
    ...

# Или явно
with PostgresDriver(dbname="shop_db", user="user", password="pass", host="localhost", port="5432") as db:
    ...
```

Класс поддерживает context manager: при выходе из блока `with` соединение закрывается автоматически.

### Методы

| Метод | Описание | Возвращает |
|-------|----------|------------|
| `create_tables()` | Создаёт таблицы `users` и `orders`, если их нет | `None` |
| `add_user(name, age)` | Добавляет пользователя | `int` — ID новой записи |
| `add_order(user_id, amount)` | Добавляет заказ для пользователя | `int` — ID заказа |
| `get_user_totals()` | Сумма заказов по каждому пользователю | список кортежей `(id, name, total)` |
| `close()` | Закрывает соединение | `None` |

### Пример использования

```python
from postgres_driver import PostgresDriver

with PostgresDriver() as db:
    db.create_tables()

    user_id = db.add_user("Иван", 25)
    db.add_order(user_id, 1500.50)

    for row in db.get_user_totals():
        print(row)  # (1, 'Иван', Decimal('1500.50'))
```

### SQL-запрос агрегации

Метод `get_user_totals()` выполняет:

```sql
SELECT
    u.id,
    u.name,
    COALESCE(SUM(o.amount), 0) AS total_amount
FROM users u
LEFT JOIN orders o ON u.id = o.user_id
GROUP BY u.id, u.name
ORDER BY total_amount DESC;
```

- `LEFT JOIN` — все пользователи, даже без заказов;
- `COALESCE(..., 0)` — вместо `NULL` для пустых сумм;
- `GROUP BY` — одна строка на пользователя;
- `ORDER BY total_amount DESC` — сначала крупнейшие суммы.

## Устранение неполадок

| Ошибка | Причина | Решение |
|--------|---------|---------|
| `ModuleNotFoundError: No module named 'psycopg2'` | Зависимости не установлены или venv не активирован | `.\venv\Scripts\Activate.ps1` → `pip install -r requirements.txt` |
| `psycopg2.OperationalError: connection refused` | PostgreSQL не запущен или неверный `DB_HOST`/`DB_PORT` | Проверьте, что сервер работает; уточните порт (обычно `5432`) |
| `FATAL: password authentication failed` | Неверный логин/пароль в `.env` | Проверьте `DB_USER` и `DB_PASSWORD` |
| `FATAL: database "shop_db" does not exist` | База не создана | `CREATE DATABASE shop_db;` |
| `InsufficientPrivilege: нет доступа к схеме public` | Нет прав на схему (часто PG 15+) | От суперпользователя: `GRANT ALL ON SCHEMA public TO your_db_user;` или `ALTER SCHEMA public OWNER TO your_db_user;` |
| `relation "users" does not exist` | Таблицы не созданы | Вызовите `db.create_tables()` или выполните `create_tables.sql` |

## Разработка

### Повторный запуск

При каждом запуске `main.py` добавляются **новые** пользователи и заказы (таблицы не очищаются). Для чистого эксперимента:

```sql
TRUNCATE orders, users RESTART IDENTITY CASCADE;
```

или пересоздайте базу.

### Расширение проекта

Идеи для доработки:

- методы `get_user_by_id`, `delete_user`, `list_orders`;
- миграции через Alembic;
- async-версия на `asyncpg`;
- REST API на FastAPI поверх `PostgresDriver`.

## Лицензия

Учебный проект — используйте свободно в учебных целях.

## Автор

[Oleg Nifontov](https://github.com/nifontovoleg)

