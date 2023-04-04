from filter_processor.filter import Filter
from PIL import Image, ImageStat, ImageEnhance


class Autotone(Filter):
    def apply(self, image: Image):
        stat = ImageStat.Stat(image)
        brightness = stat.mean[0]
        # Adjust the brightness based on the calculated value
        if brightness < 100:
            # If the image is too dark, increase the brightness
            enhancer = ImageEnhance.Brightness(image)
            brightened_image = enhancer.enhance(1.5)
            return brightened_image
        elif brightness > 200:
            # If the image is too light, decrease the brightness
            enhancer = ImageEnhance.Brightness(image)
            darkened_image = enhancer.enhance(0.5)
            return darkened_image
        else:
            # If the image is well-balanced, keep the original image
            return image