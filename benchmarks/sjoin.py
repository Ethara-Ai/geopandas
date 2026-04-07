import random

from geopandas import GeoDataFrame, GeoSeries, sjoin
from shapely.geometry import Point, LineString, Polygon
import numpy as np


class Bench:
    param_names = ["op"]
    params = [("intersects", "contains", "within")]

    def setup(self, *args):
        pass

    def time_sjoin(self, predicate):
        pass
