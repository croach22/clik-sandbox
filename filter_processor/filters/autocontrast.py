from filter_processor.filter import Filter
from PIL import Image, ImageOps


class Autocontrast(Filter):
    def apply(self, image: Image):
        return ImageOps.autocontrast(image)
