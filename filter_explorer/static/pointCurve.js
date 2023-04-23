var options = {
      type: 'line',
      data: {
        labels: [0, 64, 128, 192, 255],
        datasets: [{
            label: 'Point Curve',
            data: [0, 64, 128, 192, 255],
            borderWidth: 1,
            pointHitRadius: 25
          },
        ]
      },
      options: {
        scales: {
            y: {
              min: 0,
              max: 255,
              ticks: {
                stepSize: 64
              }
            }
      },
      plugins: {
        dragData: {
          showTooltip: true
        }
      },
      onDragStart: function(e, element) {
        startingValue = window.test.data.datasets[element._datasetIndex].data[element._index]
      },
      onDrag: function(e, datasetIndex, index, value) {
        window.test.update()
      },
      onDragEnd: function(e, datasetIndex, index, value) {
        console.log(datasetIndex, index, value)
      }
    }
}

console.log("Retrieving container")

var container = document.getElementById('chartJSContainer')
var ctx = container.getContext('2d');

window.test = new Chart(ctx, options);
