from filter_processor.filter import Filter
from PIL import Image


class PointCurve(Filter):

    def __init__(self, points: list):
        self.point_curve = points

    def apply(self, image: Image):
        print(self.point_curve)
        # point_curve = [(0, 0), (64, 64), (128, 128), (192, 192), (255, 255)]

        # Create a lookup table for the point curve
        lut = []
        for i in range(256):
            for j in range(1, len(self.point_curve)):
                if i < self.point_curve[j][0]:
                    x0, y0 = self.point_curve[j - 1]
                    x1, y1 = self.point_curve[j]
                    t = (i - x0) / (x1 - x0)
                    lut.append(int((1 - t) * y0 + t * y1))
                    break
            else:
                lut.append(self.point_curve[-1][1])

        # Apply the point curve to the image
        return image.point(lambda x: lut[x])
