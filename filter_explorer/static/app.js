var loadFile = function(event) {
	var image = document.getElementById('output');
	image.src = URL.createObjectURL(event.target.files[0]);
};

var processImage = function(event) {
    console.log("processing image")

    const output = document.querySelector('#outputImages')
    const inputContainer = document.querySelector("#inputImages")
    const input = inputContainer.querySelectorAll("div.image")

    var options = buildOptions()

    let outputHTML = ""
    input.files.forEach((image, index) => {
        let formData = new FormData();
	    formData.append('image' , image);

	    formData.append('options', JSON.stringify(options))
          $.ajax({
            url: 'http://localhost:5000/process', // fix this to your liking
            type:"POST",
            data: formData,
            cache: false,
            processData:false,
            contentType:false,
            error: function(data){
                console.log("upload error" , data);
                console.log(data.getAllResponseHeaders());
            },
            success: function(data){
                bytestring = data['image']
                image = bytestring.split('\'')[1]
//                output.attr('src' , 'data:image/jpeg;base64,'+image)
                outputHTML += `<div class="image">
                                <img src="${URL.createObjectURL(image)}" alt="image" width="40%">
                                <span onclick="deleteImage(${index})">&times;</span>
                               </div>`
            }
        });
    })
    output.innerHTML = outputHTML
};

var buildOptions = function() {
    // Build config json
    var options = {}
    document.getElementsByName('option').forEach(o => options[o.id] = o.checked);
    document.getElementsByName('slider').forEach(o => options[o.id] = o.value);

    if (options['point_curve_enabled'] === true) {
        var chartData = window.test.data;
        var points = []
        for (let i = 0; i < chartData.labels.length; i++) {
            points.push([chartData.labels[i], chartData.datasets[0].data[i]]);
        }
        options['point_curve'] = points
    }

    return options
}