import numpy as np
from PIL import Image

# Load low-contrast image
im = Image.open('/Users/rhorwitz/personal/clik/my_photos/headshot_d.jpg')
im_grayscale = Image.open('/Users/rhorwitz/personal/clik/my_photos/headshot_d.jpg').convert('L')
na_im = np.array(im)
na = np.array(im_grayscale)

# Check values
print(f'DEBUG: Min grey: {na.min()}, max grey: {na.max()}')

# Get low (say 1%) and high (say 95%) percentiles
loPct, hiPct = 1.0, 95.0
loVal, hiVal = np.percentile(na, [loPct, hiPct])
print(f'DEBUG: {loPct} percentile={loVal}, {hiPct} percentile={hiVal}')

# Scale image pixels from range loVal..hiVal to range 0..255
res = ((na - na.min()) * 255.0 / (na.max() - na.min())).astype(np.uint8)
Image.fromarray(res).save('result.jpg')