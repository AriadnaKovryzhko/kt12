"""
Тесты Client Streaming RPC (тесты №7–8).

7. Client Streaming — отправка потока данных
8. Client Streaming — ошибка в середине потока
"""

import allure
import grpc
import pytest

import service_pb2


def _generate_valid_items(count: int = 5):
    """Генератор корректных элементов."""
    for i in range(count):
        yield service_pb2.Item(id=i + 1, name=f"item_{i + 1}")


def _generate_items_with_invalid():
    """Генератор с некорректным элементом в середине потока."""
    yield service_pb2.Item(id=1, name="valid_item_1")
    yield service_pb2.Item(id=2, name="valid_item_2")
    # Некорректный элемент: пустое имя
    yield service_pb2.Item(id=3, name="")
    yield service_pb2.Item(id=4, name="valid_item_4")


# ============================================================================
# Тест №7. Client Streaming RPC — отправка потока данных
# ============================================================================
@allure.feature("Client Streaming")
@allure.story("Отправка потока данных")
@allure.severity(allure.severity_level.CRITICAL)
def test_client_streaming_success(stub):
    """
    Клиент отправляет несколько сообщений в потоке,
    сервер возвращает агрегированный результат.
    Ожидаемый результат: ответ содержит корректно агрегированные данные, статус OK.
    """
    response = stub.UploadItems(_generate_valid_items(5), timeout=10)

    assert response.count == 5


# ============================================================================
# Тест №8. Client Streaming RPC — ошибка в середине потока
# ============================================================================
@allure.feature("Client Streaming")
@allure.story("Ошибка в середине потока")
@allure.severity(allure.severity_level.NORMAL)
def test_client_streaming_invalid_in_stream(stub):
    """
    Клиент отправляет невалидное сообщение в середине потока.
    Ожидаемый результат: gRPC-статус INVALID_ARGUMENT, поток прерывается.
    """
    with pytest.raises(grpc.RpcError) as exc_info:
        stub.UploadItems(_generate_items_with_invalid(), timeout=10)

    assert exc_info.value.code() == grpc.StatusCode.INVALID_ARGUMENT
    assert "Invalid item" in exc_info.value.details()
