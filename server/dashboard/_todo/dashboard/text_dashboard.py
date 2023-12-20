from PIL import Image, ImageDraw, ImageFont
import textwrap

from .dashboard import Dashboard
from ..font import FontLoader

class TextDashboard(Dashboard):
    def __init__(self, size=(100, 100), key_to_attr={"text": "text"},
                 font_name="JalnanGothic", font_size=40,
                 margins={'top': 10, 'left': 10, 'right': 10, 'bottom': 10},
                 line_spacing=5):
        super().__init__(size, key_to_attr)
        self.text = []
        self.font_name = font_name
        self.font_size = font_size
        self.margins = margins
        self.line_spacing = line_spacing

    def _render(self):
        # Create an image with transparent background
        img = Image.new('RGBA', self.size, color=(0, 0, 0, 0))
        drawn_image = ImageDraw.Draw(img)

        try:
            font = FontLoader.get_font(self.font_name, self.font_size)
        except (IOError, ValueError):
            font = ImageFont.load_default()
            print("Default font loaded")
        
        # Starting y position based on top margin
        y = self.margins['top']

        for text in self.text:
            max_width = self.size[0] - self.margins['left'] - self.margins['right']
            
            # Wrap text to fit within the max width
            wrapped_text = textwrap.fill(text, width=max_width)

            # Draw the text and update the y position for each line
            for line in wrapped_text.split('\n'):
                drawn_image.text((self.margins['left'], y), line, font=font, fill=(0, 0, 0))
                text_height = drawn_image.textbbox((0, 0), line, font=font)[3]
                y += text_height + self.line_spacing

            y += self.margins['bottom']

        return img
