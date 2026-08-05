from app.events.models import BaseEvent
from app.infrastructure.factory import InfrastructureFactory


# We provide a singleton-like facade so existing imports (e.g. `from app.events.dispatcher import dispatcher`) still work.
class EventDispatcherFacade:
    def subscribe(self, event_name: str, callback):
        bus = InfrastructureFactory.get_event_bus()
        bus.subscribe(event_name, callback)

    def dispatch(self, event_name: str, event: BaseEvent):
        bus = InfrastructureFactory.get_event_bus()
        # Convert BaseEvent pydantic model to dict for the new generic bus
        payload = event.dict() if hasattr(event, "dict") else {"data": str(event)}
        bus.publish(event_name, payload)


dispatcher = EventDispatcherFacade()
