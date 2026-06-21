"""
Тесты Bidirectional Streaming RPC (тест №9).

9. Bidirectional Streaming — двусторонний обмен
"""

import allure
import grpc
import pytest

import service_pb2


def _generate_chat_messages():
    """Генератор сообщений для чата."""
    messages = [
        ("Alice", "Hello!", 1),
        ("Bob", "Hi there!", 2),
        ("Alice", "How are you?", 3),
        ("Bob", "I'm fine, thanks!", 4),
    ]
    for user, text, seq in messages:
        yield service_pb2.ChatMessage(user_id=hash(user) % 1000, text=text, seq=seq)


# ============================================================================
# Тест №9. Bidirectional Streaming RPC — двусторонний обмен
# ============================================================================
@allure.feature("Bidirectional Streaming")
@allure.story("Двусторонний обмен")
@allure.severity(allure.severity_level.CRITICAL)
def test_bidi_streaming_chat(stub):
    """
    Клиент и сервер обмениваются сообщениями в потоковом режиме.
    Ожидаемый результат: все сообщения доставлены, порядок сохранён, статус OK.
    """
    responses = list(stub.ChatItems(_generate_chat_messages(), timeout=10))

    assert len(responses) == 4

    # Проверяем, что ответы пришли в том же порядке и содержат эхо
    expected_texts = [
        "Echo: Hello!",
        "Echo: Hi there!",
        "Echo: How are you?",
        "Echo: I'm fine, thanks!",
    ]
    for i, (response, expected) in enumerate(zip(responses, expected_texts)):
        assert response.text == expected, f"Message {i}: expected '{expected}', got '{response.text}'"
        assert response.seq == i + 1, f"Sequence mismatch at position {i}"
