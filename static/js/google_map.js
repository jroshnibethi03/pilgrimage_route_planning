function initMap() {

    var map = new google.maps.Map(document.getElementById("map"), {
        zoom: 7,
        center: { lat: 20.5937, lng: 78.9629 } // India
    });

    // Temple marker
    var trimbak = new google.maps.Marker({
        position: { lat: 19.9975, lng: 73.7898 },
        map: map,
        title: "Trimbakeshwar Temple"
    });

    // Distance Matrix
    var service = new google.maps.DistanceMatrixService();

    service.getDistanceMatrix({
        origins: ["Nashik"],
        destinations: ["Trimbakeshwar"],
        travelMode: google.maps.TravelMode.DRIVING
    }, function (response, status) {

        if (status === "OK") {
            var distance = response.rows[0].elements[0].distance.text;
            var duration = response.rows[0].elements[0].duration.text;

            alert("Distance: " + distance + "\nTime: " + duration);

