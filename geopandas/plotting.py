from __future__ import annotations

import warnings
from collections.abc import Collection, Iterable, Sequence
from typing import TYPE_CHECKING, Any, Literal

import numpy as np
import pandas as pd
from pandas import CategoricalDtype
from pandas.core.dtypes.cast import coerce_indexer_dtype
from pandas.plotting import PlotAccessor

import shapely

import geopandas

from ._decorator import doc

if TYPE_CHECKING:
    from matplotlib.axes import Axes
    from matplotlib.collections import (
        LineCollection,
        PatchCollection,
        PathCollection,
    )
    from matplotlib.colors import Colormap
    from matplotlib.markers import MarkerStyle
    from matplotlib.patches import PathPatch
    from matplotlib.path import Path


def _set_aspect(
    aspect: float | Literal["auto", "equal", None],
    s: geopandas.GeoSeries | geopandas.GeoDataFrame,
    ax: Axes,
) -> None:
    """Set the aspect ratio of the axis.

    - If `aspect` is "auto" and the CRS is geographic, the aspect ratio is adjusted to
      account for latitude distortion, using a formula ported from the R package 'sp'.
    - If the CRS is not geographic, the aspect is set to "equal".
    - If `aspect` is not None or "auto", its value is passed directly to
      `ax.set_aspect`.

    Parameters
    ----------
    aspect : str or float or None
        The aspect ratio to set. If "auto", the aspect is determined based on the
        geometry's CRS. If a float or other valid matplotlib aspect value, it is passed
        directly to `ax.set_aspect`.
    s : GeoSeries or GeoDataFrame
        The spatial data whose CRS and bounds are used to determine the aspect ratio if
        `aspect` is "auto".
    ax : matplotlib.axes.Axes
        The axes on which to set the aspect ratio.
    """
    pass


def _sanitize_geoms(
    geoms: geopandas.GeoSeries,
) -> tuple[geopandas.GeoSeries, np.ndarray]:
    """Return sanitized geometry with the indices of original geometry.

    1. Normalize all geometry to ensure holes are correctly plotted.
    2. Explode GeometryCollections to individual components. This generates an
       index where values are repeated for all components in the same
       collection.
    3. Filter out missing and empty geometry. The resulting index does not contain
       their IDs.

    Series like geoms and index, except that any GeometryCollections
    are split into their components and indices are repeated for all component
    in the same collection. At the same time, empty or missing geometries are
    filtered out. The index then maintains 1:1 matching of geometry to value.

    Returns
    -------
    components : list of geometry

    component_index : index array
        indices are repeated for all components in the same collection
    """
    pass


def _expand_kwargs(kwargs: dict, multiindex: np.ndarray) -> None:
    """
    Most arguments to the plot functions must be a (single) value, or a sequence
    of values. This function checks each key-value pair in 'kwargs' and expands
    it (in place) to the correct length/formats with help of 'multiindex', unless
    the value appears to already be a valid (single) value for the key.
    """
    pass


def _subset_kwds(kwds: dict, index: np.ndarray) -> dict:
    """Subsets list-like keyword arguments based on a given index array.

    Parameters
    ----------
    kwds : dict
        Dictionary of keyword arguments to be subsetted.
    index : np.ndarray
        Array of bools used to subset list-like values in `kwds`.

    Returns
    -------
    dict
        Dictionary with values subsetted according to `index` where applicable.
    """
    pass


def _plot_empty_collection(ax, majority_geom_type, color, label, **group_style_kwds):
    """Plot empty collections using correct handle and label."""
    pass


def _PolygonPatch(polygon: shapely.Geometry, **kwargs) -> PathPatch:
    """Construct a matplotlib patch from a (Multi)Polygon geometry.

    The `kwargs` are those supported by the matplotlib.patches.PathPatch class
    constructor. Returns an instance of matplotlib.patches.PathPatch.

    To ensure proper rendering on the matplotlib side, winding order of individual
    rings needs to be normalized as the order is what matplotlib uses to determine
    if a Path represents a patch or a hole.

    Example (using Shapely Point and a matplotlib axes)::

        b = shapely.geometry.Point(0, 0).buffer(1.0)
        patch = _PolygonPatch(b, fc='blue', ec='blue', alpha=0.5)
        ax.add_patch(patch)

    GeoPandas originally relied on the descartes package by Sean Gillies
    (BSD license, https://pypi.org/project/descartes) for PolygonPatch, but
    this dependency was removed in favor of the below matplotlib code.
    """
    pass


def _plot_polygon_collection(
    ax: Axes,
    geoms: geopandas.GeoSeries,
    values: np.ndarray | None = None,
    cmap: str | Colormap | None = None,
    vmin: float | int | None = None,
    vmax: float | int | None = None,
    autolim: bool = True,
    **kwargs,
) -> PatchCollection:
    """Plot a collection of Polygon and MultiPolygon geometries to `ax`.

    Note that all style keywords, like ``color`` that can be set as an array in
    matplotlib shall be passed directly via kwargs.

    No need to explode geometries to single-parts as _PolygonPatch supports
    MultiPolygons,

    Parameters
    ----------
    ax : matplotlib.axes.Axes
        Axes on which to add the collection
    geoms : GeoSeries
        GeoSeries of (Multi)Polygons
    values : np.ndarray, optional
        Values will be mapped to colors using vmin/vmax/norm/cmap. They should
        have 1:1 correspondence with the geometries (not their components).
        Otherwise follows `color` / `facecolor` kwargs, by default None
    cmap : str or Colormap, optional
        The colormap recognized by matplotlib, by default None
    vmin : float, optional
        Minimum value of cmap, by default None
    vmax : float, optional
        Maximum value of cmap, by default None
    autolim : bool, optional
        Update axes data limits to contain the new geometries, by default True

    Returns
    -------
    _GeoPandasPolyCollection
        matplotlib.collections.Collection that was plotted
    """
    pass


def _plot_linestring_collection(
    ax: Axes,
    geoms: geopandas.GeoSeries,
    values: np.ndarray | None = None,
    color: str | Sequence | None = None,
    cmap: str | Colormap | None = None,
    vmin: float | int | None = None,
    vmax: float | int | None = None,
    autolim: bool = True,
    **kwargs,
) -> LineCollection:
    """Plot a collection of LineString and MultiLineString geometries to `ax`.

    Parameters
    ----------
    ax : matplotlib.axes.Axes
        Axes on which to add the collection
    geoms : GeoSeries
        GeoSeries of (Multi)Polygons
    values : np.ndarray, optional
        Values will be mapped to colors using vmin/vmax/norm/cmap. They should
        have 1:1 correspondence with the geometries (not their components).
        Otherwise follows `color` / `facecolor` kwargs, by default None
    color : single color or sequence of `N` colors
        Color definition understood by matplotlib. Cannot be used together with
        `values`.
    cmap : str or Colormap, optional
        The colormap recognized by matplotlib, by default None
    vmin : float, optional
        Minimum value of cmap, by default None
    vmax : float, optional
        Maximum value of cmap, by default None
    autolim : bool, optional
        Update axes data limits to contain the new geometries, by default True

    Returns
    -------
    LineCollection
        matplotlib.collections.Collection that was plotted
    """
    pass


def _plot_point_collection(
    ax: Axes,
    geoms: geopandas.GeoSeries,
    values: np.ndarray | None = None,
    color: str | Sequence | None = None,
    cmap: str | Colormap | None = None,
    vmin: float | int | None = None,
    vmax: float | int | None = None,
    marker: str | MarkerStyle | Path = "o",
    markersize: float | Sequence[float] | None = None,
    **kwargs,
) -> PathCollection:
    """Plot a collection of Point and MultiPoint geometries to `ax`.

    Parameters
    ----------
    ax : matplotlib.axes.Axes
        Axes on which to add the collection
    geoms : GeoSeries
        GeoSeries of (Multi)Polygons
    values : np.ndarray, optional
        Values will be mapped to colors using vmin/vmax/norm/cmap. They should
        have 1:1 correspondence with the geometries (not their components).
        Otherwise follows `color` / `facecolor` kwargs, by default None
    color : single color or sequence of `N` colors
        Color definition understood by matplotlib. Cannot be used together with
        `values`.
    cmap : str or Colormap, optional
        The colormap recognized by matplotlib, by default None
    vmin : float, optional
        Minimum value of cmap, by default None
    vmax : float, optional
        Maximum value of cmap, by default None
    marker : str, MarkerStyle, Path
        Style of the marker to be used.
    markersize : scalar or array-like, optional
        Size of the markers. Note that under the hood ``scatter`` is
        used, so the specified value will be proportional to the
        area of the marker (size in points^2).

    Returns
    -------
    collection : matplotlib.collections.Collection that was plotted
    """
    pass


def plot_series(
    s: geopandas.GeoSeries,
    cmap: str | Colormap | None = None,
    color: str | Sequence | None = None,
    ax: Axes | None = None,
    figsize: tuple[float, float] | None = None,
    aspect: float | Literal["auto", "equal", None] = "auto",
    autolim: bool = True,
    **style_kwds,
) -> Axes:
    """
    Plot a GeoSeries.

    Generate a plot of a GeoSeries geometry with matplotlib.

    Parameters
    ----------
    s : Series
        The GeoSeries to be plotted. Currently Polygon,
        MultiPolygon, LineString, MultiLineString, Point and MultiPoint
        geometries can be plotted.
    cmap : str (default None)
        The name of a colormap recognized by matplotlib. Any
        colormap will work, but categorical colormaps are
        generally recommended. Examples of useful discrete
        colormaps include:

            tab10, tab20, Accent, Dark2, Paired, Pastel1, Set1, Set2

    color : str, np.array, pd.Series, List (default None)
        If specified, all objects will be colored uniformly.
    ax : matplotlib.pyplot.Artist (default None)
        axes on which to draw the plot
    figsize : pair of floats (default None)
        Size of the resulting matplotlib.figure.Figure. If the argument
        ax is given explicitly, figsize is ignored.
    aspect : 'auto', 'equal', None or float (default 'auto')
        Set aspect of axis. If 'auto', the default aspect for map plots is 'equal'; if
        however data are not projected (coordinates are long/lat), the aspect is by
        default set to 1/cos(s_y * pi/180) with s_y the y coordinate of the middle of
        the GeoSeries (the mean of the y range of bounding box) so that a long/lat
        square appears square in the middle of the plot. This implies an
        Equirectangular projection. If None, the aspect of `ax` won't be changed. It can
        also be set manually (float) as the ratio of y-unit to x-unit.
    autolim : bool (default True)
        Update axes data limits to contain the new geometries.
    **style_kwds : dict
        Color options to be passed on to the actual plot function, such
        as ``edgecolor``, ``facecolor``, ``linewidth``, ``markersize``,
        ``alpha``.

    Returns
    -------
    ax : matplotlib axes instance
    """
    pass


def plot_dataframe(
    df: geopandas.GeoDataFrame,
    column: str | np.ndarray | pd.Series | pd.Index | None = None,
    cmap: str | Colormap | dict | None = None,
    color: str | Sequence | None = None,
    ax: Axes | None = None,
    cax: Axes | None = None,
    categorical: bool = False,
    legend: bool = False,
    scheme: str | None = None,
    k: int = 5,
    vmin: float | None = None,
    vmax: float | None = None,
    markersize: str | float | Sequence | dict | None = None,
    figsize: tuple[float, float] | None = None,
    legend_kwds: dict | None = None,
    categories: Sequence | None = None,
    classification_kwds: dict | None = None,
    missing_kwds: dict | None = None,
    aspect: float | Literal["auto", "equal", None] = "auto",
    autolim: bool = True,
    **style_kwds,
) -> Axes:
    """
    Plot a GeoDataFrame.

    Generate a plot of a GeoDataFrame with matplotlib. If a column is specified, the
    plot coloring will be based on values in that column.

    Parameters
    ----------
    column : ``str``, ``np.array``, ``pd.Series``, ``pd.Index`` (default ``None``)
        The name of the GeoDataFrame column, ``np.array``, ``pd.Series``, or
        ``pd.Index`` to be plotted. If ``np.array``, ``pd.Series``, or ``pd.Index`` are
        used then it must have same length as GeoDataFrame. Values are used to color the
        plot. Ignored if ``color`` is also set.
    kind: str
        The kind of plots to produce. The default is to create a map (``"geo"``). Other
        supported kinds of plots from pandas:

        - ``'line'`` : line plot
        - ``'bar'`` : vertical bar plot
        - ``'barh'`` : horizontal bar plot
        - ``'hist'`` : histogram
        - ``'box'`` : BoxPlot
        - ``'kde'`` : Kernel Density Estimation plot
        - ``'density'`` : same as ``'kde'``
        - ``'area'`` : area plot
        - ``'pie'`` : pie plot
        - ``'scatter'`` : scatter plot
        - ``'hexbin'`` : hexbin plot.
    cmap : ``str`` | ``Colormap`` | ``dict`` (default ``None``)
        The name of a colormap recognized by matplotlib, a
        :class:`matplotlib.colors.Colormap` or a dictionary of ``value: color`` mapping
        for categorical plots.
    color : ``str``, ``np.array``, ``pd.Series`` (default ``None``)
        Color of the geometry. If specified as scalar matplotlib understands as a color
        (``str``, ``tuple`` or RGBA etc.), all objects will be colored uniformly. If
        specifies as array-like of the same length as GeoDataFrame, individual colors
        will be mapped to respective geometries.
    ax : ``matplotlib.axes.Axes`` (default ``None``)
        :class:`matplotlib.axes.Axes` axes on which to draw the plot
    cax : ``matplotlib.axes.Axes`` (default ``None``)
        :class:`matplotlib.axes.Axes` on which to draw the legend in case of a colorbar.
    categorical : ``bool`` (default ``False``)
        Determine whether values of ``column`` shall be treated as a categorical
        variable or as a continuous one. For non-numerical columns, this will be set to
        ``True`` automatically.
    legend : ``bool`` (default ``False``)
        Plot a legend. Ignored if no ``column`` is given, or if ``color`` is given. This
        can be a :class:`matplotlib.legend.Legend` in case of categorical variables or
        those with set ``scheme`` and a categorical legend, or a
        :class`:matplotlib.colorbar.Colorbar` in case of continuous variables or those
        with set ``scheme`` and a colorbar legend.
    scheme : str (default None)
        Name of a choropleth classification scheme (requires ``mapclassify``). A
        :class:`mapclassify.classifiers.MapClassifier` object will be used under the
        hood. Supported are all schemes provided by ``mapclassify`` (e.g. ``'BoxPlot'``,
        ``'EqualInterval'``, ``'FisherJenks'``, ``'FisherJenksSampled'``,
        ``'HeadTailBreaks'``, ``'JenksCaspall'``, ``'JenksCaspallForced'``,
        ``'JenksCaspallSampled'``, ``'MaxP'``, ``'MaximumBreaks'``, ``'NaturalBreaks'``,
        ``'Quantiles'``, ``'Percentiles'``, ``'StdMean'``, ``'UserDefined'``). Arguments
        can be passed in ``classification_kwds``.

        This requires continuous variable and can result in a categorical plot where
        each classification bin is mapped to a category (default behavior) or in a
        continuous plot where bins are used to define
        :class:`matplotlib.colors.BoundaryNorm`. The latter can be enabled by specifying
        ``colorbar=True`` within ``legend_kwds`` and yields colorbar legend.
    k : ``int`` (default ``5``)
        Number of classes (ignored if ``scheme`` is ``None``)
    vmin : ``None`` or ``float`` (default ``None``)
        Minimum value of ``cmap`` or ``scheme``. If ``None``, the minimum data value in
        the column to be plotted is used.
    vmax : ``None`` or ``float`` (default ``None``)
        Maximum value of ``cmap`` or ``scheme``. If ``None``, the maximum data value in
        the column to be plotted is used.
    markersize : ``str`` or ``float`` or ``Sequence`` (default None)
        Only applies to point geometries within a GeoDataFrame. If a ``str``, will use
        the values in the column of the GeoDataFrame specified by ``markersize`` to set
        the size of markers. Otherwise can be a value to apply to all points, or a
        sequence of the same length as the number of points.
    figsize : ``tuple`` of integers (default None)
        Size of the resulting :class:`matplotlib.figure.Figure`. If the argument ``ax``
        is given explicitly, ``figsize`` is ignored.
    legend_kwds : dict (default None)
        Keyword arguments to pass to :func:`matplotlib.pyplot.legend` (e.g. ``labels``,
        or ``frameon``) or :func:`matplotlib.pyplot.colorbar` (e.g. ``orientation``).
        Additional accepted keywords when ``scheme`` is specified:

        ``fmt`` : string
            A formatting specification for the bin edges of the classes in the legend.
            For example, to have no decimals: ``{"fmt": "{:.0f}"}``.
        ``interval`` : boolean (default False)
            An option to control brackets from mapclassify legend. If True, open/closed
            interval brackets are shown in the legend.
        ``colorbar`` : boolean (default False)
            An option to control whether the legend should be treated as categorical or
            as a colorbar. When set to True, ``fmt`` and ``interval`` shall not be used.

    categories : ``list-like``
        Ordered list-like object of categories to be used for categorical plot.
    classification_kwds : ``dict`` (default ``None``)
        Keyword arguments to pass to ``mapclassify`` when ``scheme`` is set.
    missing_kwds : ``dict`` (default None)
        Keyword arguments specifying style options (e.g. color, hatch, linewidth) to be
        passed on to geometries with missing values in addition to or overwriting other
        ``style_kwds``. If ``None``, geometries with missing values are not plotted.
    aspect : `'auto'`, `'equal'`, ``None`` or ``float`` (default ``'auto'``)
        Set aspect of axis. If ``'auto'``, the default aspect for map plots is
        ``'equal'``; if however data are not projected (coordinates are long/lat), the
        aspect is by default set to ``1/cos(df_y * pi/180)`` with ``df_y`` the y
        coordinate of the middle of the GeoDataFrame (the mean of the y range of
        bounding box) so that a long/lat square appears square in the middle of the
        plot. This implies an Equirectangular projection. If ``None``, the aspect of
        ``ax`` won't be changed. It can also be set manually (float) as the ratio of
        y-unit to x-unit.
    autolim : ``bool`` (default ``True``)
        Update axes data limits to contain the new geometries.
    **style_kwds : dict
        Style options to be passed on to the actual plot function, such as
        ``edgecolor``, ``facecolor``, ``linewidth``, ``markersize``, ``alpha``. These
        can be scalar, which are uniformly mapped to all geometries, array-likes of the
        same length as GeoDataFrame, which are mapped to their respective geometries, or
        dictionaries mapping styles to values when dealing with categorical plots.

    Returns
    -------
    ax : matplotlib axes instance

    Examples
    --------
    >>> import geodatasets
    >>> df = geopandas.read_file(geodatasets.get_path("nybb"))
    >>> df.head()  # doctest: +SKIP
       BoroCode  ...                                           geometry
    0         5  ...  MULTIPOLYGON (((970217.022 145643.332, 970227....
    1         4  ...  MULTIPOLYGON (((1029606.077 156073.814, 102957...
    2         3  ...  MULTIPOLYGON (((1021176.479 151374.797, 102100...
    3         1  ...  MULTIPOLYGON (((981219.056 188655.316, 980940....
    4         2  ...  MULTIPOLYGON (((1012821.806 229228.265, 101278...

    >>> df.plot("BoroName", cmap="Set1")  # doctest: +SKIP

    See the User Guide page :doc:`../../user_guide/mapping` for details.
    """
    pass


def _check_invalid_categories(categories: Collection[Any], values) -> pd.Categorical:
    """
    Pandas 4 compat https://github.com/pandas-dev/pandas/pull/62142
    Could potentially be replaced with a try/except on the above once the warning
    becomes an exception. This logic is derived from
    pandas/core/arrays/categorical.py::_get_codes_for_values.
    """
    pass


def _set_axis_labels(ax, crs):
    """Set labels for Axes based on CRS."""
    pass


@doc(plot_dataframe)
class GeoplotAccessor(PlotAccessor):
    _pandas_kinds = PlotAccessor._all_kinds

    def __call__(self, *args, **kwargs):
        data = self._parent.copy()
        kind = kwargs.pop("kind", "geo")
        if kind == "geo":
            return plot_dataframe(data, *args, **kwargs)
        if kind in self._pandas_kinds:
            # Access pandas plots
            return PlotAccessor(data)(kind=kind, **kwargs)
        else:
            # raise error
            raise ValueError(f"{kind} is not a valid plot kind")

    def geo(self, *args, **kwargs):
        pass
