// Zoom to the closest level that still shows the whole rectangle.
// Streamlit sets the zoom after the map is built, and the map's size is
// often still 0x0 at that moment. Wait, measure the real size, then fit.
// __MAP__ and __BOUNDS__ are filled in by main.py.
(function (map, bounds) {
    map.whenReady(function () {
        setTimeout(function () {
            map.invalidateSize();
            map.fitBounds(bounds, {padding: [40, 40], maxZoom: 16});
        }, 50);
    });
})(__MAP__, __BOUNDS__);
