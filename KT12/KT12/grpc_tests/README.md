# Проект: gRPC-тестирование (KT12)

## Описание

Данный проект представляет собой набор автоматизированных тестов для gRPC-сервиса, реализующего все четыре типа RPC-вызовов (Unary, Server Streaming, Client Streaming, Bidirectional Streaming), а также обработку различных gRPC-статусов ошибок.

## Структура проекта

```
grpc_tests/
├── proto/
│   └── service.proto           # описание gRPC-сервиса
├── generated/
│   ├── service_pb2.py          # сгенерированный код сообщений
│   └── service_pb2_grpc.py     # сгенерированный код сервиса
├── tests/
│   ├── test_unary.py           # тесты Unary RPC (№1–4)
│   ├── test_server_streaming.py # тесты Server Streaming RPC (№5–6)
│   ├── test_client_streaming.py # тесты Client Streaming RPC (№7–8)
│   ├── test_bidi_streaming.py  # тесты Bidirectional Streaming RPC (№9)
│   └── test_errors.py          # тест обработки недоступности (№10)
├── conftest.py                 # фикстуры (сервер, канал, stub)
├── pytest.ini                  # конфигурация pytest
├── requirements.txt            # зависимости
└── README.md                   # данный файл
```

## Стек технологий

| Компонент | Технология |
|---|---|
| Язык | Python 3.8+ |
| gRPC-клиент/сервер | `grpcio` |
| Генератор кода | `grpcio-tools` |
| Сериализация | `protobuf` |
| Фреймворк тестирования | `pytest` |
| Отчётность | `allure-pytest` (опционально) |

## Установка и запуск

### 1. Установка зависимостей

```bash
cd grpc_tests
pip install -r requirements.txt
```

### 2. Генерация кода из .proto (если нужно перегенерировать)

```bash
python -m grpc_tools.protoc \
    -I./proto \
    --python_out=./generated \
    --grpc_python_out=./generated \
    ./proto/service.proto
```

### 3. Запуск тестов

```bash
# Запуск всех тестов
pytest -v

# Запуск с Allure-отчётом
pytest --alluredir=./allure-results
allure serve ./allure-results
```

## Тестовые случаи

| № | Название теста | Тип RPC | Ожидаемый статус | Файл |
|---|---|---|---|---|
| 1 | Unary — успешный вызов | Unary | OK | `test_unary.py` |
| 2 | Unary — невалидные данные | Unary | INVALID_ARGUMENT | `test_unary.py` |
| 3 | Unary — ресурс не найден | Unary | NOT_FOUND | `test_unary.py` |
| 4 | Unary — превышение таймаута | Unary | DEADLINE_EXCEEDED | `test_unary.py` |
| 5 | Server Streaming — поток | Server Stream | OK | `test_server_streaming.py` |
| 6 | Server Streaming — отмена | Server Stream | CANCELLED | `test_server_streaming.py` |
| 7 | Client Streaming — отправка | Client Stream | OK | `test_client_streaming.py` |
| 8 | Client Streaming — ошибка | Client Stream | INVALID_ARGUMENT | `test_client_streaming.py` |
| 9 | Bidi Streaming — обмен | Bidi Stream | OK | `test_bidi_streaming.py` |
| 10 | Сервис недоступен | Unary | UNAVAILABLE | `test_errors.py` |

## Проверяемые gRPC-статусы

- ✅ `OK` — успешные вызовы
- ✅ `INVALID_ARGUMENT` — невалидные данные
- ✅ `NOT_FOUND` — ресурс не найден
- ✅ `DEADLINE_EXCEEDED` — превышение таймаута
- ✅ `CANCELLED` — отмена вызова клиентом
- ✅ `UNAVAILABLE` — сервис недоступен

## Описание .proto-файла

Сервис `MyService` содержит следующие методы:

- **GetItem** (Unary) — получение элемента по ID
- **SlowMethod** (Unary) — медленный метод для тестирования таймаутов
- **ListItems** (Server Streaming) — получение списка элементов в потоке
- **UploadItems** (Client Streaming) — загрузка элементов потоком
- **ChatItems** (Bidirectional Streaming) — двусторонний чат