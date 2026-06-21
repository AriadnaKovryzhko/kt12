"""
Тесты Server Streaming RPC (тесты №5–6).

5. Server Streaming — получение потока данных
6. Server Streaming — отмена потока клиентом
"""

import allure
import grpc
import pytest

import service_pb2


# ============================================================================
# Тест №5. Server Streaming RPC — получение потока данных
# ============================================================================
@allure.feature("Server Streaming")
@allure.story("Получение потока данных")
@allure.severity(allure.severity_level.CRITICAL)
def test_server_streaming_success(stub):
    """
    Вызов метода, возвращающего поток сообщений.
    Ожидаемый результат: получено ожидаемое количество сообщений,
    порядок корректен, статус OK.
    """
    request = service_pb2.ListRequest(limit=3)
    responses = list(stub.ListItems(request, timeout=10))

    assert len(responses) == 3
    # Проверяем, что элементы идут по порядку из базы
    assert responses[0].id == 1
    assert responses[0].name == "Laptop"
    assert responses[1].id == 2
    assert responses[1].name == "Mouse"
    assert responses[2].id == 3
    assert responses[2].name == "Keyboard"


# ============================================================================
# Тест №6. Server Streaming RPC — отмена потока клиентом
# ============================================================================
@allure.feature("Server Streaming")
@allure.story("Отмена потока клиентом")
@allure.severity(allure.severity_level.NORMAL)
def test_server_streaming_cancellation(stub):
    """
    Клиент отменяет вызов (cancel()) в середине получения потока.
    Ожидаемый результат: gRPC-статус CANCELLED.
    """
    request = service_pb2.ListRequest(limit=10)
    response_iterator = stub.ListItems(request, timeout=10)

    # Получаем первый элемент (проверяем, что стрим работает)
    first = next(response_iterator)
    assert first.id == 1

    # Отменяем оставшуюся часть потока
    response_iterator.cancel()

    # При попытке получить следующий элемент — получаем исключение
    with pytest.raises(grpc.RpcError):
        next(response_iterator)
