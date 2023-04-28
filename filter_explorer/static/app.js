var loadFile = function(event) {
	var image = document.getElementById('output');
	image.src = URL.createObjectURL(event.target.files[0]);
};

var processImage = function(event) {
    console.log("processing image")

    output = $('#transformed')
    input = $('#photo')[0]

    var chartData = window.test.data;
    var points = []
    for (let i = 0; i < chartData.labels.length; i++) {
        points.push([chartData.labels[i], chartData.datasets[0].data[i]]);
    }

	if(input.files && input.files[0]) {
	    let formData = new FormData();
	    formData.append('image' , input.files[0]);

        // Build config json
	    var options = {}
	    document.getElementsByName('option').forEach(o => options[o.id] = o.checked);
	    document.getElementsByName('slider').forEach(o => options[o.id] = o.value);
	    if (options['point_curve_enabled'] === true) {
	        options['point_curve'] = points
	    }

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
                output.attr('src' , 'data:image/jpeg;base64,'+image)
            }
        });
	} else {
	    alert("Please add an image file for processing")
	}
};