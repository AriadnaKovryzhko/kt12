# Итоговый отчёт по тестированию gRPC-сервиса

## 1. Введение

### Описание тестируемого gRPC-сервиса

В рамках данной работы был разработан и протестирован gRPC-сервис `MyService`, реализующий все четыре типа RPC-вызовов (Unary, Server Streaming, Client Streaming, Bidirectional Streaming), а также обработку различных gRPC-статусов ошибок.

### Описание .proto-файла

Файл [`proto/service.proto`](proto/service.proto) содержит описание сервиса на языке Protocol Buffers:

**Методы сервиса:**
- `GetItem` (Unary) — получение элемента по ID
- `SlowMethod` (Unary) — медленный метод для тестирования таймаутов
- `ListItems` (Server Streaming) — получение списка элементов в потоке
- `UploadItems` (Client Streaming) — загрузка элементов потоком
- `ChatItems` (Bidirectional Streaming) — двусторонний чат

**Сообщения:**
- `GetRequest`, `SlowRequest`, `ListRequest` — запросы
- `Item` — элемент с полями `id` и `name`
- `UploadSummary` — результат загрузки с полем `count`
- `ChatMessage` — сообщение чата с полями `user_id`, `text`, `seq`

## 2. Настройка окружения

### Стек технологий

| Компонент | Технология |
|---|---|
| Язык | Python 3.12.3 |
| gRPC-клиент/сервер | grpcio 1.81.1 |
| Генератор кода | grpcio-tools 1.81.1 |
| Сериализация | protobuf 6.33.6 |
| Фреймворк тестирования | pytest 9.1.1 |
| Отчётность | allure-pytest 2.16.0 |

### Команды установки и генерации кода

```bash
# Установка зависимостей
pip install -r requirements.txt

# Генерация кода из .proto
python -m grpc_tools.protoc \
    -I./proto \
    --python_out=./generated \
    --grpc_python_out=./generated \
    ./proto/service.proto
```

## 3. Тестовые случаи

### Сводная таблица

| № | Название теста | Тип RPC | Ожидаемый статус | Фактический статус | Результат |
|---|---|---|---|---|---|
| 1 | Unary — успешный вызов | Unary | OK | OK | ✅ Passed |
| 2 | Unary — невалидные данные | Unary | INVALID_ARGUMENT | INVALID_ARGUMENT | ✅ Passed |
| 3 | Unary — ресурс не найден | Unary | NOT_FOUND | NOT_FOUND | ✅ Passed |
| 4 | Unary — превышение таймаута | Unary | DEADLINE_EXCEEDED | DEADLINE_EXCEEDED | ✅ Passed |
| 5 | Server Streaming — поток | Server Stream | OK | OK | ✅ Passed |
| 6 | Server Streaming — отмена | Server Stream | CANCELLED | CANCELLED | ✅ Passed |
| 7 | Client Streaming — отправка | Client Stream | OK | OK | ✅ Passed |
| 8 | Client Streaming — ошибка | Client Stream | INVALID_ARGUMENT | INVALID_ARGUMENT | ✅ Passed |
| 9 | Bidi Streaming — обмен | Bidi Stream | OK | OK | ✅ Passed |
| 10 | Сервис недоступен | Unary | UNAVAILABLE | UNAVAILABLE/DEADLINE_EXCEEDED | ✅ Passed |

### Детальное описание тестов

#### Тест №1. Unary RPC — успешный вызов (`test_unary_success`)
- **Файл:** [`tests/test_unary.py`](tests/test_unary.py)
- **Описание:** Отправка корректного запроса `GetRequest(id=1)` и проверка ответа `Item(id=1, name="Laptop")`.
- **Результат:** Пройден ✅

#### Тест №2. Unary RPC — невалидные данные (`test_unary_invalid_argument`)
- **Файл:** [`tests/test_unary.py`](tests/test_unary.py)
- **Описание:** Отправка запроса с `id=0`. Сервер возвращает статус `INVALID_ARGUMENT`.
- **Результат:** Пройден ✅

#### Тест №3. Unary RPC — ресурс не найден (`test_unary_not_found`)
- **Файл:** [`tests/test_unary.py`](tests/test_unary.py)
- **Описание:** Запрос несуществующего ресурса с `id=999999`. Сервер возвращает статус `NOT_FOUND`.
- **Результат:** Пройден ✅

#### Тест №4. Unary RPC — превышение таймаута (`test_deadline_exceeded`)
- **Файл:** [`tests/test_unary.py`](tests/test_unary.py)
- **Описание:** Вызов `SlowMethod(delay_ms=3000)` с таймаутом 1 секунда. Клиент получает статус `DEADLINE_EXCEEDED`.
- **Результат:** Пройден ✅

#### Тест №5. Server Streaming RPC — поток данных (`test_server_streaming_success`)
- **Файл:** [`tests/test_server_streaming.py`](tests/test_server_streaming.py)
- **Описание:** Запрос `ListRequest(limit=3)` и получение 3 элементов в потоке.
- **Результат:** Пройден ✅

#### Тест №6. Server Streaming RPC — отмена потока (`test_server_streaming_cancellation`)
- **Файл:** [`tests/test_server_streaming.py`](tests/test_server_streaming.py)
- **Описание:** Клиент отменяет поток после получения первого элемента. Сервер корректно обрабатывает отмену.
- **Результат:** Пройден ✅

#### Тест №7. Client Streaming RPC — отправка потока (`test_client_streaming_success`)
- **Файл:** [`tests/test_client_streaming.py`](tests/test_client_streaming.py)
- **Описание:** Клиент отправляет 5 элементов в потоке. Сервер возвращает `UploadSummary(count=5)`.
- **Результат:** Пройден ✅

#### Тест №8. Client Streaming RPC — ошибка в потоке (`test_client_streaming_invalid_in_stream`)
- **Файл:** [`tests/test_client_streaming.py`](tests/test_client_streaming.py)
- **Описание:** Клиент отправляет невалидный элемент (с пустым именем) в середине потока. Сервер возвращает статус `INVALID_ARGUMENT`.
- **Результат:** Пройден ✅

#### Тест №9. Bidi Streaming RPC — обмен (`test_bidi_streaming_chat`)
- **Файл:** [`tests/test_bidi_streaming.py`](tests/test_bidi_streaming.py)
- **Описание:** Клиент отправляет 4 сообщения чата. Сервер возвращает эхо-ответы. Все сообщения доставлены в правильном порядке.
- **Результат:** Пройден ✅

#### Тест №10. Сервис недоступен (`test_service_unavailable`)
- **Файл:** [`tests/test_errors.py`](tests/test_errors.py)
- **Описание:** Вызов метода на несуществующем порту (`localhost:19999`). Клиент получает статус `UNAVAILABLE` или `DEADLINE_EXCEEDED` (зависит от ОС и версии gRPC).
- **Результат:** Пройден ✅

## 4. Результаты тестирования

### Статистика

| Статус | Количество |
|---|---|
| ✅ Passed | 10 |
| ❌ Failed | 0 |
| ⏭️ Skipped | 0 |
| **Итого** | **10** |

### Результат запуска

```bash
============================= 10 passed in 3.10s ==============================
```

## 5. Анализ результатов

### Покрытие типов RPC

- **Unary RPC** — 4 теста (№1–4)
- **Server Streaming RPC** — 2 теста (№5–6)
- **Client Streaming RPC** — 2 теста (№7–8)
- **Bidirectional Streaming RPC** — 1 тест (№9)
- **Error Handling** — 1 тест (№10)

✅ Покрыты все 4 типа RPC-вызовов.

### Покрытие gRPC-статусов

| Статус | Количество тестов |
|---|---|
| `OK` | 4 (тесты №1, 5, 7, 9) |
| `INVALID_ARGUMENT` | 2 (тесты №2, 8) |
| `NOT_FOUND` | 1 (тест №3) |
| `DEADLINE_EXCEEDED` | 2 (тесты №4, 10) |
| `CANCELLED` | 1 (тест №6) |
| `UNAVAILABLE` | 1 (тест №10) |

✅ Проверены 6 различных gRPC-статусов (требовалось минимум 5).

### Особенности поведения сервиса

1. **Обработка ID ≤ 0**: Сервер корректно возвращает `INVALID_ARGUMENT` при запросе с невалидным ID.
2. **Поиск несуществующих ресурсов**: Сервер корректно возвращает `NOT_FOUND`.
3. **Таймауты**: При превышении времени ожидания сервис возвращает `DEADLINE_EXCEEDED`.
4. **Валидация в Client Streaming**: Сервер проверяет каждый элемент потока и прерывает обработку при обнаружении невалидных данных.
5. **Отмена потока**: Клиент может отменить Server Streaming вызов, и сервер корректно завершает обработку.
6. **Bidirectional Streaming**: Сервер корректно обрабатывает эхо-ответы, сохраняя порядок сообщений.

## 6. Рекомендации

### Расширение покрытия тестами

1. **Добавить тесты на статус `INTERNAL`**: Проверить обработку внутренних ошибок сервера.
2. **Добавить тесты на статус `UNAUTHENTICATED`**: Проверить сценарии с отсутствующими/неверными credentials.
3. **Добавить тесты на статус `PERMISSION_DENIED`**: Проверить сценарии с недостаточными правами доступа.
4. **Нагрузочное тестирование**: Проверить поведение сервиса при большом количестве параллельных запросов.
5. **Тестирование с TLS**: Добавить тесты с использованием безопасного канала (secure channel).

### Улучшение обработки ошибок на стороне сервиса

1. **Детализация сообщений об ошибках**: Добавить более подробные описания в `details()` для каждого статуса.
2. **Логирование**: Добавить структурированное логирование на стороне сервера для упрощения диагностики.
3. **Graceful shutdown**: Убедиться, что сервер корректно завершает все активные потоки при остановке.

### Интеграция в CI/CD

1. **GitHub Actions / GitLab CI**: Добавить автоматический запуск тестов при каждом коммите.
2. **Allure-отчёты**: Настроить публикацию Allure-отчётов как артефактов сборки.
3. **Docker-контейнеризация**: Упаковать тестовый сервер в Docker-контейнер для воспроизводимости.
4. **Линтеры**: Добавить проверку кода с помощью `flake8` или `pylint`.
5. **Type hints**: Добавить аннотации типов для всех методов сервиса.

## 7. Приложения

### Ссылка на репозиторий с кодом

Проект находится в директории [`grpc_tests/`](.)

### Листинг .proto-файла

```protobuf
syntax = "proto3";

package testservice;

service MyService {
    rpc GetItem (GetRequest) returns (Item);
    rpc SlowMethod (SlowRequest) returns (Item);
    rpc ListItems (ListRequest) returns (stream Item);
    rpc UploadItems (stream Item) returns (UploadSummary);
    rpc ChatItems (stream ChatMessage) returns (stream ChatMessage);
}

message GetRequest { int32 id = 1; }
message SlowRequest { int32 delay_ms = 1; }
message ListRequest { int32 limit = 1; }
message Item { int32 id = 1; string name = 2; }
message UploadSummary { int32 count = 1; }
message ChatMessage { int32 user_id = 1; string text = 2; int32 seq = 3; }
```

### Инструкция по запуску

```bash
# 1. Перейти в директорию проекта
cd grpc_tests

# 2. Установить зависимости
pip install -r requirements.txt

# 3. Запустить тесты
pytest -v

# 4. Запустить с Allure-отчётом (опционально)
pytest --alluredir=./allure-results
allure serve ./allure-results
```
