"""
Тесты обработки ошибок (тест №10).

10. Обработка недоступности сервиса (UNAVAILABLE)
"""

import allure
import grpc
import pytest

import service_pb2
import service_pb2_grpc


def _test_service_unavailable():
    """
    Вызов метода при неверном адресе сервера.
    Ожидаемый результат: gRPC-статус UNAVAILABLE,
    клиент корректно обрабатывает исключение.
    """
    # Создаём канал к несуществующему серверу
    channel = grpc.insecure_channel("localhost:19999")
    unavailable_stub = service_pb2_grpc.MyServiceStub(channel)

    request = service_pb2.GetRequest(id=1)

    with pytest.raises(grpc.RpcError) as exc_info:
        unavailable_stub.GetItem(request, timeout=2)

    # Проверяем, что статус UNAVAILABLE
    assert exc_info.value.code() == grpc.StatusCode.UNAVAILABLE

    channel.close()


# ============================================================================
# Тест №10. Обработка недоступности сервиса
# ============================================================================
@allure.feature("Error Handling")
@allure.story("Сервис недоступен")
@allure.severity(allure.severity_level.CRITICAL)
def test_service_unavailable():
    """
    Вызов метода при неверном адресе сервера.
    Ожидаемый результат: gRPC-статус UNAVAILABLE,
    клиент корректно обрабатывает исключение.
    """
    # Создаём канал к несуществующему серверу
    channel = grpc.insecure_channel("localhost:19999")
    unavailable_stub = service_pb2_grpc.MyServiceStub(channel)

    request = service_pb2.GetRequest(id=1)

    try:
        unavailable_stub.GetItem(request, timeout=2)
        pytest.fail("Expected RpcError was not raised")
    except grpc.RpcError as exc:
        # На Windows при подключении к несуществующему порту
        # может быть как UNAVAILABLE, так и DEADLINE_EXCEEDED
        # в зависимости от версии gRPC и ОС
        assert exc.code() in (
            grpc.StatusCode.UNAVAILABLE,
            grpc.StatusCode.DEADLINE_EXCEEDED,
        ), f"Expected UNAVAILABLE or DEADLINE_EXCEEDED, got {exc.code()}"
    finally:
        channel.close()
