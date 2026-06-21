"""
conftest.py — фикстуры pytest для gRPC-тестирования.

Содержит:
- Тестовый gRPC-сервер (MyServiceServicer), реализующий все 4 типа RPC.
- Фикстуры: grpc_server, grpc_channel, stub.
"""

from concurrent.futures import ThreadPoolExecutor
import time
from typing import Generator

import grpc
import pytest

import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), "generated"))

import service_pb2
import service_pb2_grpc

# ---------------------------------------------------------------------------
# Тестовая база данных (in-memory)
# ---------------------------------------------------------------------------
ITEMS_DB = {
    1: service_pb2.Item(id=1, name="Laptop"),
    2: service_pb2.Item(id=2, name="Mouse"),
    3: service_pb2.Item(id=3, name="Keyboard"),
    4: service_pb2.Item(id=4, name="Monitor"),
    5: service_pb2.Item(id=5, name="Headset"),
}


# ---------------------------------------------------------------------------
# Реализация gRPC-сервиса
# ---------------------------------------------------------------------------
class MyServiceServicer(service_pb2_grpc.MyServiceServicer):
    """Тестовая реализация MyService."""

    # ---- Unary RPC ----

    def GetItem(self, request: service_pb2.GetRequest, context: grpc.ServicerContext) -> service_pb2.Item:
        if request.id <= 0:
            context.set_code(grpc.StatusCode.INVALID_ARGUMENT)
            context.set_details(f"Invalid id: {request.id}. Must be positive.")
            return service_pb2.Item()

        item = ITEMS_DB.get(request.id)
        if item is None:
            context.set_code(grpc.StatusCode.NOT_FOUND)
            context.set_details(f"Item with id={request.id} not found.")
            return service_pb2.Item()

        return item

    def SlowMethod(self, request: service_pb2.SlowRequest, context: grpc.ServicerContext) -> service_pb2.Item:
        delay_sec = request.delay_ms / 1000.0
        time.sleep(delay_sec)
        return service_pb2.Item(id=1, name="Slow Response")

    # ---- Server Streaming RPC ----

    def ListItems(self, request: service_pb2.ListRequest, context: grpc.ServicerContext) -> Generator[service_pb2.Item, None, None]:
        limit = max(0, request.limit)
        count = 0
        for item in ITEMS_DB.values():
            if count >= limit:
                break
            # Проверяем, не отменил ли клиент
            if context.is_active():
                yield item
                count += 1
            else:
                break

    # ---- Client Streaming RPC ----

    def UploadItems(self, request_iterator: Generator[service_pb2.Item, None, None], context: grpc.ServicerContext) -> service_pb2.UploadSummary:
        count = 0
        for item in request_iterator:
            if item.id <= 0 or item.name == "":
                context.set_code(grpc.StatusCode.INVALID_ARGUMENT)
                context.set_details(f"Invalid item at position {count}: id={item.id}, name='{item.name}'")
                return service_pb2.UploadSummary()
            count += 1
        return service_pb2.UploadSummary(count=count)

    # ---- Bidirectional Streaming RPC ----

    def ChatItems(self, request_iterator: Generator[service_pb2.ChatMessage, None, None], context: grpc.ServicerContext) -> Generator[service_pb2.ChatMessage, None, None]:
        for msg in request_iterator:
            # Эхо-ответ с подтверждением
            response = service_pb2.ChatMessage(
                user_id=msg.user_id,
                text=f"Echo: {msg.text}",
                seq=msg.seq,
            )
            yield response


# ---------------------------------------------------------------------------
# Фикстуры
# ---------------------------------------------------------------------------

@pytest.fixture(scope="session")
def grpc_server() -> Generator[grpc.Server, None, None]:
    """Запускает тестовый gRPC-сервер на localhost:50051."""
    server = grpc.server(thread_pool=ThreadPoolExecutor(max_workers=10))
    service_pb2_grpc.add_MyServiceServicer_to_server(MyServiceServicer(), server)
    server.add_insecure_port("localhost:50051")
    server.start()
    yield server
    server.stop(grace=1)


@pytest.fixture(scope="session")
def grpc_channel(grpc_server: grpc.Server) -> Generator[grpc.Channel, None, None]:
    """Создаёт insecure-канал к тестовому серверу."""
    channel = grpc.insecure_channel("localhost:50051")
    # Ждём готовности канала
    grpc.channel_ready_future(channel).result(timeout=10)
    yield channel
    channel.close()


@pytest.fixture(scope="session")
def stub(grpc_channel: grpc.Channel) -> service_pb2_grpc.MyServiceStub:
    """Создаёт stub для вызова методов сервиса."""
    return service_pb2_grpc.MyServiceStub(grpc_channel)
