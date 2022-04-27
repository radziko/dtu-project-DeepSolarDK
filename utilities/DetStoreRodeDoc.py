import pickle
from itertools import chain
import numpy as np
from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import cascaded_union, unary_union
from matplotlib import pyplot as plt
from descartes import PolygonPatch
from shapely.geometry import Point


import json


with open('municipalities.geojson') as f:
    data = json.load(f)


def definePolygon(muni = "Herlev"):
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

    return polygons_tuple


from math import sqrt

if __name__ == '__main__':
    polygons = []
    [polygons.append(Polygon(eachpoly)) for eachpoly in definePolygon()]  # Ensure we get list of all polygons
    # We use Polygon() to get these

    # ___________Make multipolygons____________
    new_shape = unary_union(polygons)

    #fig = plt.figure(1, figsize=SIZE, dpi=90)

    #cmulti1 = MultiPolygon([a,b])
    #ax = fig.add_subplot(121)

    #print(b.area)
    #print(multi1.area)

    #for polygon in multi1:
        #plot_coords(ax, polygon.exterior)
    #    patch = PolygonPatch(polygon, alpha=0.5, zorder=2)
    #    ax.add_patch(patch)

    import csv
    listen = list(new_shape.exterior.coords)

    file = open('xHerlev_data/Herlev_poly.csv', 'w+', newline='')
    with file:
        write = csv.writer(file)
        write.writerow(['lon', 'lat'])
        write.writerows(listen)

"""
    for geom in new_shape.geoms:
        plt.plot(*geom.exterior.xy)

    # Set (current) axis to be equal before showing plot
    #plt.gca().axis("equal")
    plt.axis('square')

    plt.show()
"""


