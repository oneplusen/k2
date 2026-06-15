# Модуль обліку замовлень

Невеликий REST-сервіс для ERP-системи: клієнти, товари, замовлення з автоматичним розрахунком суми.

## Швидкий старт

### Локально

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python run.py
```

Сервіс буде доступний на http://localhost:5000

- **API**: http://localhost:5000/api/...
- **UI**: http://localhost:5000/ (HTML-форма для швидкого тестування)

### Docker

```bash
docker compose up --build
```

### Тести

```bash
pytest -v
```

## Структура проєкту

```
k2/
├── app/
│   ├── __init__.py      # Flask app factory
│   ├── config.py        # конфігурація (SQLite за замовчуванням)
│   ├── extensions.py    # SQLAlchemy
│   ├── models.py        # Client, Product, Order, OrderItem
│   ├── schemas.py       # Pydantic-схеми валідації
│   ├── services.py      # бізнес-логіка
│   ├── routes.py        # REST API endpoints
│   └── templates/
│       └── index.html   # простий UI
├── frontend/
│   └── api.ts           # TypeScript API-клієнт
├── tests/
│   └── test_api.py      # pytest-тести
├── run.py               # точка входу
├── Dockerfile
├── docker-compose.yml
└── requirements.txt
```

## API

| Метод | Endpoint | Опис |
|-------|----------|------|
| POST | `/api/clients` | Створити клієнта |
| GET | `/api/clients` | Список клієнтів |
| POST | `/api/products` | Створити товар |
| GET | `/api/products` | Список товарів |
| POST | `/api/orders` | Створити замовлення |
| GET | `/api/clients/{id}/orders` | Замовлення клієнта |

### Приклади

**Створити клієнта:**
```json
POST /api/clients
{ "name": "ТОВ «Приклад»", "email": "info@example.com" }
```

**Створити товар:**
```json
POST /api/products
{ "name": "Консультація", "price": 1500.00 }
```

**Створити замовлення:**
```json
POST /api/orders
{
  "client_id": 1,
  "items": [
    { "product_id": 1, "quantity": 2 },
    { "product_id": 2, "quantity": 1 }
  ]
}
```

Відповідь містить автоматично розраховану `total_amount`.

## Бізнес-правила

1. **Замовлення без клієнта** — повертає 404, якщо `client_id` не існує
2. **Мінімум один товар** — валідація на рівні Pydantic (`items` не може бути порожнім)
3. **Автоматичний розрахунок суми** — `total_amount = Σ(unit_price × quantity)`; ціна фіксується в `OrderItem` на момент створення замовлення

## Обраний підхід

**Flask + SQLAlchemy + Pydantic + SQLite**

- **Flask** — мінімалістичний, добре підходить для невеликого модуля без зайвої складності
- **SQLAlchemy** — ORM з чіткими моделями та зв'язками; легко переключити на PostgreSQL через `DATABASE_URL`
- **Pydantic** — валідація вхідних даних окремо від бізнес-логіки; зрозумілі повідомлення про помилки
- **SQLite** — zero-config для локальної розробки та демо; для production достатньо змінити URI
- **Шар services** — бізнес-правила відокремлені від HTTP-шару; routes лише парсять запит і повертають відповідь
- **OrderItem.unit_price** — snapshot ціни на момент замовлення (ERP-патерн: ціна товару може змінитися, але історичні замовлення залишаються коректними)

**TypeScript-клієнт** (`frontend/api.ts`) — типобезпечна інтеграція для frontend або інших сервісів.

## Змінні середовища

| Змінна | За замовчуванням | Опис |
|--------|------------------|------|
| `DATABASE_URL` | `sqlite:///orders.db` | URI бази даних (PostgreSQL: `postgresql://user:pass@host/db`) |
