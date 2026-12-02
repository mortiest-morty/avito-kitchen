# Avito Kitchen API MVP

Бэкенд-сервис для доставки еды (тестовое задание для стажёра Backend в Авито - https://github.com/avito-tech/tech-internship/blob/main/Tech%20Internships/Backend/Backend-trainee-assignment-autumn-2026/Backend-trainee-assignment-autumn-2026.md). 
Проект — MVP системы, в которой клиенты просматривают меню ресторанов и делают заказы, а рестораны (заведения) автоматически принимают эти заказы.

## Архитектура и стек

- **Язык:** Python 3.11
- **Фреймворк:** FastAPI (основной API)
- **База данных:** PostgreSQL
- **ORM:** SQLAlchemy
- **Инфраструктура:** Docker, Docker Compose
- **Взаимодействие:** REST API (HTTP/JSON)

### Схема системы (C4 Level 2)

Проект состоит из трёх контейнеров, которые поднимаются одной командой:

1. **`db`** (PostgreSQL) — хранение данных (рестораны, продукты, заказы).
2. **`main-api`** (FastAPI) — основное API для клиентов и ресторанов, обрабатывает бизнес-логику.
3. **`restaurant-service`** (Python Worker) — эмулятор ресторана. Раз в 5 секунд опрашивает `main-api`, забирает новые заказы и переводит их в статус `accepted`.

Диаграмма архитектуры в формате PlantUML: [`docs/architecture.puml`](docs/architecture.puml).

## Быстрый старт

Нужны только установленные Docker и Docker Compose.

1. Клонируйте репозиторий:

   ```bash
   git clone <ссылка-на-репозиторий>
   cd avito-kitchen
   ```

2. Запустите проект одной командой:

   ```bash
   docker-compose up --build
   ```

После запуска приложение доступно по адресам:

- Swagger UI (документация): <http://localhost:8000/docs>
- OpenAPI JSON (схема): <http://localhost:8000/openapi.json>

## Пользовательские сценарии (CJM)

Основной сценарий клиента (Customer Journey Map):

1. Клиент запрашивает список доступных ресторанов (`GET /restaurants`).
2. Выбирает ресторан и смотрит его меню (`GET /restaurants/{id}/menu`).
3. Формирует и отправляет заказ (`POST /orders`).
4. Заказ сохраняется в БД со статусом `new`.
5. Сервис заведения в фоне забирает заказ (`GET /orders?status=new`) и меняет его статус на `accepted` (`PATCH /orders/{id}/status`).

Диаграмма сценария в формате PlantUML: [`docs/cjm.puml`](docs/cjm.puml).

## Схема базы данных

В базе данных четыре таблицы:

| Таблица | Назначение | Поля |
|---|---|---|
| `restaurants` | Заведения | `id`, `name`, `is_active` |
| `products` | Меню заведений | `id`, `restaurant_id`, `name`, `price` |
| `orders` | Заказы клиентов | `id`, `restaurant_id`, `status`, `total_price` |
| `order_items` | Позиции заказа | `id`, `order_id`, `product_id`, `quantity` |

## Пример работы

Логи работы сервисов. Контейнер `avito_restaurant` принимает заказы из основного API:

![Логи сервисов](docs/terminal.png)

Swagger UI. Все методы API описаны автоматически:

![Swagger UI](docs/swagger.png)

## Принятые упрощения (для MVP)

В соответствии с заданием некоторые аспекты намеренно упрощены:

- **Аутентификация и авторизация:** не реализованы (по условиям задания).
- **Миграции БД:** вместо Alembic таблицы создаются автоматически через `Base.metadata.create_all` при старте приложения. Для production нужно добавить Alembic.
- **Обмен сообщениями:** сервис заведения — HTTP-поллер (раз в 5 секунд), чтобы не разворачивать тяжёлую инфраструктуру (RabbitMQ / Kafka).
- **Обработка ошибок:** реализована базовая валидация, например 404 при запросе несуществующего ресторана или продукта.
