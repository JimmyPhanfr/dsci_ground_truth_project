"""
Run inside QGIS: Plugins > Python Console > Show Editor > open this file > Run.
Set DATA_DIR to the folder holding site_results.csv and comparisons.csv.

Builds:
  - OpenStreetMap basemap
  - "SOC change by site"   graduated diverging colours (loss = brown, gain = green),
                            point size = number of comparisons
  - "Model vs zero"        green = tuned RF beats predicting zero at that site
  - "Comparisons"          every control/treatment pair (hidden by default),
                            filter it by comparisontype in Layer Properties > Source
"""
import os
from qgis.core import (QgsProject, QgsVectorLayer, QgsRasterLayer, QgsGraduatedSymbolRenderer,
                       QgsRendererRange, QgsMarkerSymbol, QgsCategorizedSymbolRenderer,
                       QgsRendererCategory, QgsProperty, QgsSymbolLayer,
                       QgsPalLayerSettings, QgsVectorLayerSimpleLabeling, QgsTextFormat)
from qgis.PyQt.QtGui import QColor, QFont

DATA_DIR = r"C:\Users\andic\Downloads\sprint3_qgis\qgis"
project = QgsProject.instance()


def csv_layer(name, filename):
    path = os.path.join(DATA_DIR, filename).replace("\\", "/")
    uri = (f"file:///{path}?type=csv&delimiter=,&xField=longitude&yField=latitude"
           f"&crs=EPSG:4326&detectTypes=yes&spatialIndex=yes")
    lyr = QgsVectorLayer(uri, name, "delimitedtext")
    if not lyr.isValid():
        raise RuntimeError(f"Could not load {path}")
    return lyr


# Basemap
osm = QgsRasterLayer("type=xyz&url=https://tile.openstreetmap.org/{z}/{x}/{y}.png&zmax=19&zmin=0",
                     "OpenStreetMap", "wms")
project.addMapLayer(osm)

# 1) SOC change by site
soc = csv_layer("SOC change by site", "site_results.csv")
breaks = [(-1.0, -0.30, "#8c510a", "Loss > 0.30"),
          (-0.30, -0.10, "#d8b365", "Loss 0.10 to 0.30"),
          (-0.10, 0.10, "#f5f5f5", "About no change"),
          (0.10, 0.30, "#5ab4ac", "Gain 0.10 to 0.30"),
          (0.30, 2.0, "#01665e", "Gain > 0.30")]
ranges = []
for lo, hi, color, label in breaks:
    sym = QgsMarkerSymbol.createSimple({"name": "circle", "color": color,
                                        "outline_color": "#333333", "outline_width": "0.3"})
    # size scales with number of comparisons at the site
    sym.symbolLayer(0).setDataDefinedProperty(
        QgsSymbolLayer.PropertySize,
        QgsProperty.fromExpression('scale_linear("n_comparisons", 1, 90, 2.5, 9)'))
    ranges.append(QgsRendererRange(lo, hi, sym, label))
soc.setRenderer(QgsGraduatedSymbolRenderer("mean_actual_soc_diff", ranges))

lab = QgsPalLayerSettings()
lab.fieldName = "sitecode"
fmt = QgsTextFormat()
fmt.setFont(QFont("Arial", 7))
fmt.setSize(7)
lab.setFormat(fmt)
soc.setLabeling(QgsVectorLayerSimpleLabeling(lab))
soc.setLabelsEnabled(True)
project.addMapLayer(soc)

# 2) Model vs zero
mvz = csv_layer("Model vs zero (tuned RF)", "site_results.csv")
cats = []
for value, color, label in [(1, "#1b7837", "Model beats predicting zero"),
                            (0, "#c51b7d", "Zero is better")]:
    sym = QgsMarkerSymbol.createSimple({"name": "circle", "color": color, "size": "3",
                                        "outline_color": "white"})
    cats.append(QgsRendererCategory(value, sym, label))
mvz.setRenderer(QgsCategorizedSymbolRenderer("model_beats_zero", cats))
project.addMapLayer(mvz)
project.layerTreeRoot().findLayer(mvz.id()).setItemVisibilityChecked(False)

# 3) All comparisons (hidden)
comp = csv_layer("Comparisons", "comparisons.csv")
project.addMapLayer(comp)
project.layerTreeRoot().findLayer(comp.id()).setItemVisibilityChecked(False)

iface.mapCanvas().setExtent(iface.mapCanvas().mapSettings()
                            .layerExtentToOutputExtent(soc, soc.extent()))
iface.mapCanvas().refresh()
print("Loaded. Note: points are at state centres until real site coordinates are added.")
