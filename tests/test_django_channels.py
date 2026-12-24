import pytest
from channels.testing import WebsocketCommunicator  # type: ignore[import-untyped]
from django.conf import settings  # type: ignore[import-untyped]

from pycrdt.websocket.django_channels_consumer import YjsConsumer

settings.configure(
    CHANNEL_LAYERS={"default": {"BACKEND": "channels.layers.InMemoryChannelLayer"}},
)

pytestmark = pytest.mark.anyio


@pytest.fixture
def anyio_backend():
    # Django Channels only supports asyncio
    return "asyncio"


async def test_disconnect_after_rejected_connection():
    class RejectingConsumer(YjsConsumer):
        async def connect(self):
            # as in the YjsConsumer documentation
            await self.close()

    communicator = WebsocketCommunicator(RejectingConsumer.as_asgi(), "/ws/room")
    connected, _ = await communicator.connect()
    assert not connected
    # raises if the consumer failed
    await communicator.disconnect()
