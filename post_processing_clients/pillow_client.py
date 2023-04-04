from PIL import Image, ImageStat, ImageEnhance
def autotone(filename):
    # Load the image
    image = Image.open(filename)
    # Calculate the brightness of the image
    stat = ImageStat.Stat(image)
    brightness = stat.mean[0]
    # Adjust the brightness based on the calculated value
    if brightness < 100:
        # If the image is too dark, increase the brightness
        enhancer = ImageEnhance.Brightness(image)
        brightened_image = enhancer.enhance(1.5)
        output_image = brightened_image
    elif brightness > 200:
        # If the image is too light, decrease the brightness
        enhancer = ImageEnhance.Brightness(image)
        darkened_image = enhancer.enhance(0.5)
        output_image = darkened_image
    else:
        # If the image is well-balanced, keep the original image
        output_image = image
    # Save the adjusted image
    output_image.show("output_image.jpg")


def main():
    path = '/Users/rhorwitz/Downloads/DSC00243.jpg'
    autotone(path)

if __name__ == "__main__":
    main()