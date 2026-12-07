import json
from pathlib import Path

import folium
import streamlit as st
from branca.element import MacroElement
from folium.template import Template
from streamlit_folium import st_folium

_FRAME_BOX_JS = Path(__file__).with_name("frame_box.js").read_text()


class FrameBox(MacroElement):
    """Attach frame_box.js so the map zooms to the whole rectangle."""

    _template = Template(
        "{% macro script(this, kwargs) %}{{ this.code | safe }}{% endmacro %}"
    )

    def __init__(self, bounds):
        super().__init__()
        self._name = "FrameBox"
        self.bounds = bounds
        self.code = ""

    def render(self, **kwargs):
        self.code = _FRAME_BOX_JS.replace("__MAP__", self._parent.get_name()).replace(
            "__BOUNDS__", json.dumps(self.bounds)
        )
        return super().render(**kwargs)

# Sentinel-2 tile 34UCA: west, south, east, north in degrees
WEST, SOUTH, EAST, NORTH = 18.1786675, 49.5317312, 19.752783, 50.5453332

st.set_page_config(page_title="InBoxForest", layout="wide")
st.title("InBoxForest")
st.write("The forest data in just one box")

with st.expander("Box coordinates"):
    south = st.number_input("South", value=SOUTH, format="%.4f")
    north = st.number_input("North", value=NORTH, format="%.4f")
    east = st.number_input("East", value=EAST, format="%.4f")
    west = st.number_input("West", value=WEST, format="%.4f")

box = [
    [min(south, north), min(west, east)],
    [max(south, north), max(west, east)],
]
scene = folium.Map(
    location=[(south + north) / 2, (west + east) / 2],
    zoom_start=9,
    tiles=None,
)
folium.TileLayer("OpenStreetMap", name="OpenStreetMap", show=False).add_to(scene) #1st layer
folium.TileLayer(
    tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
    attr="Esri",
    name="Satellite",
    show=True,
).add_to(scene)
folium.Rectangle(
    bounds=box,
    color="#e23b3b",
    weight=2,
    fill=False,
).add_to(scene)
lat_span = abs(north - south)
lon_span = abs(east - west)
if lat_span < 1e-8 and lon_span < 1e-8:
    scene.zoom_start = 16
else:
    scene.add_child(FrameBox(box))
folium.LayerControl(collapsed=False).add_to(scene)

st_folium(
    scene,
    height=560,
    use_container_width=True,
    returned_objects=[],
    key=f"{south}-{north}-{east}-{west}",
)
