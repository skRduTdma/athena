from abc import ABC, abstractmethod

class Publisher:
    def __init__(self):
        self.subscribers = {}  # Stores subscribers with the keys they are interested in

    def subscribe(self, subscriber, *keys):
        for key in keys:
            if key not in self.subscribers:
                self.subscribers[key] = []
            self.subscribers[key].append(subscriber)

    def publish(self, key, data):
        for subscriber in self.subscribers.get(key, []):
            subscriber.update(key, data)

class Subscriber(ABC):
    @abstractmethod
    def update(self, key, data):
        """
        Abstract method to update the subscriber with data.
        Subclasses should implement this method to handle updates.
        """
        pass