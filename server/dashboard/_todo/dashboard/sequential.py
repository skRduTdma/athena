from abc import ABC
from enum import Enum, auto
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from PIL import Image

from .dashboard import Dashboard

class Sequential(Dashboard):
    class Direction(Enum):
        HORIZONTAL = auto()
        VERTICAL = auto()

    def __init__(self, direction, size = (100,100), key_to_attr={}):
        self.sub_dashboards = []
        super().__init__(size, key_to_attr)

        if not isinstance(direction, Sequential.Direction):
            raise ValueError("Direction must be of type Sequential.Direction (HORIZONTAL or VERTICAL)")
        self.direction = direction
        self.total_weight = 0
        

    @property
    def size(self):
        return self._size

    @size.setter
    def size(self, value):
        self._size = value
        self._recalculate_sub_dashboard_sizes()

    def _recalculate_sub_dashboard_sizes(self):
        for sub, w in self.sub_dashboards:
            if self.direction == Sequential.Direction.HORIZONTAL:
                sub.size = (int(self._size[0] * w / self.total_weight), self._size[1])
            else:  # self._direction == Sequential.Direction.VERTICAL:
                sub.size = (self._size[0], int(self._size[1] * w / self.total_weight))

    def append(self, sub_dashboard, weight=1):
        self.total_weight += weight
        self.sub_dashboards.append((sub_dashboard, weight))
        self._recalculate_sub_dashboard_sizes()
        return self    # allow chaining

    def _render(self):
        # Create a blank image with the overall size of the sequential dashboard
        full_image = Image.new('RGB', self.size)

        if self.direction == Sequential.Direction.VERTICAL:
            current_y = 0
            for sub_dashboard, _ in self.sub_dashboards:
                sub_image = sub_dashboard.render()
                full_image.paste(sub_image, (0, current_y))
                current_y += sub_image.size[1]
        elif self.direction == Sequential.Direction.HORIZONTAL:
            current_x = 0
            for sub_dashboard, _ in self.sub_dashboards:
                sub_image = sub_dashboard.render()
                full_image.paste(sub_image, (current_x, 0))
                current_x += sub_image.size[0]

        return full_image    
    
    def subscribe(self, publisher):
        super().subscribe(publisher)
        # Also subscribe all data-driven sub-dashboards
        for sub_dashboard, _ in self.sub_dashboards:
            sub_dashboard.subscribe(publisher)

    def update(self, key, data):
        super().update(key, data)
        # Update all data-driven sub-dashboards
        for sub_dashboard, _ in self.sub_dashboards:
            sub_dashboard.update(key, data)
