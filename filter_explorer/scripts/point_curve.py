import numpy as np
from PIL import Image

# Load the input image
input_image = Image.open('/Users/rhorwitz/personal/clik/clik_notes/oliver_backyard_party/DSC06614.jpg')

# Convert the input image to "RGB" or "L" mode if necessary
# if input_image.mode != "RGB" and input_image.mode != "L":
#     input_image = input_image.convert("RGB")

# Define the point curve as a list of (input, output) pairs
point_curve = [(0, 20), (64, 50), (128, 128), (192, 200), (255, 240)]

# Create a lookup table for the point curve
lut = []
for i in range(256):
    for j in range(1, len(point_curve)):
        if i < point_curve[j][0]:
            x0, y0 = point_curve[j - 1]
            x1, y1 = point_curve[j]
            t = (i - x0) / (x1 - x0)
            lut.append(int((1 - t) * y0 + t * y1))
            break
    else:
        lut.append(point_curve[-1][1])

# Apply the point curve to the image
output_image = input_image.point(lambda x: lut[x])
output_image.show()
#
# na_in = np.array(input_image)
# na_out = np.array(output_image)

