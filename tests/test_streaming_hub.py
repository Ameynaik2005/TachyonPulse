import asyncio

from streaming.hub import SnapshotHub


def test_broadcast_to_multiple_clients():

    async def run():

        hub = SnapshotHub()

        client1 = hub.subscribe()
        client2 = hub.subscribe()

        snapshot = {"seq": 1}

        hub.broadcast(snapshot)

        assert await client1.get() == snapshot
        assert await client2.get() == snapshot

    asyncio.run(run())


def test_slow_client_receives_latest_snapshot():

    async def run():

        hub = SnapshotHub()

        client = hub.subscribe()

        hub.broadcast({"seq": 1})
        hub.broadcast({"seq": 2})
        hub.broadcast({"seq": 3})

        assert client.qsize() == 1

        assert await client.get() == {"seq": 3}

    asyncio.run(run())


def test_client_unsubscribe():

    async def run():

        hub = SnapshotHub()

        client = hub.subscribe()

        assert hub.has_clients.is_set()

        hub.unsubscribe(client)

        assert len(hub.clients) == 0
        assert not hub.has_clients.is_set()

    asyncio.run(run())