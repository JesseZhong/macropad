import traceback
from adafruit_bitmap_font import bitmap_font
import re

class Glyphs:

    def __init__(
        self,
        filename: str = None
    ):
        if filename:
            self.font = bitmap_font.load_font(filename)

        else:
            self.font = None


    def cache(
        self,
        text: str
    ):
        if not self.font:
            return text

        for char in text:
            if '\uf000' <= char <= '\uffff':
                try:
                    self.font.load_glyphs(char)
                except (TypeError, UnicodeError):
                    traceback.print_exc()

        return text
