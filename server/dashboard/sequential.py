from abc import ABC
from enum import Enum, auto
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from PIL import Image

from .data_driven_dashboard import DataDrivenDashboard

class Sequential(DataDrivenDashboard, ABC):
    class Direction(Enum):
        HORIZONTAL = auto()
        VERTICAL = auto()

    def __init__(self, direction, size, key_to_attr={}):
        super().__init__(size, key_to_attr)
        if not isinstance(direction, Sequential.Direction):
            raise ValueError("Direction must be of type Sequential.Direction (HORIZONTAL or VERTICAL)")

        self.direction = direction
        self.sub_dashboards = []
        self.total_weight = 0

    def append(self, sub_dashboard, weight=1):
        self.total_weight += weight
        self.sub_dashboards.append((sub_dashboard, weight))

        # Recalculate and update sizes of all sub-dashboards
        for sub, w in self.sub_dashboards:
            if self.direction == Sequential.Direction.HORIZONTAL:
                sub.size = (int(self.size[0] * w / self.total_weight), self.size[1])
            else: # self.direction == Sequential.Direction.VERTICAL:
                sub.size = (self.size[0], int(self.size[1] * w / self.total_weight))

        # allow chaining
        return self

    def _render(self):
        # Create a blank image with the overall size of the sequential dashboard
        full_image = Image.new('RGB', self.size)

        # Current y position for pasting images, starts at the top (0)
        current_y = 0

        for sub_dashboard, weight in self.sub_dashboards:
            # Render the sub-dashboard to get a PIL image
            sub_image = sub_dashboard._render()

            # Resize sub_image to match the width of the full_image
            # Keeping aspect ratio
            sub_width, sub_height = sub_image.size
            aspect_ratio = sub_height / sub_width
            new_height = int(self.size[0] * aspect_ratio)
            sub_image = sub_image.resize((self.size[0], new_height))

            # Paste the sub_image into the full_image at the current y position
            full_image.paste(sub_image, (0, current_y))
            current_y += new_height

        return full_image
    
    def subscribe(self, publisher):
        super().subscribe(publisher)
        # Also subscribe all data-driven sub-dashboards
        for sub_dashboard, _ in self.sub_dashboards:
            if isinstance(sub_dashboard, DataDrivenDashboard):
                sub_dashboard.subscribe(publisher)

    def update(self, key, data):
        super().update(key, data)
        # Update all data-driven sub-dashboards
        for sub_dashboard, _ in self.sub_dashboards:
            if isinstance(sub_dashboard, DataDrivenDashboard):
                sub_dashboard.update(key, data)
