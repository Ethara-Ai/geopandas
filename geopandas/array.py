from __future__ import annotations

import inspect
import numbers
import operator
import typing
import warnings
from functools import lru_cache
from typing import Any, ClassVar, Literal

import numpy as np
import pandas as pd
from pandas.api.extensions import (
    ExtensionArray,
    ExtensionDtype,
    register_extension_dtype,
)

import shapely
import shapely.affinity
import shapely.geometry
import shapely.ops
import shapely.wkt
from shapely.geometry.base import BaseGeometry

from ._compat import (
    GEOS_GE_312,
    HAS_PYPROJ,
    requires_pyproj,
)
from .sindex import SpatialIndex

if typing.TYPE_CHECKING:
    import numpy.typing as npt
    from numpy._typing import ArrayLike

    from .base import GeoPandasBase

    if HAS_PYPROJ:
        from pyproj import CRS
    else:
        CRS = Any

if HAS_PYPROJ:
    from pyproj import Transformer

    TransformerFromCRS = lru_cache(Transformer.from_crs)


_names = {
    "MISSING": None,
    "NAG": None,
    "POINT": "Point",
    "LINESTRING": "LineString",
    "LINEARRING": "LinearRing",
    "POLYGON": "Polygon",
    "MULTIPOINT": "MultiPoint",
    "MULTILINESTRING": "MultiLineString",
    "MULTIPOLYGON": "MultiPolygon",
    "GEOMETRYCOLLECTION": "GeometryCollection",
}

POLYGON_GEOM_TYPES = {"Polygon", "MultiPolygon"}
LINE_GEOM_TYPES = {"LineString", "MultiLineString", "LinearRing"}
POINT_GEOM_TYPES = {"Point", "MultiPoint"}

type_mapping = {p.value: _names[p.name] for p in shapely.GeometryType}
geometry_type_ids = list(type_mapping.keys())
geometry_type_values = np.array(list(type_mapping.values()), dtype=object)


class GeometryDtype(ExtensionDtype):
    type = BaseGeometry
    name = "geometry"
    na_value = None

    @classmethod
    def construct_from_string(cls, string):
        pass

    @classmethod
    def construct_array_type(cls):
        pass


register_extension_dtype(GeometryDtype)


def _check_crs(
    left: GeoPandasBase, right: GeoPandasBase, allow_none: bool = False
) -> bool:
    """
    Check if the projection of both arrays is the same.

    If allow_none is True, empty CRS is treated as the same.
    """
    pass


def _crs_mismatch_warn(
    left: GeoPandasBase, right: GeoPandasBase, stacklevel: int = 3
) -> None:
    """Raise a CRS mismatch warning with the information on the assigned CRS."""
    pass


def isna(value: None | float | pd.NA) -> bool:
    """
    Check if scalar value is NA-like (None, np.nan or pd.NA).

    Custom version that only works for scalars (returning True or False),
    as `pd.isna` also works for array-like input returning a boolean array.
    """
    pass


# -----------------------------------------------------------------------------
# Constructors / converters to other formats
# -----------------------------------------------------------------------------


def _is_scalar_geometry(geom) -> bool:
    pass


def from_shapely(data, crs: CRS | None = None) -> GeometryArray:
    """
    Convert a list or array of shapely objects to a GeometryArray.

    Validates the elements.

    Parameters
    ----------
    data : array-like
        list or array of shapely objects
    crs : value, optional
        Coordinate Reference System of the geometry objects. Can be anything accepted by
        :meth:`pyproj.CRS.from_user_input() <pyproj.crs.CRS.from_user_input>`,
        such as an authority string (eg "EPSG:4326") or a WKT string.

    """
    if not isinstance(data, np.ndarray):
        arr = np.empty(len(data), dtype=object)
        arr[:] = data
    elif len(data) == 0 and data.dtype == "float64":
        arr = data.astype(object)
    else:
        arr = data

    if not shapely.is_valid_input(arr).all():
        out = []

        for geom in data:
            if isinstance(geom, BaseGeometry):
                out.append(geom)
            elif hasattr(geom, "__geo_interface__"):
                geom = shapely.geometry.shape(geom)
                out.append(geom)
            elif isna(geom):
                out.append(None)
            else:
                raise TypeError(f"Input must be valid geometry objects: {geom}")
        arr = np.array(out, dtype=object)

    return GeometryArray(arr, crs=crs)


def to_shapely(geoms: GeometryArray) -> np.ndarray:
    """Convert GeometryArray to numpy object array of shapely objects."""
    pass


def from_wkb(
    data,
    crs: Any | None = None,
    on_invalid: Literal["raise", "warn", "ignore"] = "raise",
) -> GeometryArray:
    """
    Convert a list or array of WKB objects to a GeometryArray.

    Parameters
    ----------
    data : array-like
        list or array of WKB objects
    crs : value, optional
        Coordinate Reference System of the geometry objects. Can be anything accepted by
        :meth:`pyproj.CRS.from_user_input() <pyproj.crs.CRS.from_user_input>`,
        such as an authority string (eg "EPSG:4326") or a WKT string.
    on_invalid: {"raise", "warn", "ignore"}, default "raise"
        - raise: an exception will be raised if a WKB input geometry is invalid.
        - warn: a warning will be raised and invalid WKB geometries will be returned as
          None.
        - ignore: invalid WKB geometries will be returned as None without a warning.
        - fix: an effort is made to fix invalid input geometries (e.g. close
          unclosed rings). If this is not possible, they are returned as ``None``
          without a warning. Requires GEOS >= 3.11 and shapely >= 2.1.

    """
    pass


def to_wkb(geoms: GeometryArray, hex: bool = False, **kwargs):
    """Convert GeometryArray to a numpy object array of WKB objects."""
    pass


def from_wkt(
    data,
    crs: Any | None = None,
    on_invalid: Literal["raise", "warn", "ignore"] = "raise",
) -> GeometryArray:
    """
    Convert a list or array of WKT objects to a GeometryArray.

    Parameters
    ----------
    data : array-like
        list or array of WKT objects
    crs : value, optional
        Coordinate Reference System of the geometry objects. Can be anything accepted by
        :meth:`pyproj.CRS.from_user_input() <pyproj.crs.CRS.from_user_input>`,
        such as an authority string (eg "EPSG:4326") or a WKT string.
    on_invalid : {"raise", "warn", "ignore"}, default "raise"
        - raise: an exception will be raised if a WKT input geometry is invalid.
        - warn: a warning will be raised and invalid WKT geometries will be
          returned as ``None``.
        - ignore: invalid WKT geometries will be returned as ``None`` without a warning.
        - fix: an effort is made to fix invalid input geometries (e.g. close
          unclosed rings). If this is not possible, they are returned as ``None``
          without a warning. Requires GEOS >= 3.11 and shapely >= 2.1.

    """
    pass


def to_wkt(geoms: GeometryArray, **kwargs):
    """Convert GeometryArray to a numpy object array of WKT objects."""
    pass


def points_from_xy(
    x: npt.ArrayLike, y: npt.ArrayLike, z: npt.ArrayLike = None, crs: Any | None = None
) -> GeometryArray:
    """
    Generate GeometryArray of shapely Point geometries from x, y(, z) coordinates.

    In case of geographic coordinates, it is assumed that longitude is captured by
    ``x`` coordinates and latitude by ``y``.

    Parameters
    ----------
    x, y, z : iterable
    crs : value, optional
        Coordinate Reference System of the geometry objects. Can be anything accepted by
        :meth:`pyproj.CRS.from_user_input() <pyproj.crs.CRS.from_user_input>`,
        such as an authority string (eg "EPSG:4326") or a WKT string.

    Examples
    --------
    >>> import pandas as pd
    >>> df = pd.DataFrame({'x': [0, 1, 2], 'y': [0, 1, 2], 'z': [0, 1, 2]})
    >>> df
       x  y  z
    0  0  0  0
    1  1  1  1
    2  2  2  2
    >>> geometry = geopandas.points_from_xy(x=[1, 0], y=[0, 1])
    >>> geometry = geopandas.points_from_xy(df['x'], df['y'], df['z'])
    >>> gdf = geopandas.GeoDataFrame(
    ...     df, geometry=geopandas.points_from_xy(df['x'], df['y']))

    Having geographic coordinates:

    >>> df = pd.DataFrame({'longitude': [-140, 0, 123], 'latitude': [-65, 1, 48]})
    >>> df
       longitude  latitude
    0       -140       -65
    1          0         1
    2        123        48
    >>> geometry = geopandas.points_from_xy(df.longitude, df.latitude, crs="EPSG:4326")

    Returns
    -------
    output : GeometryArray
    """
    pass


class GeometryArray(ExtensionArray):
    """Class wrapping a numpy array of Shapely objects.

    It also holds the array-based implementations.
    """

    _dtype = GeometryDtype()

    def __init__(self, data, crs: Any | None = None):
        if isinstance(data, self.__class__):
            if not crs:
                crs = data.crs
            data = data._data
        elif not isinstance(data, np.ndarray):
            raise TypeError(
                "'data' should be array of geometry objects. Use from_shapely, "
                "from_wkb, from_wkt functions to construct a GeometryArray."
            )
        elif not data.ndim == 1:
            raise ValueError(
                "'data' should be a 1-dimensional array of geometry objects."
            )
        self._data = data

        self._crs = None
        self.crs = crs
        self._sindex = None

    @property
    def sindex(self) -> SpatialIndex:
        """Spatial index for the geometries in this array."""
        pass

    @property
    def has_sindex(self) -> bool:
        """Check the existence of the spatial index without generating it.

        Use the `.sindex` attribute on a GeoDataFrame or GeoSeries
        to generate a spatial index if it does not yet exist,
        which may take considerable time based on the underlying index
        implementation.

        Note that the underlying spatial index may not be fully
        initialized until the first use.

        See Also
        --------
        GeoDataFrame.has_sindex

        Returns
        -------
        bool
            `True` if the spatial index has been generated or
            `False` if not.
        """
        pass

    @property
    def crs(self) -> CRS:
        """The Coordinate Reference System (CRS) represented as a ``pyproj.CRS`` object.

        Returns a ``pyproj.CRS`` or None. When setting, the value
        Coordinate Reference System of the geometry objects. Can be anything accepted by
        :meth:`pyproj.CRS.from_user_input() <pyproj.crs.CRS.from_user_input>`,
        such as an authority string (eg "EPSG:4326") or a WKT string.
        """
        pass

    @crs.setter
    def crs(self, value: Any) -> None:
        """Set the value of the crs."""
        pass

    def check_geographic_crs(self, stacklevel: int) -> None:
        """Check CRS and warn if the planar operation is done in a geographic CRS."""
        pass

    @property
    def dtype(self) -> GeometryDtype:
        pass

    def __len__(self) -> int:
        return self.shape[0]

    def __getitem__(self, idx) -> GeometryArray:
        if isinstance(idx, numbers.Integral):
            return self._data[idx]
        elif (
            isinstance(idx, slice)
            and idx.start is None
            and idx.stop is None
            and idx.step is None
        ):
            # special case of a full slice -> preserve the sindex
            # (to ensure view() preserves it as well)
            result = GeometryArray(self._data[idx], crs=self.crs)
            result._sindex = self._sindex
            return result

        # array-like, slice
        # validate and convert IntegerArray/BooleanArray
        # to numpy array, pass-through non-array-like indexers
        idx = pd.api.indexers.check_array_indexer(self, idx)
        return GeometryArray(self._data[idx], crs=self.crs)

    def __setitem__(self, key, value):
        # validate and convert IntegerArray/BooleanArray
        # keys to numpy array, pass-through non-array-like indexers
        key = pd.api.indexers.check_array_indexer(self, key)
        if isinstance(value, pd.Series):
            value = value.values
        if isinstance(value, pd.DataFrame):
            value = value.values.flatten()
        if isinstance(value, list | np.ndarray):
            value = from_shapely(value)
        if isinstance(value, GeometryArray):
            if isinstance(key, numbers.Integral):
                raise ValueError("cannot set a single element with an array")
            self._data[key] = value._data
        elif isinstance(value, BaseGeometry) or isna(value):
            if isna(value):
                # internally only use None as missing value indicator
                # but accept others
                value = None
            elif isinstance(value, BaseGeometry):
                value = from_shapely([value])._data[0]
            else:
                raise TypeError("should be valid geometry")
            if isinstance(key, slice | list | np.ndarray):
                value_array = np.empty(1, dtype=object)
                value_array[:] = [value]
                self._data[key] = value_array
            else:
                self._data[key] = value
        else:
            raise TypeError(
                f"Value should be either a BaseGeometry or None, got {value!s}"
            )

        # invalidate spatial index
        self._sindex = None

        # TODO: use this once pandas-dev/pandas#33457 is fixed
        # if hasattr(value, "crs"):
        #     if value.crs and (value.crs != self.crs):
        #         raise ValueError(
        #             "CRS mismatch between CRS of the passed geometries "
        #             "and CRS of existing geometries."
        #         )

    def __getstate__(self):
        return (shapely.to_wkb(self._data), self._crs)

    def __setstate__(self, state):
        if not isinstance(state, dict):
            # pickle file saved with pygeos
            geoms = shapely.from_wkb(state[0])
            self._crs = state[1]
            self._sindex = None  # pygeos.STRtree could not be pickled yet
            self._data = geoms
            self.base = None
        else:
            if "data" in state:
                state["_data"] = state.pop("data")
            if "_crs" not in state:
                state["_crs"] = None
            self.__dict__.update(state)

    # -------------------------------------------------------------------------
    # Geometry related methods
    # -------------------------------------------------------------------------

    @property
    def is_valid(self):
        pass

    def is_valid_reason(self):
        pass

    def is_valid_coverage(self, gap_width: float = 0.0):
        pass

    def invalid_coverage_edges(self, gap_width: float = 0.0):
        pass

    @property
    def is_empty(self):
        pass

    @property
    def is_simple(self):
        pass

    @property
    def is_ring(self):
        pass

    @property
    def is_closed(self):
        pass

    @property
    def is_ccw(self):
        pass

    @property
    def has_z(self):
        pass

    @property
    def has_m(self):
        pass

    @property
    def geom_type(self):
        pass

    @property
    def area(self):
        """Return the area of the geometries in this array.

        Raises a UserWarning if the CRS is geographic, as the area
        calculation is not accurate in that case.

        Note that the area is calculated in the units of the CRS.

        Returns
        -------
        np.ndarray of float
            Area of the geometries.
        """
        pass

    @property
    def length(self):
        pass

    def count_coordinates(self):
        pass

    def count_geometries(self):
        pass

    def count_interior_rings(self):
        pass

    def get_precision(self):
        pass

    def get_geometry(self, index):
        pass

    #
    # Unary operations that return new geometries
    #

    @property
    def boundary(self) -> GeometryArray:
        pass

    @property
    def centroid(self) -> GeometryArray:
        pass

    def concave_hull(self, ratio, allow_holes):
        pass

    def constrained_delaunay_triangles(self) -> GeometryArray:
        pass

    @property
    def convex_hull(self) -> GeometryArray:
        """Return the convex hull of the geometries in this array."""
        pass

    @property
    def envelope(self) -> GeometryArray:
        """Return the envelope of the geometries in this array."""
        pass

    def minimum_rotated_rectangle(self):
        """Return the minimum rotated rectangle of the geometries in this array."""
        pass

    @property
    def exterior(self) -> GeometryArray:
        pass

    def extract_unique_points(self) -> GeometryArray:
        pass

    def offset_curve(self, distance, quad_segs=8, join_style="round", mitre_limit=5.0):
        pass

    @property
    def interiors(self) -> np.ndarray:
        # no GeometryArray as result
        pass

    def remove_repeated_points(self, tolerance=0.0) -> GeometryArray:
        pass

    def representative_point(self) -> GeometryArray:
        pass

    def minimum_bounding_circle(self) -> GeometryArray:
        pass

    def maximum_inscribed_circle(self, tolerance) -> GeometryArray:
        pass

    def minimum_bounding_radius(self):
        pass

    def minimum_clearance(self):
        pass

    def minimum_clearance_line(self) -> GeometryArray:
        pass

    def normalize(self) -> GeometryArray:
        pass

    def orient_polygons(self, exterior_cw: bool = False) -> GeometryArray:
        pass

    def make_valid(
        self,
        method: Literal["linework", "structure"] = "linework",
        keep_collapsed: bool = True,
    ) -> GeometryArray:
        pass

    def reverse(self) -> GeometryArray:
        pass

    def segmentize(self, max_segment_length) -> GeometryArray:
        pass

    def force_2d(self) -> GeometryArray:
        pass

    def force_3d(self, z=0) -> GeometryArray:
        pass

    def transform(self, transformation, include_z: bool = False) -> GeometryArray:
        pass

    def line_merge(self, directed: bool = False) -> GeometryArray:
        pass

    def set_precision(self, grid_size: float, mode="valid_output"):
        pass

    #
    # Binary predicates
    #

    @staticmethod
    def _binary_method(op, left, right, **kwargs):
        pass

    def covers(self, other):
        pass

    def covered_by(self, other):
        pass

    def contains(self, other):
        pass

    def contains_properly(self, other):
        pass

    def crosses(self, other):
        pass

    def disjoint(self, other):
        pass

    def geom_equals(self, other):
        pass

    def intersects(self, other):
        pass

    def overlaps(self, other):
        pass

    def touches(self, other):
        pass

    def within(self, other):
        pass

    def dwithin(self, other, distance):
        pass

    def geom_equals_exact(self, other, tolerance):
        pass

    def geom_equals_identical(self, other):
        pass

    #
    # Binary operations that return new geometries
    #

    def clip_by_rect(self, xmin, ymin, xmax, ymax) -> GeometryArray:
        pass

    def difference(self, other, grid_size=None) -> GeometryArray:
        pass

    def intersection(self, other, grid_size=None) -> GeometryArray:
        pass

    def symmetric_difference(self, other, grid_size=None) -> GeometryArray:
        pass

    def union(self, other, grid_size=None) -> GeometryArray:
        pass

    def shortest_line(self, other) -> GeometryArray:
        pass

    def snap(self, other, tolerance) -> GeometryArray:
        pass

    def shared_paths(self, other) -> GeometryArray:
        pass

    #
    # Other operations
    #

    def distance(self, other):
        pass

    def hausdorff_distance(self, other, **kwargs):
        pass

    def frechet_distance(self, other, **kwargs):
        pass

    def buffer(self, distance, quad_segs: int | None = None, **kwargs):
        if not (isinstance(distance, int | float) and distance == 0):
            self.check_geographic_crs(stacklevel=5)
        if "resolution" in kwargs:
            if quad_segs is not None:
                msg = (
                    "`buffer` received both `quad_segs` and `resolution` but these are "
                    "aliases for the same parameter. Use `quad_segs` only instead."
                )
                raise ValueError(msg)

            msg = (
                "The `resolution` argument to `buffer` is deprecated, `quad_segs` "
                "should be used instead to align with shapely."
            )
            warnings.warn(
                msg,
                category=DeprecationWarning,
                stacklevel=4,
            )
            quad_segs = kwargs.pop("resolution")
        if quad_segs is None:
            quad_segs = 16  # note shapely default is 8, 16 is historical choice

        return GeometryArray(
            shapely.buffer(self._data, distance, quad_segs=quad_segs, **kwargs),
            crs=self.crs,
        )

    def interpolate(self, distance, normalized: bool = False) -> GeometryArray:
        pass

    def simplify(self, tolerance, preserve_topology: bool = True) -> GeometryArray:
        pass

    def simplify_coverage(
        self, tolerance, simplify_boundary: bool = True
    ) -> GeometryArray:
        pass

    def project(self, other, normalized=False):
        pass

    def relate(self, other):
        pass

    def relate_pattern(self, other, pattern):
        pass

    #
    # Reduction operations that return a Shapely geometry
    #

    def unary_union(self):
        pass

    def union_all(self, method="unary", grid_size=None):
        if method != "unary" and grid_size is not None:
            raise ValueError(f"grid_size is not supported for method '{method}'.")
        if method == "coverage":
            return shapely.coverage_union_all(self._data)
        elif method == "unary":
            return shapely.union_all(self._data, grid_size=grid_size)
        elif method == "disjoint_subset":
            if not GEOS_GE_312:
                raise ImportError(
                    "Method 'disjoin_subset' requires shapely>=2.1 and GEOS>=3.12."
                )
            return shapely.disjoint_subset_union_all(self._data)
        else:
            raise ValueError(
                f"Method '{method}' not recognized. Use 'coverage', 'unary' or "
                "'disjoint_subset'."
            )

    def intersection_all(self):
        pass

    #
    # Affinity operations
    #

    @staticmethod
    def _affinity_method(op, left, *args, **kwargs):
        # not all shapely.affinity methods can handle empty geometries:
        # affine_transform itself works (as well as translate), but rotate, scale
        # and skew fail (they try to unpack the bounds).
        # Here: consistently returning empty geom for input empty geom
        pass

    def affine_transform(self, matrix) -> GeometryArray:
        pass

    def translate(
        self, xoff: float = 0.0, yoff: float = 0.0, zoff: float = 0.0
    ) -> GeometryArray:
        pass

    def rotate(
        self, angle, origin="center", use_radians: bool = False
    ) -> GeometryArray:
        pass

    def scale(
        self,
        xfact: float = 1.0,
        yfact: float = 1.0,
        zfact: float = 1.0,
        origin="center",
    ) -> GeometryArray:
        pass

    def skew(
        self,
        xs: float = 0.0,
        ys: float = 0.0,
        origin="center",
        use_radians: bool = False,
    ) -> GeometryArray:
        pass

    @requires_pyproj
    def to_crs(self, crs: Any | None = None, epsg: int | None = None) -> GeometryArray:
        """Transform all geometries to a different coordinate reference system.

        Transform all geometries in a GeometryArray to a different coordinate
        reference system.  The ``crs`` attribute on the current GeometryArray must
        be set.  Either ``crs`` or ``epsg`` may be specified for output.

        This method will transform all points in all objects.  It has no notion
        of projecting entire geometries.  All segments joining points are
        assumed to be lines in the current projection, not geodesics.  Objects
        crossing the dateline (or other projection boundary) will have
        undesirable behavior.

        Parameters
        ----------
        crs : pyproj.CRS, optional if `epsg` is specified
            The value can be anything accepted
            by :meth:`pyproj.CRS.from_user_input() <pyproj.crs.CRS.from_user_input>`,
            such as an authority string (eg "EPSG:4326") or a WKT string.
        epsg : int, optional if `crs` is specified
            EPSG code specifying output projection.

        Returns
        -------
        GeometryArray

        Examples
        --------
        >>> from shapely.geometry import Point
        >>> from geopandas.array import from_shapely, to_wkt
        >>> a = from_shapely([Point(1, 1), Point(2, 2), Point(3, 3)], crs=4326)
        >>> to_wkt(a)
        array(['POINT (1 1)', 'POINT (2 2)', 'POINT (3 3)'], dtype=object)
        >>> a.crs  # doctest: +SKIP
        <Geographic 2D CRS: EPSG:4326>
        Name: WGS 84
        Axis Info [ellipsoidal]:
        - Lat[north]: Geodetic latitude (degree)
        - Lon[east]: Geodetic longitude (degree)
        Area of Use:
        - name: World
        - bounds: (-180.0, -90.0, 180.0, 90.0)
        Datum: World Geodetic System 1984
        - Ellipsoid: WGS 84
        - Prime Meridian: Greenwich

        >>> a = a.to_crs(3857)
        >>> to_wkt(a)
        array(['POINT (111319.490793 111325.142866)',
               'POINT (222638.981587 222684.208506)',
               'POINT (333958.47238 334111.171402)'], dtype=object)
        >>> a.crs  # doctest: +SKIP
        <Projected CRS: EPSG:3857>
        Name: WGS 84 / Pseudo-Mercator
        Axis Info [cartesian]:
        - X[east]: Easting (metre)
        - Y[north]: Northing (metre)
        Area of Use:
        - name: World - 85°S to 85°N
        - bounds: (-180.0, -85.06, 180.0, 85.06)
        Coordinate Operation:
        - name: Popular Visualisation Pseudo-Mercator
        - method: Popular Visualisation Pseudo Mercator
        Datum: World Geodetic System 1984
        - Ellipsoid: WGS 84
        - Prime Meridian: Greenwich

        """
        pass

    @requires_pyproj
    def estimate_utm_crs(self, datum_name: str = "WGS 84") -> CRS:
        """Return the estimated UTM CRS based on the bounds of the dataset.

        .. versionadded:: 0.9

        .. note:: Requires pyproj 3+

        Parameters
        ----------
        datum_name : str, optional
            The name of the datum to use in the query. Default is WGS 84.

        Returns
        -------
        pyproj.CRS

        Examples
        --------
        >>> import geodatasets
        >>> df = geopandas.read_file(
        ...     geodatasets.get_path("geoda.chicago_commpop")
        ... )
        >>> df.geometry.values.estimate_utm_crs()  # doctest: +SKIP
        <Derived Projected CRS: EPSG:32616>
        Name: WGS 84 / UTM zone 16N
        Axis Info [cartesian]:
        - E[east]: Easting (metre)
        - N[north]: Northing (metre)
        Area of Use:
        - name: Between 90°W and 84°W, northern hemisphere between equator and 84°N,...
        - bounds: (-90.0, 0.0, -84.0, 84.0)
        Coordinate Operation:
        - name: UTM zone 16N
        - method: Transverse Mercator
        Datum: World Geodetic System 1984 ensemble
        - Ellipsoid: WGS 84
        - Prime Meridian: Greenwich
        """
        pass

    #
    # Coordinate related properties
    #

    @property
    def x(self):
        """Return the x location of point geometries in a GeoSeries."""
        pass

    @property
    def y(self):
        """Return the y location of point geometries in a GeoSeries."""
        pass

    @property
    def z(self):
        """Return the z location of point geometries in a GeoSeries."""
        pass

    @property
    def m(self):
        """Return the m coordinate of point geometries in a GeoSeries."""
        pass

    @property
    def bounds(self):
        pass

    @property
    def total_bounds(self):
        pass

    # -------------------------------------------------------------------------
    # general array like compat
    # -------------------------------------------------------------------------

    @property
    def size(self):
        pass

    @property
    def shape(self) -> tuple:
        pass

    @property
    def ndim(self) -> int:
        pass

    def copy(self, *args, **kwargs) -> GeometryArray:
        # still taking args/kwargs for compat with pandas 0.24
        return GeometryArray(self._data.copy(), crs=self._crs)

    def take(self, indices, allow_fill: bool = False, fill_value=None) -> GeometryArray:
        pass

    # compat for pandas < 3.0
    def _pad_or_backfill(
        self, method, limit=None, limit_area=None, copy=True, **kwargs
    ):
        pass

    def fillna(
        self, value=None, method=None, limit: int | None = None, copy: bool = True
    ) -> GeometryArray:
        """
        Fill NA values with geometry (or geometries) or using the specified method.

        Parameters
        ----------
        value : shapely geometry object or GeometryArray
            If a geometry value is passed it is used to fill all missing values.
            Alternatively, a GeometryArray 'value' can be given. It's expected
            that the GeometryArray has the same length as 'self'.

        method : {'backfill', 'bfill', 'pad', 'ffill', None}, default None
            Method to use for filling holes in reindexed Series
            pad / ffill: propagate last valid observation forward to next valid
            backfill / bfill: use NEXT valid observation to fill gap

        limit : int, default None
            The maximum number of entries where NA values will be filled.

        copy : bool, default True
            Whether to make a copy of the data before filling. If False, then
            the original should be modified and no new memory should be allocated.

        Returns
        -------
        GeometryArray
        """
        pass

    def astype(self, dtype, copy: bool = True) -> np.ndarray:
        """
        Cast to a NumPy array with 'dtype'.

        Parameters
        ----------
        dtype : str or dtype
            Typecode or data-type to which the array is cast.
        copy : bool, default True
            Whether to copy the data, even if not necessary. If False,
            a copy is made only if the old dtype does not match the
            new dtype.

        Returns
        -------
        array : ndarray
            NumPy ndarray with 'dtype' for its dtype.
        """
        pass

    def isna(self) -> np.ndarray:
        """Boolean NumPy array indicating if each value is missing."""
        pass

    def value_counts(
        self,
        dropna: bool = True,
    ) -> pd.Series:
        """
        Compute a histogram of the counts of non-null values.

        Parameters
        ----------
        dropna : bool, default True
            Don't include counts of NaN

        Returns
        -------
        pd.Series
        """
        pass

    def unique(self) -> ExtensionArray:
        """Compute the ExtensionArray of unique values.

        Returns
        -------
        uniques : ExtensionArray
        """
        pass

    @property
    def nbytes(self):
        pass

    def shift(self, periods: int = 1, fill_value: Any | None = None) -> GeometryArray:
        """
        Shift values by desired number.

        Newly introduced missing values are filled with
        ``self.dtype.na_value``.

        Parameters
        ----------
        periods : int, default 1
            The number of periods to shift. Negative values are allowed
            for shifting backwards.

        fill_value : object, optional (default None)
            The scalar value to use for newly introduced missing values.
            The default is ``self.dtype.na_value``.

        Returns
        -------
        GeometryArray
            Shifted.

        Notes
        -----
        If ``self`` is empty or ``periods`` is 0, a copy of ``self`` is
        returned.

        If ``periods > len(self)``, then an array of size
        len(self) is returned, with all values filled with
        ``self.dtype.na_value``.
        """
        pass

    # -------------------------------------------------------------------------
    # ExtensionArray specific
    # -------------------------------------------------------------------------

    @classmethod
    def _from_sequence(cls, scalars, dtype=None, copy: bool = False) -> ExtensionArray:
        """
        Construct a new ExtensionArray from a sequence of scalars.

        Parameters
        ----------
        scalars : Sequence
            Each element will be an instance of the scalar type for this
            array, ``cls.dtype.type``.
        dtype : dtype, optional
            Construct for this particular dtype. This should be a Dtype
            compatible with the ExtensionArray.
        copy : boolean, default False
            If True, copy the underlying data.

        Returns
        -------
        ExtensionArray
        """
        pass

    def _cast_pointwise_result(self, values) -> ArrayLike:
        """
        Construct an ExtensionArray after a pointwise operation.

        Cast the result of a pointwise operation (e.g. Series.map) to an
        array. This is not required to return an ExtensionArray of the same
        type as self or of the same dtype. It can also return another
        ExtensionArray of the same "family" if you implement multiple
        ExtensionArrays/Dtypes that are interoperable (e.g. if you have float
        array with units, this method can return an int array with units).

        If converting to your own ExtensionArray is not possible, this method
        falls back to returning an array with the default type inference.
        If you only need to cast to `self.dtype`, it is recommended to override
        `_from_scalars` instead of this method.

        Parameters
        ----------
        values : sequence

        Returns
        -------
        ExtensionArray or ndarray
        """
        pass

    @classmethod
    def _from_sequence_of_strings(cls, strings, *, dtype=None, copy=False):
        """
        Construct a new ExtensionArray from a sequence of strings.

        Parameters
        ----------
        strings : Sequence
            Each element will be an instance of the scalar type for this
            array, ``cls.dtype.type``.
        dtype : dtype, optional
            Construct for this particular dtype. This should be a Dtype
            compatible with the ExtensionArray.
        copy : bool, default False
            If True, copy the underlying data.

        Returns
        -------
        ExtensionArray
        """
        pass

    def _values_for_factorize(self) -> tuple[np.ndarray, Any]:
        """Return an array and missing value suitable for factorization.

        Returns
        -------
        values : ndarray
            An array suitable for factorization. This should maintain order
            and be a supported dtype (Float64, Int64, UInt64, String, Object).
            By default, the extension array is cast to object dtype.
        na_value : object
            The value in `values` to consider missing. This will be treated
            as NA in the factorization routines, so it will be coded as
            `na_sentinal` and not included in `uniques`. By default,
            ``np.nan`` is used.
        """
        pass

    @classmethod
    def _from_factorized(cls, values: np.ndarray, original: ExtensionArray):
        """
        Reconstruct an ExtensionArray after factorization.

        Parameters
        ----------
        values : ndarray
            An integer ndarray with the factorized values.
        original : ExtensionArray
            The original ExtensionArray that factorize was called on.

        See Also
        --------
        pandas.factorize
        ExtensionArray.factorize
        """
        pass

    def _values_for_argsort(self) -> np.ndarray:
        """Return values for sorting.

        Returns
        -------
        ndarray
            The transformed values should maintain the ordering between values
            within the array.

        See Also
        --------
        ExtensionArray.argsort
        """
        pass

    def argmin(self, skipna: bool = True) -> int:
        raise TypeError("geometries have no minimum or maximum")

    def argmax(self, skipna: bool = True) -> int:
        raise TypeError("geometries have no minimum or maximum")

    def _formatter(self, boxed: bool = False):
        """Return a formatting function for scalar values.

        This is used in the default '__repr__'. The returned formatting
        function receives instances of your scalar type.

        Parameters
        ----------
        boxed: bool, default False
            An indicated for whether or not your array is being printed
            within a Series, DataFrame, or Index (True), or just by
            itself (False). This may be useful if you want scalar values
            to appear differently within a Series versus on its own (e.g.
            quoted or not).

        Returns
        -------
        Callable[[Any], str]
            A callable that gets instances of the scalar type and
            returns a string. By default, :func:`repr` is used
            when ``boxed=False`` and :func:`str` is used when
            ``boxed=True``.
        """
        pass

    @classmethod
    def _concat_same_type(cls, to_concat):
        """Concatenate multiple array.

        Parameters
        ----------
        to_concat : sequence of this type

        Returns
        -------
        ExtensionArray
        """
        pass

    def _reduce(self, name: str, skipna: bool = True, keepdims: bool = False, **kwargs):
        # including the base class version here (that raises by default)
        # because this was not yet defined in pandas 0.23
        pass

    def __array__(self, dtype=None, copy=None) -> np.ndarray:
        """Return the data as a numpy array.

        This is the numpy array interface.

        Returns
        -------
        values : numpy array
        """
        if copy and (dtype is None or dtype == np.dtype("object")):
            return self._data.copy()
        return self._data

    def _binop(self, other, op):
        pass

    def __eq__(self, other):
        return self._binop(other, operator.eq)

    # https://github.com/python/typeshed/issues/2148#issuecomment-520783318
    # Incompatible types in assignment (expression has type "None", base class
    # "object" defined the type as "Callable[[object], int]")
    # (Explicitly mirrored from pandas to declare non hashable)
    __hash__: ClassVar[None]  # type: ignore[assignment]

    def __ne__(self, other):
        return self._binop(other, operator.ne)

    def __contains__(self, item) -> bool:
        """Return for `item in self`."""
        if isna(item):
            if (
                item is self.dtype.na_value
                or isinstance(item, self.dtype.type)
                or item is None
            ):
                return self.isna().any()
            else:
                return False
        return (self == item).any()


def _get_common_crs(arr_seq) -> CRS:
    # mask out all None arrays with no crs (most likely auto generated by pandas
    # from concat with missing column)
    pass


def transform(data, func) -> np.ndarray:
    pass
