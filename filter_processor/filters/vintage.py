from filter_processor.filter import Filter
from PIL import Image, ImageFilter, ImageOps


class Vintage(Filter):
    def apply(self, image: Image):
        # Add vintage color effect
        colorized_image = ImageOps.colorize(image.convert('L'), '#F5E4D7', '#4B2E1D')
        blurred_image = colorized_image.filter(ImageFilter.GaussianBlur(radius=2))
        final_image = Image.blend(colorized_image, blurred_image, alpha=0.8)
        return final_image
