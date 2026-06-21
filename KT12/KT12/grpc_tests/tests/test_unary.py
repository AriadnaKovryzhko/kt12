"""
Тесты Unary RPC (тесты №1–4).

1. Unary — успешный вызов
2. Unary — невалидные данные (INVALID_ARGUMENT)
3. Unary — ресурс не найден (NOT_FOUND)
4. Unary — превышение таймаута (DEADLINE_EXCEEDED)
"""

import allure
import grpc
import pytest

import service_pb2


# ============================================================================
# Тест №1. Unary RPC — успешный вызов
# ============================================================================
@allure.feature("Unary RPC")
@allure.story("Успешный вызов")
@allure.severity(allure.severity_level.CRITICAL)
def test_unary_success(stub):
    """
    Отправка корректного запроса и проверка корректного ответа.
    Ожидаемый результат: статус OK, ответ содержит ожидаемые данные.
    """
    request = service_pb2.GetRequest(id=1)
    response = stub.GetItem(request, timeout=5)

    assert response.id == 1
    assert response.name == "Laptop"


# ============================================================================
# Тест №2. Unary RPC — невалидные входные данные
# ============================================================================
@allure.feature("Unary RPC")
@allure.story("Невалидные входные данные")
@allure.severity(allure.severity_level.NORMAL)
def test_unary_invalid_argument(stub):
    """
    Отправка запроса с некорректными данными (id <= 0).
    Ожидаемый результат: gRPC-статус INVALID_ARGUMENT.
    """
    request = service_pb2.GetRequest(id=0)  # Некорректный id

    with pytest.raises(grpc.RpcError) as exc_info:
        stub.GetItem(request, timeout=5)

    assert exc_info.value.code() == grpc.StatusCode.INVALID_ARGUMENT
    assert "Invalid id" in exc_info.value.details()


# ============================================================================
# Тест №3. Unary RPC — ресурс не найден
# ============================================================================
@allure.feature("Unary RPC")
@allure.story("Ресурс не найден")
@allure.severity(allure.severity_level.NORMAL)
def test_unary_not_found(stub):
    """
    Запрос несуществующего ресурса (пользователя с несуществующим ID).
    Ожидаемый результат: gRPC-статус NOT_FOUND.
    """
    request = service_pb2.GetRequest(id=999999)  # Несуществующий id

    with pytest.raises(grpc.RpcError) as exc_info:
        stub.GetItem(request, timeout=5)

    assert exc_info.value.code() == grpc.StatusCode.NOT_FOUND
    assert "not found" in exc_info.value.details()


# ============================================================================
# Тест №4. Unary RPC — превышение таймаута (Deadline)
# ============================================================================
@allure.feature("Unary RPC")
@allure.story("Превышение таймаута")
@allure.severity(allure.severity_level.NORMAL)
def test_deadline_exceeded(stub):
    """
    Установка короткого timeout при вызове «медленного» метода.
    Ожидаемый результат: gRPC-статус DEADLINE_EXCEEDED.
    """
    request = service_pb2.SlowRequest(delay_ms=3000)  # Сервер "спит" 3 сек

    with pytest.raises(grpc.RpcError) as exc_info:
        stub.SlowMethod(request, timeout=1)  # Таймаут 1 сек

    assert exc_info.value.code() == grpc.StatusCode.DEADLINE_EXCEEDED
