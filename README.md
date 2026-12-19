# DonatHub

Тестовый веб-магазин игровых услуг (донат, пополнение Steam и Epic Games, игры, аккаунты, подписки) с чат-ботом поддержки. Оплата имитируется, реальные платежи не проводятся.

## Возможности

- Регистрация и вход, пароли хранятся в виде bcrypt-хэшей, авторизация через JWT
- Роли пользователей: `user` и `admin` (создавать товары может только админ)
- Каталог товаров: донат, игры, аккаунты и предметы, подписки
- Пополнение Steam и Epic Games с расчётом комиссии 10% на сервере
- Чат-бот поддержки: сессии, история переписки, ответы по ключевым словам
- История доступна только владельцу сессии
- Логирование запросов и ошибок (Loguru), автотесты на временной БД

## Стек

Python 3.10.11, FastAPI, SQLAlchemy, Alembic, SQLite, Pydantic, PyJWT, bcrypt, Loguru, pytest.

## Структура проекта

```text
donat_shop/
├── alembic/            миграции БД
├── alembic.ini
├── app/
│   ├── main.py         создание приложения
│   ├── api/
│   │   ├── deps.py     зависимости (БД, текущий пользователь, админ)
│   │   └── routes/     эндпоинты: auth, products, topup, chat
│   ├── core/           БД, JWT и хэширование, логирование, middleware, комиссия
│   ├── models/         SQLAlchemy-модели: User, Product, ChatSession, Message
│   ├── repositories/   работа с БД для чата
│   ├── schemas/        Pydantic-схемы запросов и ответов
│   └── services/       логика бота
├── static/             фронтенд: index.html, style.css, app.js
├── tests/              автотесты
├── seed.py             начальные данные: админ и каталог
└── requirements.txt
```

## Установка и запуск

1. Создать виртуальное окружение и установить зависимости:

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

На Linux и macOS активация: `source venv/bin/activate`.

2. Применить миграции (создаст файл `shop.db`):

```bash
alembic upgrade head
```

3. Заполнить базу начальными данными:

```bash
python seed.py
```

Создаётся администратор `admin` с паролем `admin123` и каталог товаров.

4. Запустить приложение:

```bash
uvicorn app.main:app --reload
```

Сайт: http://127.0.0.1:8000

Документация API (Swagger UI): http://127.0.0.1:8000/docs

Сайт нужно открывать именно по этому адресу, а не файлом `index.html` из папки.

## Тесты

```bash
python -m pytest -v
```

Тесты используют временную базу данных в памяти и не затрагивают `shop.db`.

## Переменные окружения

| Переменная | Описание |
|---|---|
| `SECRET_KEY` | ключ подписи JWT, по умолчанию стоит тестовое значение |

## API

| Метод | Путь | Доступ | Описание |
|---|---|---|---|
| POST | `/auth/register` | все | регистрация |
| POST | `/auth/login` | все | вход, возвращает JWT |
| GET | `/auth/me` | пользователь | текущий пользователь |
| GET | `/products` | все | каталог, фильтры `section` и `game` |
| GET | `/products/{id}` | все | один товар |
| POST | `/products` | админ | создать товар |
| GET | `/topup/quote` | все | расчёт суммы к оплате с комиссией |
| POST | `/chat/session` | пользователь | создать сессию чата |
| GET | `/chat/sessions` | пользователь | список своих сессий |
| POST | `/chat/message` | пользователь | отправить сообщение, получить ответ бота |
| GET | `/chat/history/{session_id}` | владелец сессии | история диалога |

## Примеры запросов

Регистрация:

```bash
curl -X POST http://127.0.0.1:8000/auth/register -H "Content-Type: application/json" -d "{\"username\": \"alice\", \"password\": \"secret1\"}"
```

Вход (в ответе поле `access_token`):

```bash
curl -X POST http://127.0.0.1:8000/auth/login -d "username=alice&password=secret1"
```

Создать сессию чата:

```bash
curl -X POST http://127.0.0.1:8000/chat/session -H "Authorization: Bearer <токен>"
```

Отправить сообщение:

```bash
curl -X POST http://127.0.0.1:8000/chat/message -H "Authorization: Bearer <токен>" -H "Content-Type: application/json" -d "{\"session_id\": 1, \"text\": \"хочу возврат\"}"
```

История диалога:

```bash
curl http://127.0.0.1:8000/chat/history/1 -H "Authorization: Bearer