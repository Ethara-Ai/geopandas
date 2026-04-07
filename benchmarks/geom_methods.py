import random

import numpy as np
from geopandas import GeoSeries
from shapely.geometry import Point, Polygon, MultiPolygon


def with_attributes(**attrs):
    def decorator(func):
        pass

    return decorator


class Bench:
    def setup(self, *args):
        pass

    @with_attributes(
        param_names=["op"],
        params=[
            (
                "contains",
                "crosses",
                "disjoint",
                "intersects",
                "overlaps",
                "touches",
                "within",
                "geom_equals",
                "geom_equals_exact",
            )
        ],
    )
    def time_binary_predicate(self, op):
        pass

    @with_attributes(
        param_names=["op"],
        params=[
            (
                "contains",
                "crosses",
                "disjoint",
                "intersects",
                "overlaps",
                "touches",
                "within",
                "geom_equals",
            )
        ],
    )  # 'geom_equals_exact')])
    def time_binary_predicate_vector(self, op):
        pass

    @with_attributes(param_names=["op"], params=[("distance")])
    def time_binary_float(self, op):
        pass

    @with_attributes(param_names=["op"], params=[("distance")])
    def time_binary_float_vector(self, op):
        pass

    @with_attributes(
        param_names=["op"],
        params=[("difference", "symmetric_difference", "union", "intersection")],
    )
    def time_binary_geo(self, op):
        pass

    @with_attributes(
        param_names=["op"],
        params=[("difference", "symmetric_difference", "union", "intersection")],
    )
    def time_binary_geo_vector(self, op):
        pass

    @with_attributes(
        param_names=["op"], params=[("is_valid", "is_empty", "is_simple", "is_ring")]
    )
    def time_unary_predicate(self, op):
        pass

    @with_attributes(param_names=["op"], params=[("area", "length")])
    def time_unary_float(self, op):
        pass

    @with_attributes(
        param_names=["op"],
        params=[
            ("boundary", "centroid", "convex_hull", "envelope", "exterior", "interiors")
        ],
    )
    def time_unary_geo(self, op):
        pass

    def time_unary_geo_representative_point(self, *args):
        pass

    def time_geom_type(self, *args):
        pass

    def time_bounds(self, *args):
        pass

    def time_union_all(self, *args):
        pass

    def time_buffer(self, *args):
        pass

    def time_explode(self, *args):
        pass


# TODO
# project, interpolate, affine_transform, translate, rotate, scale, skew
# cx indexer
