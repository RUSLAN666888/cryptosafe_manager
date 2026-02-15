"""
Тесты для системы событий.
"""

import pytest
from src.core.events import EventBus, EventType, Event


class TestEventSystem:
    """Тесты для EventBus."""
    
    @pytest.fixture
    def event_bus(self):
        """Фикстура: создает чистый EventBus для тестов."""
        # Сбрасываем синглтон для тестов
        EventBus._instance = None
        bus = EventBus()
        yield bus
        EventBus._instance = None
    
    def test_singleton(self):
        """Тест: EventBus - синглтон."""
        bus1 = EventBus()
        bus2 = EventBus()
        assert bus1 is bus2
    
    def test_subscribe_and_publish(self, event_bus):
        """Тест: подписка и публикация."""
        received_events = []
        
        def callback(event):
            received_events.append(event)
        
        # Подписываемся
        event_bus.subscribe(EventType.ENTRY_ADDED, callback)
        
        # Публикуем
        event_bus.publish(
            EventType.ENTRY_ADDED,
            data={'id': 1, 'title': 'Test'},
            source='test'
        )
        
        assert len(received_events) == 1
        assert received_events[0].type == EventType.ENTRY_ADDED
        assert received_events[0].data['id'] == 1
    
    def test_multiple_subscribers(self, event_bus):
        """Тест: несколько подписчиков."""
        results = []
        
        def callback1(event):
            results.append(1)
        
        def callback2(event):
            results.append(2)
        
        event_bus.subscribe(EventType.ENTRY_ADDED, callback1)
        event_bus.subscribe(EventType.ENTRY_ADDED, callback2)
        
        event_bus.publish(EventType.ENTRY_ADDED)
        
        assert set(results) == {1, 2}
        assert len(results) == 2
    
    def test_unsubscribe(self, event_bus):
        """Тест: отписка от событий."""
        results = []
        
        def callback(event):
            results.append(1)
        
        event_bus.subscribe(EventType.ENTRY_ADDED, callback)
        event_bus.publish(EventType.ENTRY_ADDED)
        assert len(results) == 1
        
        event_bus.unsubscribe(EventType.ENTRY_ADDED, callback)
        event_bus.publish(EventType.ENTRY_ADDED)
        assert len(results) == 1  # не увеличилось
    
    def test_different_event_types(self, event_bus):
        """Тест: разные типы событий."""
        added = []
        deleted = []
        
        def on_added(event):
            added.append(event)
        
        def on_deleted(event):
            deleted.append(event)
        
        event_bus.subscribe(EventType.ENTRY_ADDED, on_added)
        event_bus.subscribe(EventType.ENTRY_DELETED, on_deleted)
        
        event_bus.publish(EventType.ENTRY_ADDED)
        event_bus.publish(EventType.ENTRY_DELETED)
        
        assert len(added) == 1
        assert len(deleted) == 1
    
    def test_event_timestamp(self, event_bus):
        """Тест: у события есть временная метка."""
        events = []
        
        def callback(event):
            events.append(event)
        
        event_bus.subscribe(EventType.ENTRY_ADDED, callback)
        event_bus.publish(EventType.ENTRY_ADDED)
        
        assert events[0].timestamp is not None