from filter_processor.filter import Filter
from PIL import Image, ImageFilter


class Sharpen(Filter):
    def apply(self, image: Image):
        return image.filter(ImageFilter.SHARPEN)