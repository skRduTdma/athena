import matplotlib.pyplot as plt
import textwrap
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont

from .dashboard import Dashboard

class SimplePlotDashboard(Dashboard):
    def __init__(self, size = None, key_to_attr={"data": "data"}):
        super().__init__(size, key_to_attr)
        self.data = None

    def _render(self):
        if self.data is None:
            raise ValueError("Data not set")

        # Convert size from pixels to inches for matplotlib (DPI=100)
        fig_size = (self.size[0] / 100, self.size[1] / 100)
        fig, ax = plt.subplots(figsize=fig_size)
        ax.plot(self.data)
        ax.set_title("Graph Dashboard")

        buffer = BytesIO()
        plt.savefig(buffer, format='png', bbox_inches='tight')
        plt.close(fig)
        buffer.seek(0)
        return Image.open(buffer)

class SimpleTextDashboard(Dashboard):
    def __init__(self, size, key_to_attr={"text": "text"}):
        super().__init__(size, key_to_attr)
        self.text = ""
        self.font_path = "dashboard/JalnanGothic/JalnanGothic.otf"

    def _render(self):
        img = Image.new('RGB', self.size, color=(255, 255, 255))
        drawn_image = ImageDraw.Draw(img)

        try:
            font = ImageFont.truetype(self.font_path, 20)  # Adjust the size as needed
            
        except IOError:
            font = ImageFont.load_default()
            print("default font loaded")
        # Split the text into words
        words = self.text.split()
        lines = []
        current_line = words[0]

        for word in words[1:]:
            # Check if adding the next word exceeds the line width
            if drawn_image.textlength(current_line + ' ' + word, font=font) > self.size[0]:
                lines.append(current_line)
                current_line = word
            else:
                current_line += ' ' + word
        lines.append(current_line)

        # Calculate total height of text
        line_height = drawn_image.textbbox((0, 0), lines[0], font=font)[3]
        total_height = line_height * len(lines)

        # Starting y position to center the text vertically
        y = (self.size[1] - total_height) / 2

        for line in lines:
            # Calculate x position to center the line
            text_width = drawn_image.textlength(line, font=font)
            x = (self.size[0] - text_width) / 2

            # Draw the line and update the y position
            drawn_image.text((x, y), line, font=font, fill=(0, 0, 0))
            y += line_height

        return img