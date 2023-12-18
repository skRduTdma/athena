from abc import ABC, abstractmethod
from .pubsub import Publisher, Subscriber
from .dashboard import Dashboard

from copy import deepcopy

class DataDrivenDashboard(Dashboard, Subscriber, ABC):
    def __init__(self, size = None, key_to_attr={}):
        Dashboard.__init__(self, size)
        Subscriber.__init__(self)

        self.key_to_attr = deepcopy(key_to_attr)

    def update(self, key, data):
        if key in self.key_to_attr:
            attr_name = self.key_to_attr[key]
            setattr(self, attr_name, data)

    def subscribe(self, publisher:Publisher):
        publisher.subscribe(self, *self.key_to_attr.keys())

    @abstractmethod
    def _render(self):
        pass