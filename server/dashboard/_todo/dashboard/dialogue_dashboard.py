from PIL import Image, ImageDraw, ImageFont
import textwrap

from .dashboard import Dashboard
from ..font import FontLoader

class DialogueDashboard(Dashboard):
    def __init__(self, size = (100,100), key_to_attr={"dialogue": "dialogue"}, font_size=20):
        super().__init__(size, key_to_attr)
        self.dialogue = []
        self.font_path = "dashboard/JalnanGothic/JalnanGothic.otf"
        self.font_size = font_size

    def _render(self):
        img = Image.new('RGB', self.size, color=(255, 255, 255))
        d = ImageDraw.Draw(img)

        try:
            font = FontLoader.get_font(self.font_name)
        except IOError or ValueError:
            font = ImageFont.load_default()
            print("Default font loaded")

        # Starting y position
        y = 10

        for speaker, quote in self.dialogue:
            text = f"{speaker}: {quote}"
            
            # Wrap text to fit within the width of the image
            wrapped_text = textwrap.fill(text, width=self.size[0])  # You can adjust the width as needed

            # Draw the text
            d.text((10, y), wrapped_text, font=font, fill=(0, 0, 0))
            y += d.textbbox((0, 0), wrapped_text, font=font)[3] + 5

        return img
