let imagesArray = []

var loadImages = function(event) {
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
                <img src="${URL.createObjectURL(image)}" alt="image" width="40%">
                <span onclick="deleteImage(${index})">&times;</span>
              </div>`
  })
  output.innerHTML = images
}