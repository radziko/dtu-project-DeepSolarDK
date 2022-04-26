# Extracting positive predictions for a specific municipality

import pandas as pd
from itertools import chain
from shapely.geometry import Polygon
from shapely.ops import unary_union
import json
from shapely.geometry import Point

muni = "Herlev"

with open('../../municipalities.geojson') as f:
    data = json.load(f)

def definePolygon(muni):
    # Load geojson for all German states and select NRW

    polygons_tuple = []
    # Load geojson for all German states and select NRW
    for feature in data['features']:

        # Select the state of NRW
        if feature['properties']['label_en'] == muni:  # HER er ændret
            # list containing all NRW coordinates
            nrw_coords = feature['geometry']['coordinates']

            # Unlist nrw_coords
            nrw_coords = list(chain(*nrw_coords))

            nrw_coords_tuples = [tuple(elem[:2]) for elem in nrw_coords]
            polygons_tuple.append(nrw_coords_tuples)
    # It is a closed polygon
    # TODO add assert statement to verify that it is a closed polygon
    #polygon = Polygon(nrw_coords_tuples)

    polygons = []
    [polygons.append(Polygon(eachpoly)) for eachpoly in polygons_tuple]  # Ensure we get list of all polygons
    # We use Polygon() to get these

    # ___________Make multipolygons____________
    new_shape = unary_union(polygons)
    return new_shape

#print(definePolygon(muni = "Herlev"))

# Open data
with open('../../bbr_solar.csv', 'r') as f:
    d = pd.read_csv(f)

# Get coords with solarpanels within muni's polygon
new_shape = definePolygon(muni = muni)
solarp_for_muni = []
for (a,b) in zip(d['lat'],d['lon']):
    LL = Point(b, a)
    if new_shape.intersects(LL):
        solarp_for_muni.append([b,a])

# Write into csv-file
import csv
data = solarp_for_muni
file = open('../../data/pv_database/muni_database.csv', 'w+', newline ='')
with file:
    write = csv.writer(file)
    write.writerow(['lon','lat'])
    write.writerows(data)
print("There are", len(solarp_for_muni), "solar images in",  muni, '\n', "The data from BBR is saved in ¨muni_database.csv¨")
