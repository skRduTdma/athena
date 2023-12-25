from .subscriber import Subscriber

class Publisher:
    def __init__(self):
        self.subscribers = {}  # Stores subscribers with the keys they are interested in

    def subscribe(self, subscriber, *keys):
        for key in keys:
            if key not in self.subscribers.keys():
                self.subscribers[key] = []
            self.subscribers[key].append(subscriber)

    def publish(self, key, data):
        for subscriber in self.subscribers.get(key, []):
            subscriber.update(key, data)

            
def subscribe_with_translation(publisher:Publisher, subscriber:Subscriber, translation: dict):
    class TranslatedSubscriber(Subscriber):
        def __init__(self, subscriber, translation):
            super().__init__()
            self.subscriber = subscriber
            self.translation = {k: v for k, v in translation.items() if v in subscriber.subscribing_keys()}
            self._subscribing_keys = list(self.translation.keys())

        def subscribing_keys(self):
            return self._subscribing_keys

        def update(self, key, data):
            if key in self.translation:
                translated_key = self.translation[key]
                self.subscriber.update(translated_key, data)
        
    publisher.subscribe(TranslatedSubscriber(subscriber, translation), \
                        *translation.keys())
    return publisher, subscriber