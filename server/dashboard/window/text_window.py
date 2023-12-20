from PIL import Image, ImageDraw, ImageFont
import textwrap

from ..font import FontLoader
from .window import Window
import logging

class TextWindow(Window):
    def __init__(self, size=(100, 100)):
        super().__init__()
        self.size = size
        self.font_name = "JalnanGothic"
        self.font_size = 40
        self.margins = {'top': 10, 'left': 10, 'right': 10, 'bottom': 10}
        self.line_spacing = 5
        
        self.text = ""
        self._subscribing_keys = ["text"]
    
    def subscribing_keys(self):
        return self._subscribing_keys

    def set_font(self, name, size):
        self.font_name = name
        self.font_size = size
        return self     # allow chaining

    def _render(self):
        # Create an image with transparent background
        img = Image.new('RGBA', self.size, color=(255, 255, 255, 255))
        drawn_image = ImageDraw.Draw(img)

        try:
            font = FontLoader.get_font(self.font_name, self.font_size)
        except (IOError, ValueError):
            font = ImageFont.load_default()
            logging.warning("Default font was used")            
        
        # Starting y position based on top margin
        y = self.margins['top']
        max_width = self.size[0] - self.margins['left'] - self.margins['right']
        
        # Ensure self.text is a string
        text_str = self.text if isinstance(self.text, str) else '\n'.join(self.text)

        # Split the text by newline and wrap each line
        lines = text_str.split('\n')
        wrapped_lines = [textwrap.fill(line, width=max_width) for line in lines]

        # Draw the text and update the y position for each line
        for line in wrapped_lines:
            for subline in line.split('\n'):
                drawn_image.text((self.margins['left'], y), subline, font=font, fill=(0, 0, 0))
                text_height = drawn_image.textbbox((0, 0), subline, font=font)[3]
                y += text_height + self.line_spacing

        y += self.margins['bottom']

        return img