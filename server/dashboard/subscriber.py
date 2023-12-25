from abc import ABC, abstractmethod

class Subscriber(ABC):
    @abstractmethod
    def subscribing_keys(self):
        """
        Return a list of keys that the subscriber is interested in.
        """
        pass

    def update(self, key, data):
        if key in self.subscribing_keys():
            self.__setattr__(key, data)

    def multiple_update(self, updates):
        """
        Update the subscriber with multiple updates.
        """
        for key, data in updates.items():
            self.update(key, data)
