var loadFile = function(event) {
	var image = document.getElementById('output');
	image.src = URL.createObjectURL(event.target.files[0]);
};

var processImage = function(event) {
    console.log("processing image")

    const output = document.querySelector('#outputImages')
    const input = document.querySelector("#photo")

    var options = buildOptions()

    let numProcessed = 0
    let outputHTMLArr = Array(input.files.length)
    Array.from(input.files).forEach((image, index) => {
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
                outputHTML = `<div class="image">
                                <img src="data:image/jpeg;base64,${image}" alt="image" width="90%">
                               </div>`
                outputHTMLArr[index] = outputHTML
                numProcessed += 1
                if (numProcessed === input.files.length) {
                    output.innerHTML = outputHTMLArr.join('')
                }
            }
        });
    })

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