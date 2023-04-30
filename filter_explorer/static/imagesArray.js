let imagesArray = []

var loadImages = function(event) {
  imagesArray = []
  const input = document.querySelector("input")

  const files = event.target.files
  for (let i = 0; i < files.length; i++) {
    imagesArray.push(files[i])
  }
  displayImages()
}

function displayImages() {
  const output = document.querySelector("#inputImages")

  let images = ""
  imagesArray.forEach((image, index) => {
    images += `<div class="image">
                <img src="${URL.createObjectURL(image)}" alt="image" width="90%">
              </div>`
  })
  output.innerHTML = images
}

// Declare the function to download the images as a ZIP file
function downloadImages() {
  // Create a new instance of JSZip
  var zip = new JSZip();

  // Get all the image elements in the HTML document
  var container = document.querySelector('#outputImages')
  var images = container.querySelectorAll('img');

  var index = 0
  const promises = Array.from(images).map((image) => {
    // Fetch the image data and add it to the ZIP file
    let filename = 'out_' + imagesArray[index].name;
    index += 1;
    return fetch(image.src)
      .then(function(response) {
        return response.blob();
      })
      .then(function(blob) {
        return {filename, blob};
      });
  });

  Promise.all(promises).then(files => {
    const zip = new JSZip();

    files.forEach(({filename, blob}, index) => {
      zip.file(filename, blob);
    });

    zip.generateAsync({ type: 'blob' }).then(blob => {
      saveAs(blob, 'images.zip');
    });
  });
}