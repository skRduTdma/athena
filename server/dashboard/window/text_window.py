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
        self.text_color = (0, 0, 0)
        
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
        img = Image.new('RGBA', self.size, color=(0, 0, 0, 0))
        drawn_image = ImageDraw.Draw(img)

        try:
            font = FontLoader.get_font(self.font_name, self.font_size)
        except (IOError, ValueError):
            font = ImageFont.load_default()
            logging.warning("Default font was used")            
        
        # Starting y position based on top margin
        y = self.margins['top']
        
        # Convert self.text to a string if it's not already
        text_str = self.text if isinstance(self.text, str) else '\n'.join(self.text)

        # Wrap text based on pixel width, not character count
        lines = self._wrap_text_to_pixels(text_str, font, self.size[0] - self.margins['left'] - self.margins['right'])

        # Draw the text
        for line in lines:
            drawn_image.text((self.margins['left'], y), line, font=font, fill=self.text_color)
            # Use textbbox to get the bounding box and calculate the height
            text_bbox = drawn_image.textbbox((self.margins['left'], y), line, font=font)
            text_height = text_bbox[3] - text_bbox[1]
            y += text_height + self.line_spacing

        return img
        

    def _wrap_text_to_pixels(self, text, font, max_width):
        """Wrap text based on the max pixel width."""
        wrapped_lines = []
        lines = text.split('\n')

        # Create a dummy image and draw object to calculate text size
        dummy_img = Image.new('RGBA', (1, 1))
        draw = ImageDraw.Draw(dummy_img)

        for line in lines:
            words = line.split()
            wrapped_line = ""
            for word in words:
                # Check if adding the next word exceeds the max width
                test_line = wrapped_line + ' ' + word if wrapped_line else word
                # Use textbbox to get the bounding box and calculate the width
                width = draw.textbbox((0, 0), test_line, font=font)[2]
                if width <= max_width:
                    wrapped_line = test_line
                else:
                    # If the line is not empty, store it and start a new line
                    if wrapped_line:
                        wrapped_lines.append(wrapped_line)
                    wrapped_line = word
            # Add the last line if it's not empty
            if wrapped_line:
                wrapped_lines.append(wrapped_line)
        return wrapped_lines