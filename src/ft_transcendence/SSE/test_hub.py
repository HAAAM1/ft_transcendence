
import asyncio
import json
import unittest

from hub import Event, Subscription, EventHub, QUEUE_SIZE


# ==========================================
# Event tests
# ==========================================

class TestEvent(unittest.TestCase):

    def test_event_creation(self):
        event = Event(123, "message", {"text": "Hello"})

        self.assertEqual(event.id, 123)
        self.assertEqual(event.type, "message")
        self.assertEqual(event.data, {"text": "Hello"})

    def test_event_encode(self):
        event = Event(123, "message", {"text": "Hello"})

        encoded = event.encode()

        self.assertIn("id: 123\n", encoded)
        self.assertIn("event: message\n", encoded)
        self.assertTrue(encoded.endswith("\n\n"))

        payload = json.loads(
            encoded.splitlines()[2].removeprefix("data: ")
        )

        self.assertEqual(payload, {"text": "Hello"})

    def test_event_encode_non_serializable_data(self):
        event = Event(1, "message", {"value": object()})

        encoded = event.encode()

        self.assertIn("data: ", encoded)

    def test_event_immutable(self):
        event = Event(1, "message", {})

        with self.assertRaises(AttributeError):
            event.id = 2


# ==========================================
# Subscription tests
# ==========================================

class TestSubscription(unittest.TestCase):

    def test_initialization(self):
        sub = Subscription("user1")

        self.assertEqual(sub.user_id, "user1")
        self.assertIsInstance(sub.queue, asyncio.Queue)
        self.assertEqual(sub.queue.maxsize, QUEUE_SIZE)
        self.assertTrue(sub.queue.empty())
        self.assertFalse(sub.overflowed)

    def test_queue_accepts_events(self):
        sub = Subscription("user1")
        event = Event(1, "message", {"text": "Hello"})

        sub.queue.put_nowait(event)

        self.assertEqual(sub.queue.qsize(), 1)
        self.assertEqual(sub.queue.get_nowait(), event)

    def test_queue_respects_max_size(self):
        sub = Subscription("user1")

        for i in range(QUEUE_SIZE):
            sub.queue.put_nowait(Event(i, "message", {}))

        self.assertEqual(sub.queue.qsize(), QUEUE_SIZE)

        with self.assertRaises(asyncio.QueueFull):
            sub.queue.put_nowait(Event(QUEUE_SIZE, "message", {}))


# ==========================================
# EventHub initialization tests
# ==========================================

class TestEventHubInitialization(unittest.TestCase):

    def setUp(self):
        self.hub = EventHub()

    def test_initialization(self):
        self.assertIsNone(self.hub._loop)
        self.assertEqual(len(self.hub._subs), 0)
        self.assertEqual(len(self.hub._history), 0)
        self.assertEqual(len(self.hub._broadcast_history), 0)

    def test_event_ids_are_generated(self):
        first = next(self.hub.ids)
        second = next(self.hub.ids)

        self.assertEqual(second, first + 1)

    def test_bind_loop(self):
        loop = asyncio.new_event_loop()

        try:
            self.hub.bind_loop(loop)

            self.assertIs(self.hub._loop, loop)
        finally:
            loop.close()

    def test_bind_loop_replaces_previous_loop(self):
        loop1 = asyncio.new_event_loop()
        loop2 = asyncio.new_event_loop()

        try:
            self.hub.bind_loop(loop1)
            self.hub.bind_loop(loop2)

            self.assertIs(self.hub._loop, loop2)
        finally:
            loop1.close()
            loop2.close()


# ==========================================
# Subscription management tests
# ==========================================

class TestEventHubSubscriptions(unittest.TestCase):

    def setUp(self):
        self.hub = EventHub()

    def test_subscribe(self):
        sub, backlog = self.hub.subscribe("user1")

        self.assertIsInstance(sub, Subscription)
        self.assertEqual(sub.user_id, "user1")
        self.assertEqual(backlog, [])
        self.assertTrue(self.hub.is_online("user1"))

    def test_subscribe_multiple_connections(self):
        sub1, _ = self.hub.subscribe("user1")
        sub2, _ = self.hub.subscribe("user1")

        self.assertNotEqual(sub1, sub2)
        self.assertEqual(len(self.hub._subs["user1"]), 2)
        self.assertTrue(self.hub.is_online("user1"))

    def test_subscribe_different_users(self):
        self.hub.subscribe("user1")
        self.hub.subscribe("user2")

        self.assertTrue(self.hub.is_online("user1"))
        self.assertTrue(self.hub.is_online("user2"))

    def test_unsubscribe(self):
        sub, _ = self.hub.subscribe("user1")

        self.hub.unsubscribe(sub)

        self.assertFalse(self.hub.is_online("user1"))

    def test_unsubscribe_keeps_other_connections(self):
        sub1, _ = self.hub.subscribe("user1")
        sub2, _ = self.hub.subscribe("user1")

        self.hub.unsubscribe(sub1)

        self.assertTrue(self.hub.is_online("user1"))
        self.assertIn(sub2, self.hub._subs["user1"])
        self.assertEqual(len(self.hub._subs["user1"]), 1)

    def test_unsubscribe_is_idempotent(self):
        sub, _ = self.hub.subscribe("user1")

        self.hub.unsubscribe(sub)
        self.hub.unsubscribe(sub)

        self.assertFalse(self.hub.is_online("user1"))

    def test_unsubscribe_unknown_subscription(self):
        sub = Subscription("unknown")

        self.hub.unsubscribe(sub)

        self.assertFalse(self.hub.is_online("unknown"))

    def test_unsubscribe_does_not_affect_other_users(self):
        sub1, _ = self.hub.subscribe("user1")
        self.hub.subscribe("user2")

        self.hub.unsubscribe(sub1)

        self.assertFalse(self.hub.is_online("user1"))
        self.assertTrue(self.hub.is_online("user2"))

    def test_is_online_unknown_user(self):
        self.assertFalse(self.hub.is_online("unknown"))

    def test_is_online_after_subscribe(self):
        self.hub.subscribe("user1")

        self.assertTrue(self.hub.is_online("user1"))

    def test_is_online_after_unsubscribe(self):
        sub, _ = self.hub.subscribe("user1")

        self.hub.unsubscribe(sub)

        self.assertFalse(self.hub.is_online("user1"))


# ==========================================
# Missed events tests
# ==========================================

class TestMissedEvents(unittest.TestCase):

    def setUp(self):
        self.hub = EventHub()

    def test_returns_empty_when_last_id_is_none(self):
        self.hub._history["user1"].append(
            Event(1, "message", {})
        )

        result = self.hub._missed_events("user1", None)

        self.assertEqual(result, [])

    def test_returns_events_after_last_id(self):
        events = [
            Event(1, "message", {"text": "One"}),
            Event(2, "message", {"text": "Two"}),
            Event(3, "message", {"text": "Three"}),
        ]

        self.hub._history["user1"].extend(events)

        result = self.hub._missed_events("user1", 1)

        self.assertEqual(result, events[1:])

    def test_returns_empty_when_no_new_events(self):
        self.hub._history["user1"].append(
            Event(1, "message", {})
        )

        result = self.hub._missed_events("user1", 1)

        self.assertEqual(result, [])

    def test_includes_broadcast_events(self):
        user_event = Event(1, "message", {"text": "User"})
        broadcast_event = Event(2, "broadcast", {"text": "All"})

        self.hub._history["user1"].append(user_event)
        self.hub._broadcast_history.append(broadcast_event)

        result = self.hub._missed_events("user1", 0)

        self.assertEqual(
            result,
            [user_event, broadcast_event]
        )

    def test_sorts_events_by_id(self):
        events = [
            Event(3, "message", {}),
            Event(1, "message", {}),
            Event(2, "broadcast", {}),
        ]

        self.hub._history["user1"].extend(events[:2])
        self.hub._broadcast_history.append(events[2])

        result = self.hub._missed_events("user1", 0)

        self.assertEqual(
            [event.id for event in result],
            [1, 2, 3]
        )

    def test_does_not_return_other_users_events(self):
        self.hub._history["user2"].append(
            Event(1, "message", {})
        )

        result = self.hub._missed_events("user1", 0)

        self.assertEqual(result, [])

    def test_combines_user_and_broadcast_history(self):
        self.hub._history["user1"].extend([
            Event(1, "message", {}),
            Event(3, "message", {}),
        ])

        self.hub._broadcast_history.extend([
            Event(2, "broadcast", {}),
            Event(4, "broadcast", {}),
        ])

        result = self.hub._missed_events("user1", 1)

        self.assertEqual(
            [event.id for event in result],
            [2, 3, 4]
        )

    def test_excludes_events_equal_to_last_id(self):
        self.hub._history["user1"].extend([
            Event(1, "message", {}),
            Event(2, "message", {}),
        ])

        result = self.hub._missed_events("user1", 1)

        self.assertEqual(
            [event.id for event in result],
            [2]
        )

    def test_returns_empty_for_unknown_user(self):
        result = self.hub._missed_events("unknown", 0)

        self.assertEqual(result, [])

    def test_subscribe_returns_missed_events(self):
        self.hub._history["user1"].extend([
            Event(1, "message", {}),
            Event(2, "message", {}),
            Event(3, "message", {}),
        ])

        sub, backlog = self.hub.subscribe(
            "user1",
            last_event_id=1
        )

        self.assertTrue(self.hub.is_online("user1"))
        self.assertIsInstance(sub, Subscription)

        self.assertEqual(
            [event.id for event in backlog],
            [2, 3]
        )

    def test_subscribe_without_last_event_id_returns_empty_backlog(self):
        self.hub._history["user1"].append(
            Event(1, "message", {})
        )

        _, backlog = self.hub.subscribe("user1")

        self.assertEqual(backlog, [])


# ==========================================
# Run all tests
# ==========================================

if __name__ == "__main__":
    unittest.main(verbosity=2)
