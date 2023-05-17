from PIL import Image

'''
    Primitive of building filter delegate chain
'''


class Filter:
    def apply(self, image: Image) -> Image:
        pass
