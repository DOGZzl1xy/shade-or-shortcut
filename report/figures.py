"""Figures for the final report (report/figures/*.pdf and *.png).

Every figure is drawn at its printed size (6.5 in wide, the text width) with one font and one font size, no title
inside the figure, and, on maps, a north arrow and a scale bar. Captions live in report/report.md.

Inputs: the committed result tables (reports/tables), the website exports (site/app/data) and, for the study-area
and surface maps, the 1 m surfaces, parcels and GTFS feed of a full data folder (data/ after phases 1 to 6, or
another folder given as COOLPATH_DATA).

    uv run --with pmtiles --with mapbox-vector-tile python report/figures.py            # all figures
    uv run --with pmtiles --with mapbox-vector-tile python report/figures.py 5 8        # some figures

The report itself is rendered with Quarto (Typst): cd report && quarto render report.md --to typst
"""

import gzip
import json
import math
import os
import sys
from pathlib import Path

import geopandas as gpd
import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.collections import LineCollection
from matplotlib.colors import LinearSegmentedColormap, ListedColormap
from matplotlib.patches import FancyBboxPatch, Patch, Rectangle
from matplotlib.lines import Line2D
from pyproj import Transformer

from coolpath import ROOT, load_config

DATA = Path(os.environ.get("COOLPATH_DATA", ROOT / "data"))      # the data folder written by the pipeline
TABLES, APP = ROOT / "reports" / "tables", ROOT / "site" / "app" / "data"
OUT, CACHE = ROOT / "report" / "figures", ROOT / "data" / "interim" / "report"
CFG = load_config()
CRS = CFG["project"]["crs"]
TO_XY = Transformer.from_crs(4326, CRS, always_xy=True)
W = 6.5                                  # text width, inches
FONT, SIZE = "Arial", 9                  # the one font and size used in every figure

C = {"sun": "#D9771E", "tree": "#3A9A5B", "bldg": "#3D6FC4", "indoor": "#8A5CC2", "cool": "#1B9AAA",
     "grey": "#8C8C8C", "light": "#D9D9D9", "ink": "#222222", "bound": "#555555"}
CLUSTER = ["#D55E00", "#0072B2", "#999999"]          # Okabe-Ito vermilion, blue, grey
HEAT = LinearSegmentedColormap.from_list("heat", ["#FFF5D6", "#FDD38A", "#F59A45", "#D9532B", "#8F1D21"])
SHADE = LinearSegmentedColormap.from_list("shade", ["#F6C453", "#B9B98C", "#6F8FB5", "#1F3B73"])


def setup():
    mpl.rcParams.update({
        "font.family": FONT, "font.size": SIZE, "axes.titlesize": SIZE, "axes.labelsize": SIZE,
        "xtick.labelsize": SIZE, "ytick.labelsize": SIZE, "legend.fontsize": SIZE, "figure.titlesize": SIZE,
        "legend.title_fontsize": SIZE, "axes.edgecolor": C["ink"], "axes.labelcolor": C["ink"], "text.color": C["ink"],
        "xtick.color": C["ink"], "ytick.color": C["ink"], "axes.linewidth": 0.6, "xtick.major.width": 0.6,
        "ytick.major.width": 0.6, "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False,
        "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white", "pdf.fonttype": 42,
        "axes.grid": True, "grid.color": "#E6E6E6", "grid.linewidth": 0.5, "axes.axisbelow": True,
        "lines.linewidth": 1.4, "mathtext.fontset": "custom", "mathtext.rm": FONT, "mathtext.it": f"{FONT}:italic",
    })


def table(name):
    p = TABLES / name
    return json.loads(p.read_text()) if p.suffix == ".json" else pd.read_csv(p)


def save(fig, n):
    OUT.mkdir(parents=True, exist_ok=True)
    for ext in ("pdf", "png"):
        fig.savefig(OUT / f"fig{n}.{ext}", dpi=300)
    plt.close(fig)
    print(f"fig{n}: {fig.get_figwidth():.2f} x {fig.get_figheight():.2f} in")


def label(ax, s, x=None, y=None):
    """Panel label "(a)" above the top-left corner of the axes (x, y in axes fraction for maps without axes)."""
    s = f"({s})"
    if x is None:
        ax.annotate(s, xy=(0, 1), xycoords="axes fraction", xytext=(-14, 7), textcoords="offset points",
                    fontweight="bold", ha="left", va="bottom")
    else:
        ax.text(x, y, s, transform=ax.transAxes, fontweight="bold", ha="left", va="top")


# ---------------------------------------------------------------- map furniture

def map_axes(ax, frame=True):
    ax.set_aspect("equal")
    ax.set_xticks([]), ax.set_yticks([])
    ax.set_xlabel(""), ax.set_ylabel("")
    ax.grid(False)
    for s in ax.spines.values():
        s.set_visible(frame)
        s.set_linewidth(0.5), s.set_color(C["grey"])


def north_arrow(ax, x=0.93, y=0.93):
    """Arrow of fixed printed length (18 pt) pointing to grid north, with a white halo so it reads on any map."""
    import matplotlib.patheffects as pe
    halo = [pe.withStroke(linewidth=3, foreground="white")]
    a = ax.annotate("", xy=(x, y), xycoords="axes fraction", xytext=(0, -18), textcoords="offset points",
                    arrowprops=dict(arrowstyle="-|>", color=C["ink"], lw=1.0, mutation_scale=9), zorder=30)
    a.arrow_patch.set_path_effects(halo)
    ax.annotate("N", xy=(x, y), xycoords="axes fraction", xytext=(0, 2), textcoords="offset points",
                ha="center", va="bottom", zorder=30, path_effects=halo)


def scale_bar(ax, length_m, x=0.05, y=0.05, unit="km"):
    """Alternating black and white bar of length_m in data units (metres) with 0, half and full labels."""
    x0, x1 = ax.get_xlim()
    y0, y1 = ax.get_ylim()
    bx, by, bh = x0 + x * (x1 - x0), y0 + y * (y1 - y0), 0.012 * (y1 - y0)
    for i in range(4):
        ax.add_patch(Rectangle((bx + i * length_m / 4, by), length_m / 4, bh, facecolor=C["ink"] if i % 2 == 0 else "white",
                               edgecolor=C["ink"], lw=0.5, zorder=20))
    f = 1000 if unit == "km" else 1
    marks = (0, length_m / 2, length_m) if length_m / (x1 - x0) >= 0.2 else (0, length_m)   # short bars: ends only
    for v in marks:
        t = f"{v / f:g}" + (f" {unit}" if v == length_m else "")
        ax.text(bx + v, by + 1.8 * bh, t, ha="center", va="bottom", zorder=20,
                bbox=dict(fc="white", ec="none", alpha=0.75, pad=0.6))


def lonlat_xy(lon, lat):
    return TO_XY.transform(np.asarray(lon), np.asarray(lat))


def city_boundary():
    return gpd.read_parquet(DATA / "raw" / "boundaries" / "philadelphia_county.parquet").to_crs(CRS)


# ---------------------------------------------------------------- figure 1: study area

def fig1():
    from coolpath.transit import home_stops
    cfg = load_config()
    cfg["paths"] = {**cfg["paths"], "raw": DATA / "raw", "processed": DATA / "processed"}
    stops = home_stops(cfg)
    b = city_boundary()
    cov = pd.read_parquet(DATA / "processed" / "trips_city_parcels.parquet", columns=["x", "y"]).sample(60000, random_state=1)
    unc = pd.read_parquet(DATA / "processed" / "trips_city_uncovered.parquet", columns=["x", "y"])
    fig, ax = plt.subplots(figsize=(W, 6.1), layout="constrained")
    b.plot(ax=ax, facecolor="#F4F4F4", edgecolor=C["bound"], lw=0.6)
    ax.scatter(cov.x, cov.y, s=0.15, c="#BDBDBD", lw=0, rasterized=True)
    ax.scatter(unc.x, unc.y, s=0.15, c="#C0392B", lw=0, rasterized=True)
    bus = stops[stops["mode"] == "bus"]
    ax.scatter(bus.geometry.x, bus.geometry.y, s=1.6, c="#4A4A4A", lw=0)
    lines = {"Regional Rail": ("#2E8B57", "o"), "MFL": ("#1F77B4", "s"), "BSL": ("#E67E22", "D"), "trolley tunnel": ("#7B3FA0", "^")}
    for k, (col, mk) in lines.items():
        g = stops[stops.kind == k].drop_duplicates("station")
        ax.scatter(g.geometry.x, g.geometry.y, s=14, c=col, marker=mk, edgecolor="white", lw=0.4, zorder=5)
    map_axes(ax, frame=False)
    north_arrow(ax, 0.95, 0.95)
    scale_bar(ax, 10000, 0.62, 0.05)
    hd = [Line2D([], [], ls="", marker="o", ms=4, mfc="#BDBDBD", mec="none", label="Home within 1.2 km of a frequent stop"),
          Line2D([], [], ls="", marker="o", ms=4, mfc="#C0392B", mec="none", label="Home without a frequent stop within 1.2 km"),
          Line2D([], [], ls="", marker="o", ms=2.5, mfc="#4A4A4A", mec="none", label="Frequent bus or trolley stop")]
    names = {"Regional Rail": "Regional Rail station", "MFL": "L line station", "BSL": "B line station",
             "trolley tunnel": "Trolley tunnel station"}
    hd += [Line2D([], [], ls="", marker=mk, ms=5, mfc=col, mec="white", label=names[k]) for k, (col, mk) in lines.items()]
    ax.legend(handles=hd, loc="lower right", bbox_to_anchor=(1.0, 0.12))
    save(fig, 1)


# ---------------------------------------------------------------- figure 2: workflow

def fig2():
    fig, ax = plt.subplots(figsize=(W, 2.7))
    ax.set_xlim(0, 100), ax.set_ylim(0, 40)
    ax.axis("off")
    fig.subplots_adjust(0, 0, 1, 1)

    def box(x, y, w, h, text, fc="white"):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=1.0", fc=fc, ec=C["ink"], lw=0.7))
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", linespacing=1.3)

    def arrow(x0, y0, x1, y1):
        ax.annotate("", xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle="-|>", lw=0.7, color=C["ink"],
                                                                       mutation_scale=8, shrinkA=0, shrinkB=0))

    bw, gap = 17.6, 3.0
    xs = [i * (bw + gap) for i in range(5)]
    steps = ["1 m surface\nmodel of ground,\nbuildings and trees", "Sun, tree shade\nor building shade\nand UTCI\nevery 2 m",
             "Hourly meters\nin sun and shade\nand mean UTCI\nper sidewalk edge", "Shortest, shadiest\nand coolest\nroute per walk",
             "Metrics by stop\ntype, walk length,\ngrid cell, station\nand indoor access"]
    inputs = ["Airborne LiDAR\nBuilding footprints\nLand cover", "Sun positions\nERA5 weather\nSOLWEIG",
              "DVRPC sidewalks\nOpenStreetMap\nfootways", "SEPTA GTFS\nResidential parcels", "Indoor passages\nin University City"]
    for i, (x, s, t) in enumerate(zip(xs, steps, inputs)):
        box(x, 1, bw, 17, s)
        box(x, 25, bw, 13, t, fc="#F2F2F2")
        arrow(x + bw / 2, 25, x + bw / 2, 18)
        if i < 4:
            arrow(x + bw, 9.5, x + bw + gap, 9.5)
    save(fig, 2)


# ---------------------------------------------------------------- figure 3: surface model

def fig3():
    import rasterio
    from rasterio.windows import from_bounds
    c = CFG["demo_area"]
    cx, cy = lonlat_xy(c["center"]["lon"], c["center"]["lat"])
    h = c["half_size_m"]
    bounds = (cx - h, cy - h, cx + h, cy + h)
    arr = {}
    for n in ("surface_building", "surface_tree", "building_source"):
        with rasterio.open(DATA / "processed" / f"{n}.tif") as f:
            win = from_bounds(*bounds, f.transform)
            a = f.read(1, window=win, boundless=True, fill_value=0).astype(np.float32)
            arr[n] = a / 10 if n != "building_source" else a           # heights stored in decimetres
    ext = (bounds[0], bounds[2], bounds[1], bounds[3])
    fig, axes = plt.subplots(1, 2, figsize=(W, 3.55), layout="constrained")
    hb, src, ht = arr["surface_building"], arr["building_source"], arr["surface_tree"]
    bcm = LinearSegmentedColormap.from_list("b", ["#C9D6EA", "#7E9CCB", "#3D6FC4", "#1C2F5E"])
    tcm = LinearSegmentedColormap.from_list("t", ["#CFE8C9", "#7CC08A", "#3A9A5B", "#16502B"])
    a0, a1 = axes
    a0.imshow(np.where((hb > 0) & (src != 3), hb, np.nan), cmap=bcm, vmin=0, vmax=60, extent=ext, interpolation="nearest")
    a0.imshow(np.where(src == 3, 1, np.nan), cmap=ListedColormap(["#E3A23B"]), extent=ext, interpolation="nearest")
    a1.imshow(np.where(hb > 0, 1, np.nan), cmap=ListedColormap(["#E3E3E3"]), extent=ext, interpolation="nearest")
    im1 = a1.imshow(np.where(ht > 0, ht, np.nan), cmap=tcm, vmin=0, vmax=30, extent=ext, interpolation="nearest")
    for ax, s in zip(axes, "ab"):
        map_axes(ax)
        label(ax, s)
    a0.legend(handles=[Patch(fc="#E3A23B", label="Bridge or other structure")], loc="lower right", frameon=True,
              facecolor="white", edgecolor="none", framealpha=0.9)
    sm = mpl.cm.ScalarMappable(norm=mpl.colors.Normalize(0, 60), cmap=bcm)
    cb0 = fig.colorbar(sm, ax=a0, orientation="horizontal", fraction=0.05, pad=0.02, extend="max")
    cb0.set_label("Building height (m)")
    cb1 = fig.colorbar(im1, ax=a1, orientation="horizontal", fraction=0.05, pad=0.02, extend="max")
    cb1.set_label("Tree height (m)")
    for cb in (cb0, cb1):
        cb.outline.set_linewidth(0.5)
    north_arrow(a1, 0.92, 0.92)
    scale_bar(a1, 500, 0.05, 0.05, unit="m")
    save(fig, 3)


# ---------------------------------------------------------------- figure 4: theta

def theta(x):
    t = CFG["routing"]["theta_curve"]
    return t["a"] / (1 + np.exp(-t["k"] * (np.asarray(x) - t["x0"]))) + t["b"]


def fig4():
    x = np.linspace(0, 1500, 301)
    fig, ax = plt.subplots(figsize=(W, 2.3), layout="constrained")
    ax.plot(x, theta(x), color=C["cool"], lw=1.8)
    for d in (300, 800, 1200):
        ax.scatter([d], [theta(d)], s=14, color=C["ink"], zorder=3)
        ax.annotate(f"{theta(d):.2f}", (d, theta(d)), xytext=(5, -11), textcoords="offset points")
    ax.set(xlabel="Distance already walked (m)", ylabel="Shade weight θ", xlim=(0, 1500), ylim=(0, 0.65))
    save(fig, 4)


# ---------------------------------------------------------------- figure 5: city shade and UTCI

def city_edges():
    """Edge pieces of city_shade.pmtiles at zoom 16 in the project CRS, with shade share and UTCI at 15:00 on both days."""
    p = CACHE / "city_edges_15h.npz"
    if p.exists():
        return dict(np.load(p, allow_pickle=True))
    import mapbox_vector_tile
    from pmtiles.reader import MmapSource, Reader, all_tiles
    segs, s7, u7, s19, u19 = [], [], [], [], []
    with open(APP / "city_shade.pmtiles", "rb") as f:
        for (z, x, y), data in all_tiles(Reader(MmapSource(f)).get_bytes):
            if z != 16:
                continue
            t = mapbox_vector_tile.decode(gzip.decompress(data) if data[:2] == b"\x1f\x8b" else data)["sidewalks"]
            ex, n = t["extent"], 2 ** z
            for fe in t["features"]:
                g, pr = fe["geometry"], fe["properties"]
                parts = [g["coordinates"]] if g["type"] == "LineString" else g["coordinates"]
                for c in parts:
                    c = np.asarray(c, float)
                    lon = (x + c[:, 0] / ex) / n * 360 - 180
                    ty = y + 1 - c[:, 1] / ex
                    lat = np.degrees(np.arctan(np.sinh(np.pi * (1 - 2 * ty / n))))
                    segs.append(np.column_stack(lonlat_xy(lon, lat)).astype(np.float32))
                    s7.append(pr["s7"]), u7.append(pr["u7"] / 10), s19.append(pr["s19"]), u19.append(pr["u19"] / 10)
    CACHE.mkdir(parents=True, exist_ok=True)
    out = {"segs": np.array(segs, dtype=object), "s7": np.array(s7), "u7": np.array(u7), "s19": np.array(s19),
           "u19": np.array(u19)}
    np.savez(p, **out)
    return out


def fig5():
    e = city_edges()
    b = city_boundary()
    fig, axes = plt.subplots(1, 2, figsize=(W, 4.0), layout="constrained")
    ok = e["u7"] > 0
    specs = [(e["s7"], SHADE, (0, 100), "Share of sidewalk in shade (%)", np.ones_like(ok)),
             (e["u7"], HEAT, (38, 47), "Mean UTCI (°C)", ok)]
    for ax, (v, cmap, (lo, hi), lab, m), s in zip(axes, specs, "ab"):
        b.plot(ax=ax, facecolor="none", edgecolor=C["bound"], lw=0.5)
        order = np.argsort(v[m]) if s == "a" else np.argsort(v[m])
        lc = LineCollection(list(e["segs"][m][order]), array=v[m][order], cmap=cmap, norm=mpl.colors.Normalize(lo, hi),
                            lw=0.18, rasterized=True)
        ax.add_collection(lc)
        map_axes(ax, frame=False)
        label(ax, s, 0.02, 0.97)
        cb = fig.colorbar(lc, ax=ax, orientation="horizontal", fraction=0.04, pad=0.01, shrink=0.8,
                          extend="neither" if s == "a" else "both")
        cb.set_label(lab)
        cb.outline.set_linewidth(0.5)
    north_arrow(axes[1], 0.92, 0.95)
    scale_bar(axes[1], 10000, 0.55, 0.05)
    save(fig, 5)


# ---------------------------------------------------------------- figure 6: sun reduction by hour

DAYS = {"0624": "June 24", "0729": "July 29"}


def fig6():
    bt = table("phase_06_by_time.csv")
    bt = bt[(bt["sample"] == "city") & (bt.length_bin == "300-800")].copy()
    bt["day"], bt["hour"] = bt.time.str[:4], bt.time.str[5:].astype(int)
    fig, ax = plt.subplots(figsize=(W, 2.6), layout="constrained")
    for (mode, day), g in bt.groupby(["mode", "day"]):
        g = g.sort_values("hour")
        ax.plot(g.hour, 100 * g.sun_red_mean, marker="o", ms=3, color=C["sun"] if mode == "rapid" else C["bldg"],
                ls="-" if day == "0624" else "--",
                label=f"{'Rapid-transit station' if mode == 'rapid' else 'Frequent bus or trolley stop'}, {DAYS[day]}")
    ax.set(xlabel="Hour of day", ylabel="Sun reduction (%)", xticks=range(8, 20), ylim=(0, None))
    ax.legend(ncol=2, loc="upper center")
    ax.set_ylim(0, ax.get_ylim()[1] * 1.25)
    save(fig, 6)


# ---------------------------------------------------------------- figure 7: grid clusters

def fig7():
    g = gpd.read_file(APP / "grid.geojson").set_crs(4326, allow_override=True).to_crs(CRS)
    b = city_boundary()
    names = CFG["metrics"]["cluster_names"]
    fig = plt.figure(figsize=(W, 4.1), layout="constrained")
    gs = fig.add_gridspec(3, 2, width_ratios=[1.2, 1])
    ax = fig.add_subplot(gs[:, 0])
    b.plot(ax=ax, facecolor="#F4F4F4", edgecolor=C["bound"], lw=0.5)
    for k in range(3):
        g[g.cluster == k].plot(ax=ax, color=CLUSTER[k], lw=0)
    map_axes(ax, frame=False)
    label(ax, "a", 0.04, 0.97)
    ax.legend(handles=[Patch(fc=CLUSTER[k], label=names[k]) for k in range(3)], loc="lower right", borderaxespad=0)
    north_arrow(ax, 0.92, 0.95)
    scale_bar(ax, 5000, 0.03, 0.03)
    feats = [("bldg_height_m", "Building height (m)", 1), ("canopy", "Canopy cover (%)", 100),
             ("network_km_km2", "Sidewalk density (km per km²)", 1)]
    short = ["No cooler option", "Avoidable", "Some cooler options"]
    for i, (col, lab, f) in enumerate(feats):
        a = fig.add_subplot(gs[i, 1])
        data = [f * g.loc[g.cluster == k, col].dropna() for k in range(3)]
        bp = a.boxplot(data, orientation="horizontal", widths=0.55, patch_artist=True, showfliers=False,
                       medianprops=dict(color=C["ink"], lw=1), whiskerprops=dict(lw=0.6), capprops=dict(lw=0.6))
        for p_, col_ in zip(bp["boxes"], CLUSTER):
            p_.set(facecolor=col_, edgecolor=C["ink"], lw=0.6, alpha=0.85)
        a.set_yticks([1, 2, 3], short if i == 0 else ["", "", ""])
        a.invert_yaxis()
        a.set_xlabel(lab)
        a.grid(axis="y", visible=False)
        if i:
            a.set_yticklabels(short)
        label(a, "bcd"[i])
    save(fig, 7)


# ---------------------------------------------------------------- figure 8: one walk

def fig8():
    import rasterio
    from rasterio.windows import from_bounds
    w = json.loads((APP / "walk.json").read_text())
    h = next(x for x in w["hours"] if x["time"] == "0624_15")
    xy = {k: np.column_stack(lonlat_xy(h[k]["lon"], h[k]["lat"])) for k in ("short", "cool")}
    allp = np.vstack(list(xy.values()))
    pad = 120
    x0, y0 = allp.min(0) - pad
    x1, y1 = allp.max(0) + pad
    bounds = (x0, y0, x1, y1)
    with rasterio.open(DATA / "processed" / "surface_building.tif") as f:
        hb = f.read(1, window=from_bounds(*bounds, f.transform), boundless=True, fill_value=0)
    with rasterio.open(DATA / "processed" / "surface_tree.tif") as f:
        ht = f.read(1, window=from_bounds(*bounds, f.transform), boundless=True, fill_value=0)
    ext = (x0, x1, y0, y1)
    map_h = W * (y1 - y0) / (x1 - x0)
    fig = plt.figure(figsize=(W, map_h + 2.6), layout="constrained")
    gs = fig.add_gridspec(2, 1, height_ratios=[map_h, 2.0])
    ax = fig.add_subplot(gs[0])
    ax.imshow(np.where(ht > 0, 1, np.nan), cmap=ListedColormap(["#CFE6C8"]), extent=ext, interpolation="nearest")
    ax.imshow(np.where(hb > 0, 1, np.nan), cmap=ListedColormap(["#CCCCCC"]), extent=ext, interpolation="nearest")
    ax.plot(*xy["short"].T, color=C["sun"], lw=2.0, label="Shortest walk", solid_capstyle="round")
    ax.plot(*xy["cool"].T, color=C["cool"], lw=2.0, ls=(0, (3, 1.5)), label="Coolest walk")
    s0, s1 = xy["short"][0], xy["short"][-1]
    ax.scatter(*s0, s=40, marker="s", c=C["ink"], zorder=5, label="Station")
    ax.scatter(*s1, s=40, marker="o", c="white", edgecolor=C["ink"], lw=1.2, zorder=5, label="Home")
    ax.set_xlim(x0, x1), ax.set_ylim(y0, y1)
    map_axes(ax)
    label(ax, "a")
    hd = ax.get_legend_handles_labels()[0] + [Patch(fc="#CCCCCC", label="Building"), Patch(fc="#CFE6C8", label="Tree canopy")]
    ax.legend(handles=hd, loc="upper left", bbox_to_anchor=(0.0, -0.01), ncol=6, handlelength=1.6, columnspacing=1.0,
              borderaxespad=0)
    north_arrow(ax, 0.96, 0.9)
    scale_bar(ax, 200, 0.03, 0.05, unit="m")
    a2 = fig.add_subplot(gs[1])
    for k, col, ls, nm in (("short", C["sun"], "-", "Shortest walk"), ("cool", C["cool"], (0, (3, 1.5)), "Coolest walk")):
        seg = np.asarray(h[k]["seg"])
        d = np.cumsum(seg) - seg / 2
        u = pd.Series(h[k]["u"]).rolling(10, center=True, min_periods=1).mean()      # 20 m running mean
        a2.plot(d, u, color=col, ls=ls, lw=1.3)
    a2.axhline(46, color=C["ink"], lw=0.6, ls=":")
    a2.text(8, 46.2, "Extreme heat stress", ha="left", va="bottom", bbox=dict(fc="white", ec="none", alpha=0.85, pad=0.5))
    a2.set(xlabel="Distance from the station (m)", ylabel="UTCI (°C)", xlim=(0, 1180), ylim=(38, 48))
    label(a2, "b")
    save(fig, 8)


# ---------------------------------------------------------------- figure 9: UTCI by shade class

def fig9():
    bh = pd.DataFrame(table("phase_10_city.json")["by_hour"]).set_index("label")
    fig, axes = plt.subplots(1, 2, figsize=(W, 2.8), layout="constrained", sharey=True)
    for ax, (day, nm), s in zip(axes, DAYS.items(), "ab"):
        g = bh[bh.index.str.startswith(day)]
        hrs = g.index.str[5:].astype(int)
        for lo, hi, a in ((31, 38, 0.06), (38, 46, 0.12), (46, 50, 0.22)):
            ax.axhspan(lo, hi, color=C["sun"], alpha=a, lw=0)
        for col, colr, lab in (("u_sun", C["sun"], "Sun"), ("u_tree", C["tree"], "Tree shade"), ("u_bldg", C["bldg"], "Building shade")):
            ax.plot(hrs, g[col], color=colr, marker="o", ms=2.5, label=lab)
        ax.set(xlabel=f"Hour of day, {nm}", xticks=range(8, 20, 2), ylim=(31, 48), xlim=(7.6, 19.4), yticks=range(32, 49, 4))
        ax.grid(axis="y", visible=False)
        label(ax, s)
    axes[0].set_ylabel("Median UTCI (°C)")
    for y, t in ((35, "Strong\nheat stress"), (42, "Very strong\nheat stress"), (47, "Extreme\nheat stress")):
        axes[1].text(19.7, y, t, ha="left", va="center", linespacing=1.1)
    axes[0].legend(loc="lower center", ncol=1)
    save(fig, 9)


# ---------------------------------------------------------------- figure 10: UTCI raster

def utci_wide(label_="0624_15"):
    """UTCI back from the website's thermal image: the ramp is piecewise linear in RGB, so each pixel is projected
    onto it and read as a temperature (clipped to the ramp's 36 to 46 degrees C)."""
    from PIL import Image
    st = json.loads((APP / "story.json").read_text())["thermal"]
    im = np.asarray(Image.open(APP / st["wide"]["images"][label_]).convert("RGBA")).astype(np.float32)
    stops = st["stops"]
    vs = np.array([v for v, _ in stops])
    cs = np.array([[int(c[i:i + 2], 16) for i in (1, 3, 5)] for _, c in stops], float)
    rgb, a = im[..., :3].reshape(-1, 3), im[..., 3].ravel()
    best_d, best_v = np.full(len(rgb), np.inf), np.full(len(rgb), np.nan)
    for i in range(len(vs) - 1):
        p, q = cs[i], cs[i + 1]
        t = np.clip(((rgb - p) @ (q - p)) / ((q - p) @ (q - p)), 0, 1)
        d = np.linalg.norm(rgb - (p + t[:, None] * (q - p)), axis=1)
        m = d < best_d
        best_d[m], best_v[m] = d[m], vs[i] + t[m] * (vs[i + 1] - vs[i])
    u = np.where(a > 128, best_v, np.nan).reshape(im.shape[:2])
    cx, cy = lonlat_xy([c[0] for c in st["wide"]["corners"]], [c[1] for c in st["wide"]["corners"]])
    x0, y1 = round(cx[0]), round(cy[0])
    ww, wh = st["wide"]["size_m"]
    return u, (x0, x0 + ww, y1 - wh, y1)


def fig10():
    u, ext = utci_wide()
    fig, ax = plt.subplots(figsize=(W, 4.3), layout="constrained")
    ax.set_facecolor("#BDBDBD")
    im = ax.imshow(u, cmap=HEAT, vmin=36, vmax=46, extent=ext, interpolation="nearest")
    ax.set_xlim(ext[0], ext[1]), ax.set_ylim(ext[2], ext[3])
    map_axes(ax)
    cb = fig.colorbar(im, ax=ax, orientation="horizontal", fraction=0.045, pad=0.02, shrink=0.6, extend="both")
    cb.set_label("UTCI at 1.1 m above the ground (°C)")
    cb.outline.set_linewidth(0.5)
    ax.legend(handles=[Patch(fc="#BDBDBD", ec=C["grey"], lw=0.4, label="Building")], loc="lower right",
              frameon=True, facecolor="white", edgecolor="none", framealpha=0.9)
    north_arrow(ax, 0.95, 0.92)
    scale_bar(ax, 1000, 0.03, 0.04)
    for p in ax.patches + ax.texts:
        p.set_zorder(25)
    ax.add_patch(Rectangle((ext[0] + 0.015 * (ext[1] - ext[0]), ext[2] + 0.02 * (ext[3] - ext[2])), 0.2 * (ext[1] - ext[0]),
                           0.1 * (ext[3] - ext[2]), fc="white", ec="none", alpha=0.85, zorder=19))
    save(fig, 10)


# ---------------------------------------------------------------- figure 11: frontier

def fig11():
    fr = pd.DataFrame(table("phase_10_city_frontier.json")["rows"])
    names = {"shade": ("Shade cost, tree shade weighted half of building shade", C["bldg"], "o"),
             "shade_tf1": ("Shade cost, tree shade weighted as building shade", C["tree"], "s"),
             "heat": ("UTCI cost", C["sun"], "D")}
    fig, ax = plt.subplots(figsize=(W, 3.0), layout="constrained")
    for k, (nm, col, mk) in names.items():
        g = fr[fr.cost == k].sort_values("theta")
        ax.plot(100 * g.detour, -g.dutci, color=col, marker=mk, ms=3.5, label=nm)
    ax.set(xlabel="Mean detour (%)", ylabel="Mean UTCI reduction (°C)", xlim=(0, None), ylim=(0, None))
    ax.legend(loc="lower right")
    save(fig, 11)


# ---------------------------------------------------------------- figure 12: indoor scenarios

def fig12():
    d = pd.DataFrame(table("phase_08_scenarios.json")["at_15h"]).set_index(["set", "scenario"])
    order = [("outdoor", "Outdoor only", "#B5B5B5"), ("no_penncard", "Buildings open without a Penn ID", "#B69AD9"),
             ("all", "All mapped buildings", C["indoor"])]
    sets = [("campus", "Campus walks"), ("station", "Station walks")]
    fig, axes = plt.subplots(1, 2, figsize=(W, 2.5), layout="constrained", sharey=True)
    for ax, (col, xl), s in zip(axes, (("sun_red_vs_outdoor", "Sun avoided (%)"),
                                       ("shade_uses_indoor", "Shadiest walks through buildings (%)")), "ab"):
        for i, (st, sl) in enumerate(sets):
            for j, (sc, nm, colr) in enumerate(order):
                v = 100 * d.loc[(st, sc), col]
                y = i + (j - 1) * 0.26
                ax.barh(y, v, height=0.24, color=colr, label=nm if i == 0 else None)
                ax.text(v + 0.4, y, f"{v:.1f}", va="center")
        ax.set_yticks([0, 1], [s_[1] for s_ in sets])
        if s == "a":
            ax.invert_yaxis()                     # shared y: invert once
        ax.set_xlabel(xl)
        ax.set_xlim(0, 26)
        ax.grid(axis="y", visible=False)
        label(ax, s)
    fig.legend(*axes[0].get_legend_handles_labels(), loc="outside lower center", ncol=3)
    save(fig, 12)


# ---------------------------------------------------------------- figure A1: sensitivity

def figA1():
    s = table("phase_10_sensitivity.json")
    ts = pd.DataFrame(s["transmissivity_by_hour"])
    mg = pd.DataFrame(s["margin800"]["by_hour"])
    fig, axes = plt.subplots(1, 2, figsize=(W, 2.6), layout="constrained")
    a0, a1 = axes
    for (tau, g), col in zip(ts.groupby("transmissivity"), ("#16502B", C["tree"], "#9BD3A5")):
        a0.plot(g.hour, 100 * g.tree_relief, color=col, marker="o", ms=2.5, label=f"{100 * tau:.0f}% transmitted")
    a0.set(xlabel="Hour of day", ylabel="Tree shade relief relative to\nbuilding shade relief (%)", xticks=range(8, 20, 2),
           ylim=(80, 135))
    a0.legend(loc="upper left", ncol=1)
    a1.plot(mg.hour, 100 * mg["share_abs_gt_0.1"], color=C["bldg"], marker="o", ms=2.5, label="Change above 0.1 °C")
    a1.plot(mg.hour, 100 * mg["share_abs_gt_0.5"], color=C["sun"], marker="s", ms=2.5, label="Change above 0.5 °C")
    a1.set(xlabel="Hour of day", ylabel="Share of points (%)", xticks=range(8, 20, 2), ylim=(0, None))
    a1.legend(loc="upper right")
    for ax, l_ in zip(axes, "ab"):
        label(ax, l_)
    save(fig, "A1")


FIGS = {"1": fig1, "2": fig2, "3": fig3, "4": fig4, "5": fig5, "6": fig6, "7": fig7, "8": fig8, "9": fig9,
        "10": fig10, "11": fig11, "12": fig12}

if __name__ == "__main__":
    setup()
    for k in sys.argv[1:] or FIGS:
        FIGS[k]()
