from PIL import Image
import numpy as np

from filter_processor.filter import Filter


class Tint(Filter):

    def __init__(self, value: float):
        self.value = value

    def apply(self, image: Image):
        # Convert image to numpy array for easier manipulation
        im_array = np.array(image)

        # Define color matrix to adjust green and magenta balance
        color_matrix = np.array([
            [1, -self.value, 0],  # Red channel
            [-self.value, 1, -self.value],  # Green channel
            [0, -self.value, 1]  # Blue channel
        ])

        # Apply color matrix to image array
        adjusted_array = np.dot(im_array, color_matrix)

        # Clip pixel values to be within 0-255 range
        adjusted_array = np.clip(adjusted_array, 0, 255)

        # Convert array back to Pillow image
        adjusted_im = Image.fromarray(np.uint8(adjusted_array))

        return adjusted_im
