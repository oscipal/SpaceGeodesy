"""Figures for the presentation (PNG) in figures/slides/.

Drawn at the size they take on a 16:9 slide (13.33 x 7.5 in), so the font sizes below are the
sizes seen on the slide (labels at least 16 pt, as the presentation guidelines ask). Same data,
colours and colour maps as the report figures (scripts/make_figures.py); nothing is recomputed.

  events        GNSS uplift at SENG since Oct 2023 with every dike intrusion and eruption (motivation slide)
  locmap        map for the motivation slide: Svartsengi, Sundhnukur, SENG, Grindavik
  study_area    frames overview and station map
  maps          vertical displacement, 2020 vs 2024 inflation episode
  centre        vertical displacement at the uplift centre with events
  episodes      uplift and rate per inflation episode with uncertainties
  gnss          InSAR vs GNSS change per episode (scatter)
  sksh          ascending LOS at SKSH, InSAR vs GNSS (backup)
  rates         uplift rate per inflation period and in the pause (question 1)
  pattern       uplift centre and extent per cycle (question 3)

Usage: python scripts/make_slide_figures.py [names...]
Arial is used when its font file is found in $SLIDE_FONT_DIR (e.g. C:/Windows/Fonts mounted at
/fonts); otherwise matplotlib's default sans serif.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from cmcrameri import cm as cmc
from matplotlib import font_manager
from matplotlib import patheffects as pe

HALO = [pe.withStroke(linewidth=4, foreground="white")]

import make_figures as mf
import viz
from common import load_config, path

_fd = Path(os.environ.get("SLIDE_FONT_DIR", "/fonts"))
for name in ("arial.ttf", "arialbd.ttf"):
    if (_fd / name).exists():
        font_manager.fontManager.addfont(str(_fd / name))
plt.rcParams.update({
    "font.family": "sans-serif", "font.sans-serif": ["Arial", "DejaVu Sans"],
    "font.size": 16, "axes.titlesize": 17, "axes.labelsize": 17, "xtick.labelsize": 16, "ytick.labelsize": 16,
    "legend.fontsize": 15, "axes.linewidth": 1.0, "xtick.major.width": 1.0, "ytick.major.width": 1.0,
    "xtick.major.size": 5, "ytick.major.size": 5, "lines.linewidth": 2.0,
    "axes.edgecolor": viz.INK2, "axes.labelcolor": viz.INK, "xtick.color": viz.INK2, "ytick.color": viz.INK2,
    "axes.spines.top": False, "axes.spines.right": False,
    "savefig.dpi": 200, "figure.dpi": 100,
})
GRID = dict(axis="y", color="#e4e2dc", lw=0.8)


def save(fig, out, name):
    fig.savefig(out / f"{name}.png", bbox_inches="tight", pad_inches=0.05, facecolor="white")
    plt.close(fig)
    print(f"  {name}.png", flush=True)


def deg_axes(ax, dx=0.1, dy=0.05, fx="{:.1f}", fy="{:.2f}"):
    ax.set_aspect(1 / np.cos(np.radians(63.9)))
    ax.xaxis.set_major_locator(plt.MultipleLocator(dx))
    ax.yaxis.set_major_locator(plt.MultipleLocator(dy))
    ax.xaxis.set_major_formatter(lambda x, _: fx.format(abs(x)) + "°W")
    ax.yaxis.set_major_formatter(lambda y, _: fy.format(y) + "°N")
    for s in ("top", "right"):
        ax.spines[s].set_visible(True)


def scalebar(ax, km, size=14):
    from matplotlib_scalebar.scalebar import ScaleBar
    ax.add_artist(ScaleBar(111_320 * np.cos(np.radians(63.9)), units="m", location="lower right",
                           fixed_value=km * 1000, length_fraction=None, box_alpha=0.8,
                           font_properties={"size": size}, border_pad=0.4, pad=0.3, sep=3))


def sites(ax, cfg, labels=False, ms=7):
    s = cfg["sites"]
    c = s["svartsengi_uplift_centre"]
    ax.plot(c["lon"], c["lat"], "+", color=viz.INK, ms=ms + 6, mew=2, zorder=6)
    g = s["grindavik"]
    ax.plot(g["lon"], g["lat"], "o", ms=ms * 0.7, mfc="white", mec=viz.INK, mew=1.2, zorder=6)
    for st in viz.gnss_stations(cfg):
        if st.get("role") != "reference":
            ax.plot(st["lon"], st["lat"], "^", ms=ms, mfc="white", mec=viz.INK, mew=1.2, zorder=6)


# ----------------------------------------------------------------------------- figures
def fig_events(cfg, cubes, out, k="SENG"):
    """Motivation slide: daily GNSS uplift at SENG since the October 2023 onset, every dike intrusion
    and eruption at Sundhnukur marked, and the pause after the last eruption shaded."""
    g = viz.gnss_series(cfg)[k]["up_mm"].dropna()
    since = pd.Timestamp(cfg["cycles"]["since"])
    g = g[g.index >= since - pd.Timedelta(days=10)]
    g = g - g.iloc[:5].median()
    ev = viz.load_events(cfg)
    ev = ev[(ev.location == "Sundhnukur") & ev.type.isin(["dike", "eruption"])]
    red = viz.EVENT_COLOURS["Sundhnukur"]
    p0 = ev.date.max()
    x1 = g.index[-1] + pd.Timedelta(days=20)
    fig, ax = plt.subplots(figsize=(8.6, 3.4))
    ax.axvspan(p0, x1, color="#e9eff7", lw=0, zorder=0)
    for r in ev.itertuples():
        ax.axvline(r.date, color=red, lw=1.0, alpha=0.45, zorder=1)
        ax.plot(r.date, 1.0, "v" if r.type == "eruption" else "|", ms=10 if r.type == "eruption" else 14,
                mfc="white" if r.type == "eruption" else red, mec=red, mew=1.8, color=red,
                transform=ax.get_xaxis_transform(), clip_on=False, zorder=4)
    ax.plot(g.index, g, "-", lw=1.6, color=viz.INK, zorder=3)
    ax.text(p0 + pd.Timedelta(days=15), 0.06, "pause: no eruption,\nthe ground keeps rising", va="bottom",
            transform=ax.get_xaxis_transform(), fontsize=17, color=viz.INK2)
    hs = [plt.Line2D([], [], ls="none", marker="v", ms=10, mfc="white", mec=red, mew=1.8),
          plt.Line2D([], [], ls="none", marker="|", ms=14, mew=1.8, color=red)]
    ax.legend(hs, ["eruption", "dike intrusion, no eruption"], loc="lower left", bbox_to_anchor=(0, 1.06), ncol=2,
              frameon=False)
    ax.set_ylabel(f"Uplift at {k} (mm)")
    ax.set_xlim(g.index[0], x1)
    ax.xaxis.set_major_locator(matplotlib.dates.MonthLocator(bymonth=[1, 7]))
    ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%b\n%Y"))
    ax.grid(**GRID)
    save(fig, out, "events")


def fig_locmap(cfg, cubes, out, k="SENG"):
    """Map for the motivation slide: uplift centre (Svartsengi), Sundhnukur crater row, the GNSS station
    of the plot and Grindavik, with an Iceland inset."""
    s = cfg["sites"]
    cr = s["sundhnukur_crater_row"]
    red, grn = viz.EVENT_COLOURS["Sundhnukur"], viz.EVENT_COLOURS["Svartsengi"]
    fig = plt.figure(figsize=(4.4, 3.6))
    ax = fig.add_axes([0.0, 0.0, 1.0, 1.0])
    hs_, ext = viz.hillshade(cfg)
    ax.imshow(hs_, extent=ext, cmap="gray", vmin=-0.3, vmax=1.3, interpolation="bilinear", zorder=0)
    c = s["svartsengi_uplift_centre"]
    ax.plot(c["lon"], c["lat"], "o", ms=10, mfc="white", mec=grn, mew=2.5, zorder=5)
    ax.text(c["lon"] - 0.012, c["lat"] - 0.004, "Svartsengi\n(uplift)", ha="right", va="top", fontsize=15,
            color=grn, fontweight="bold", path_effects=HALO, zorder=6)
    ax.plot([cr["lon_min"], cr["lon_max"]], [cr["lat_min"], cr["lat_max"]], "-", lw=3, color=red,
            solid_capstyle="round", zorder=5)
    ax.text(cr["lon_max"] + 0.008, cr["lat_max"], "Sundhnúkur\n(eruptions)", ha="left", va="center", fontsize=15,
            color=red, fontweight="bold", path_effects=HALO, zorder=6)
    st = {x["id"]: x for x in viz.gnss_stations(cfg)}[k]
    ax.plot(st["lon"], st["lat"], "^", ms=9, mfc="white", mec=viz.INK, mew=1.8, zorder=5)
    ax.text(st["lon"] - 0.006, st["lat"] + 0.004, f"GNSS {k}", ha="right", va="bottom", fontsize=14,
            path_effects=HALO, zorder=6)
    g = s["grindavik"]
    ax.plot(g["lon"], g["lat"], "o", ms=6, mfc="white", mec=viz.INK, mew=1.5, zorder=5)
    ax.text(g["lon"], g["lat"] - 0.007, "Grindavík", ha="center", va="top", fontsize=14, path_effects=HALO, zorder=6)
    ax.set_xlim(-22.60, -22.25)
    ax.set_ylim(63.815, 63.925)
    ax.set_aspect(1 / np.cos(np.radians(63.87)))
    ax.set_xticks([])
    ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(True)
        sp.set_color(viz.INK2)
    scalebar(ax, 2, size=13)
    ins = ax.inset_axes([0.01, 0.64, 0.33, 0.35])                 # Iceland, map area in red
    try:
        import cartopy.io.shapereader as shp
        from shapely.geometry import box
        vb = box(-25, 63.2, -13, 66.7)
        for geom in shp.Reader(shp.natural_earth(resolution="10m", category="physical", name="land")).geometries():
            if geom.intersects(vb):
                gg = geom.intersection(vb)
                for part in getattr(gg, "geoms", [gg]):
                    if part.geom_type == "Polygon":
                        x, y = part.exterior.xy
                        ins.fill(x, y, color="#e4e2dc", ec=viz.INK2, lw=0.4)
    except Exception as e:                                       # offline: no coastline
        print(f"  (no coastline: {e})")
    ins.add_patch(plt.Rectangle((-22.60, 63.815), 0.35, 0.11, fill=False, ec=red, lw=2.5))
    ins.set_xlim(-25, -13)
    ins.set_ylim(63.2, 66.7)
    ins.set_aspect(1 / np.cos(np.radians(65)))
    ins.set_facecolor("white")
    ins.set_xticks([])
    ins.set_yticks([])
    ins.text(-18.5, 64.9, "Iceland", ha="center", fontsize=12, color=viz.INK2)
    save(fig, out, "locmap")


def fig_study_area(cfg, cubes, out):
    from shapely import wkt as W
    from shapely.geometry import box
    fig = plt.figure(figsize=(11.6, 5.0))
    a = fig.add_axes([0.0, 0.08, 0.36, 0.84])
    b = fig.add_axes([0.45, 0.08, 0.55, 0.84])
    # (a) frames, processed area, reference and REYK
    view = dict(lon=(-24.8, -19.8), lat=(63.2, 64.9))
    try:
        import cartopy.io.shapereader as shp
        land = shp.natural_earth(resolution="10m", category="physical", name="land")
        vb = box(view["lon"][0], view["lat"][0], view["lon"][1], view["lat"][1])
        for geom in shp.Reader(land).geometries():
            if geom.intersects(vb):
                g = geom.intersection(vb)
                for part in getattr(g, "geoms", [g]):
                    if part.geom_type == "Polygon":
                        x, y = part.exterior.xy
                        a.fill(x, y, color="#e4e2dc", ec=viz.INK2, lw=0.6, zorder=0)
    except Exception as e:                                   # offline: no coastline
        print(f"  (no coastline: {e})")
    a.set_facecolor("#f4f7fa")
    for g, f in viz.frames(cfg).items():
        wf = path(cfg, "results") / "frames" / f"{f}_poly.wkt"
        if wf.exists():
            x, y = W.loads(wf.read_text()).exterior.xy
            a.plot(x, y, color=viz.ASC if g == "asc" else viz.DESC, lw=3, zorder=2)
    A = cfg["aoi"]
    a.add_patch(plt.Rectangle((A["lon_min"], A["lat_min"]), A["lon_max"] - A["lon_min"], A["lat_max"] - A["lat_min"],
                              fill=False, ec=viz.INK, lw=2.2, zorder=4))
    rp = cfg["licsbas"]["reference_point"]
    a.plot(rp["lon"], rp["lat"], "s", ms=7, mfc="white", mec=viz.INK, mew=2, zorder=5)
    a.text(rp["lon"] + 0.15, rp["lat"] - 0.05, "InSAR\nreference", ha="left", va="top", fontsize=17, zorder=6,
           path_effects=HALO)
    reyk = [s for s in viz.gnss_stations(cfg) if s["id"] == "REYK"][0]
    a.plot(reyk["lon"], reyk["lat"], "^", ms=8, mfc=viz.INK, mec=viz.INK, zorder=5)
    a.text(reyk["lon"] + 0.15, reyk["lat"] + 0.03, "REYK", fontsize=17, va="bottom", zorder=6, path_effects=HALO)
    a.text(A["lon_min"] - 0.1, A["lat_min"] - 0.05, "processed\narea", fontsize=17, va="top", ha="right", zorder=6,
           path_effects=HALO)
    a.set_xlim(*view["lon"])
    a.set_ylim(*view["lat"])
    deg_axes(a, dx=2.0, dy=0.4, fx="{:.0f}", fy="{:.1f}")
    hs = [plt.Line2D([], [], color=viz.ASC, lw=3), plt.Line2D([], [], color=viz.DESC, lw=3)]
    a.legend(hs, ["ascending frame", "descending frame"], loc="lower left", bbox_to_anchor=(0, 1.0),
             frameon=False, ncol=1, handlelength=1.4, borderaxespad=0.2)
    # (b) station cluster
    v = dict(lon=(-22.58, -22.28), lat=(63.825, 63.93))
    hs_, ext = viz.hillshade(cfg)
    b.imshow(hs_, extent=ext, cmap="gray", vmin=-0.3, vmax=1.3, interpolation="bilinear", zorder=0)
    sites(b, cfg)
    off = {"HS02": (-14, 14), "SKSH": (-28, 14), "GRIV": (-18, -28), "SENG": (12, 2), "ORFC": (12, -2),
           "AUSV": (12, -8), "VMOS": (-66, -4), "GEVK": (-64, -8), "ELD1": (-40, -30), "NBIO": (12, -2),
           "SUDV": (12, -6), "NAMC": (12, -4), "FEFC": (-30, 14)}
    for st in viz.gnss_stations(cfg):
        if v["lon"][0] <= st["lon"] <= v["lon"][1] and v["lat"][0] <= st["lat"] <= v["lat"][1]:
            b.annotate(st["id"], (st["lon"], st["lat"]), xytext=off.get(st["id"], (12, 0)),
                       textcoords="offset points", fontsize=16, color=viz.INK, zorder=7,
                       path_effects=HALO)
    g = cfg["sites"]["grindavik"]
    b.annotate("Grindavík", (g["lon"], g["lat"]), xytext=(10, -22), textcoords="offset points", fontsize=16,
               zorder=7, path_effects=HALO)
    b.set_xlim(*v["lon"])
    b.set_ylim(*v["lat"])
    deg_axes(b, dx=0.1, dy=0.025, fy="{:.3f}")
    scalebar(b, 2)
    hs = [plt.Line2D([], [], ls="none", marker="^", ms=7, mfc="white", mec=viz.INK, mew=1.2),
          plt.Line2D([], [], ls="none", marker="+", ms=13, color=viz.INK, mew=2)]
    b.legend(hs, ["GNSS station (NGL)", "uplift centre"], loc="lower left", bbox_to_anchor=(0, 1.0),
             frameon=False, ncol=2, borderaxespad=0.2)
    save(fig, out, "study_area")


def fig_maps(cfg, cubes, out):
    """Same uplift pattern in 2020 and 2024, ten times larger: two maps with their own scales."""
    d = cubes["dec"]
    t = pd.to_datetime(d.time.values)
    ep = pd.read_csv(path(cfg, "results") / "episodes.csv", parse_dates=["first_epoch", "last_epoch"])
    ep = ep[ep.component == "vertical"]
    fig, axs = plt.subplots(1, 2, figsize=(11.6, 5.0), layout="constrained")
    for ax, start, title in zip(axs, ("2020-03-01", "2024-05-29"), ("March to April 2020", "June to August 2024")):
        r = ep[ep.start_event.str.startswith(start)].iloc[0]
        i, j = int(np.argmin(abs(t - r.first_epoch))), int(np.argmin(abs(t - r.last_epoch)))
        m = viz.masked(d, "up", time=j) - viz.masked(d, "up", time=i)
        crop = m.sel(lat=slice(mf.ZOOM["lat"][1], mf.ZOOM["lat"][0]), lon=slice(*mf.ZOOM["lon"]))
        lim = float(np.ceil(viz.sym_limit(crop.values) / 10) * 10)
        mf.background(ax, cfg, d)
        im = ax.imshow(np.asarray(m), extent=viz.extent(d), cmap=cmc.vik, vmin=-lim, vmax=lim,
                       interpolation="nearest", zorder=1)
        sites(ax, cfg, ms=6)
        ax.set_xlim(*mf.ZOOM["lon"])
        ax.set_ylim(*mf.ZOOM["lat"])
        deg_axes(ax, dx=0.15, dy=0.05)
        ax.set_title(f"{t[i]:%d.%m.%Y} to {t[j]:%d.%m.%Y}", loc="left")
        cb = fig.colorbar(im, ax=ax, orientation="horizontal", fraction=0.07, aspect=25, pad=0.02)
        cb.set_label("Vertical displacement (mm)")
    scalebar(axs[0], 5)
    save(fig, out, "maps")


def fig_episodes(cfg, cubes, out):
    ep = pd.read_csv(path(cfg, "results") / "episodes.csv", parse_dates=["first_epoch", "last_epoch"])
    ep = ep[(ep.component == "vertical") & (ep.days >= 20) & (ep.displacement_mm > 0)].reset_index(drop=True)
    ep = ep[ep.first_epoch >= pd.Timestamp("2023-11-01")].reset_index(drop=True)
    # the episode still open after the last event (not in episodes.csv): as in the report, Table 1
    ts = pd.read_csv(path(cfg, "results") / "timeseries" / "svartsengi_uplift_centre.csv",
                     parse_dates=["date"], index_col="date")["up_mm"].dropna()
    last_ev = viz.load_events(cfg).date.max()
    s = ts[ts.index > last_ev]
    if len(s) > 1:
        days = (s.index[-1] - s.index[0]).days
        sig = cfg["postprocess"]["episode_sigma_mm"]["up"]
        ep = pd.concat([ep, pd.DataFrame([{"first_epoch": s.index[0], "displacement_mm": s.iloc[-1] - s.iloc[0],
                                           "rate_mm_per_day": (s.iloc[-1] - s.iloc[0]) / days,
                                           "displacement_sigma_mm": sig, "rate_sigma_mm_per_day": sig / days}])],
                       ignore_index=True)
    lab = [f"{a:%b %y}" for a in ep.first_epoch]
    x = np.arange(len(ep))
    colours = ["#8fb6e8"] * (len(ep) - 1) + ["#d3e3f6"]
    fig, axs = plt.subplots(1, 2, figsize=(8.6, 5.2), layout="constrained")
    for ax, col, sig, ylab, title in ((axs[0], "displacement_mm", "displacement_sigma_mm", "Uplift (mm)", "Uplift per episode"),
                                      (axs[1], "rate_mm_per_day", "rate_sigma_mm_per_day", "Rate (mm/day)", "Mean uplift rate")):
        ax.bar(x, ep[col], width=0.65, color=colours, edgecolor=["none"] * (len(ep) - 1) + [viz.ASC],
               linestyle="--", linewidth=1.5)
        ax.errorbar(x, ep[col], yerr=ep[sig], fmt="none", ecolor=viz.INK, elinewidth=1.8, capsize=5)
        ax.set_xticks(x, lab, rotation=45, ha="right", rotation_mode="anchor")
        ax.set_ylabel(ylab)
        ax.set_title(title, loc="left")
        ax.grid(**GRID)
        ax.set_axisbelow(True)
    axs[1].text(x[0], ep[col].iloc[0] + ep[sig].iloc[0] + 0.3, f"{ep[col].iloc[0]:.1f}", ha="center", fontsize=15)
    axs[1].text(x[-1], ep[col].iloc[-1] + ep[sig].iloc[-1] + 0.3, f"{ep[col].iloc[-1]:.2f}", ha="center", fontsize=15)
    axs[1].set_ylim(0, 14.5)
    axs[0].set_xlabel("Episode start")
    axs[1].set_xlabel("Episode start")
    save(fig, out, "episodes")


def fig_sksh(cfg, cubes, out, k="SKSH", vertical=True):
    """Vertical (decomposition, default) or ascending LOS at one GNSS station: InSAR (line) and daily GNSS (dots),
    GNSS shifted by the median offset over the first 60 days; dikes and eruptions marked."""
    g = viz.gnss_series(cfg)
    st = {s["id"]: s for s in viz.gnss_stations(cfg)}
    cube, var, gcol = (cubes["dec"], "up", "up_mm") if vertical else (cubes["asc"], "cum", "los_asc_mm")
    ins = viz.window_series(cube, var, st[k]["lat"], st[k]["lon"], 1).dropna()
    ins = ins - ins.iloc[0]
    gn = g[k][gcol].dropna()
    gi = gn.reindex(ins.index.normalize())
    gi.index = ins.index
    d = (ins - gi).dropna()
    gn = gn + float(d[d.index <= d.index[0] + pd.Timedelta(days=60)].median())
    ev = viz.load_events(cfg)
    sund = ev[(ev.location == "Sundhnukur") & ev.type.isin(["dike", "eruption"])].date.unique()
    fig, ax = plt.subplots(figsize=(11.6, 3.7))
    for e in sund:
        ax.axvline(e, color=viz.EVENT_COLOURS["Sundhnukur"], lw=1.0, alpha=0.5, zorder=0)
    ax.text(pd.Timestamp(sund.min()) - pd.Timedelta(days=20), 0.62, "dike intrusions\nand eruptions",
            transform=ax.get_xaxis_transform(), ha="right", fontsize=16, color=viz.EVENT_COLOURS["Sundhnukur"])
    ax.plot(gn.index, gn, ".", ms=3, color=viz.ASC, alpha=0.5, label=f"GNSS {k}, daily" + ("" if vertical else ", projected on LOS"))
    ax.plot(ins.index, ins, "-", lw=2, color=viz.INK, label="InSAR " + ("vertical (asc + desc)" if vertical else "ascending LOS") + ", 3 x 3 pixels")
    ax.set_ylabel("Vertical (mm), + up" if vertical else "LOS (mm), + towards satellite")
    ax.grid(**GRID)
    ax.legend(loc="upper left", frameon=False, markerscale=4)
    save(fig, out, k.lower())


def fig_centre(cfg, cubes, out):
    """Vertical displacement at the uplift centre; dikes and eruptions as light lines, the pause shaded."""
    ts = pd.read_csv(path(cfg, "results") / "timeseries" / "svartsengi_uplift_centre.csv",
                     parse_dates=["date"], index_col="date")
    s = ts["up_mm"].dropna()
    s = s - s.iloc[0]
    ev = viz.load_events(cfg)
    sund = ev[(ev.location == "Sundhnukur") & ev.type.isin(["dike", "eruption"])].date.unique()
    p0 = pd.read_csv(path(cfg, "results") / "cycles" / "pause_rates.csv", parse_dates=["window_start"]).window_start.min()
    x1 = s.index[-1] + pd.Timedelta(days=40)
    fig, ax = plt.subplots(figsize=(11.6, 4.9))
    ax.axvspan(p0, x1, color="#e9eff7", lw=0, zorder=0)
    for d in sund:
        ax.axvline(d, color=viz.EVENT_COLOURS["Sundhnukur"], lw=1.2, alpha=0.45, zorder=1)
    ax.plot(s.index, s, "-", lw=1.8, color=viz.INK, zorder=3)
    top = 300
    ax.text(p0 + pd.Timedelta(days=15), -310, "pause", va="bottom", fontsize=17, color=viz.INK2)
    ax.text(pd.Timestamp(sund.min()) - pd.Timedelta(days=15), top - 10, "dike intrusions\nand eruptions",
            va="top", ha="right", fontsize=17, color=viz.EVENT_COLOURS["Sundhnukur"])
    for x, y, lab in ((pd.Timestamp("2020-06-15"), 155, "inflation\n2020"), (pd.Timestamp("2022-07-01"), 155, "inflation\n2022")):
        ax.text(x, y, lab, ha="center", va="bottom", fontsize=17, color=viz.INK2)
    ax.set_ylabel("Vertical displacement (mm)")
    ax.set_ylim(-330, top)
    ax.set_xlim(pd.Timestamp("2020-01-01"), x1)
    ax.grid(**GRID)
    save(fig, out, "centre")


def fig_rates(cfg, cubes, out):
    """Uplift rate at GNSS SENG per inflation period and in the 60 day windows of the pause (question 1).
    SENG is the only station near the centre with data for every period; one dot per period, the
    horizontal bar is the period, the vertical bar 1 sigma."""
    k = "gnss_SENG_up"
    d = path(cfg, "results") / "cycles"
    per = pd.read_csv(d / "rates.csv", parse_dates=["start", "end"])
    per = per[(per.start >= pd.Timestamp(cfg["cycles"]["since"])) & ~per.open.astype(bool)]
    pause = pd.read_csv(d / "pause_rates.csv", parse_dates=["window_start", "window_end"])
    rows = pd.concat([pd.DataFrame({"a": per.start, "b": per.end, "r": per[f"{k}_rate"], "s": per[f"{k}_sigma"],
                                    "pause": False}),
                      pd.DataFrame({"a": pause.window_start, "b": pause.window_end, "r": pause[f"{k}_rate"],
                                    "s": pause[f"{k}_sigma"], "pause": True})]).dropna(subset=["r"])
    rows["m"] = rows.a + (rows.b - rows.a) / 2
    p0 = pause.window_start.min()
    x0, x1 = rows.a.min() - pd.Timedelta(days=25), rows.b.max() + pd.Timedelta(days=25)
    fig, ax = plt.subplots(figsize=(8.4, 5.2))
    ax.axvspan(p0, x1, color="#e9eff7", lw=0, zorder=0)
    ax.text(x0 + pd.Timedelta(days=15), 12.9, "eruption cycles", fontsize=17, color=viz.INK2, va="top")
    ax.text(p0 + pd.Timedelta(days=15), 12.9, "pause", fontsize=17, color=viz.INK2, va="top")
    ax.plot(rows.m, rows.r, "-", color=viz.ASC, lw=1.2, alpha=0.5, zorder=2)
    for r in rows.itertuples():
        ax.plot([r.a, r.b], [r.r, r.r], "-", color=viz.ASC, lw=1.5, alpha=0.8, solid_capstyle="butt", zorder=3)
        ax.errorbar(r.m, r.r, yerr=r.s, fmt="o", ms=6, color=viz.ASC, mfc="white", mec=viz.ASC, mew=1.5, elinewidth=1.2,
                    capsize=0, zorder=4)
    first = rows.iloc[0]
    ax.annotate(f"{first.r:.1f}", (first.m, first.r), xytext=(14, 0), textcoords="offset points", ha="left",
                va="center", fontsize=17, fontweight="bold", color=viz.INK, path_effects=HALO, zorder=5)
    lab = [rows[~rows.pause].iloc[3], rows[~rows.pause].iloc[-1], rows.iloc[-1]]
    for r in lab:
        ax.annotate(f"{r.r:.1f}" if r.r >= 1 else f"{r.r:.2f}", (r.m, r.r + r.s), xytext=(0, 6),
                    textcoords="offset points", ha="center", va="bottom", fontsize=17, fontweight="bold",
                    color=viz.INK, path_effects=HALO, zorder=5)
    ax.axhline(0, color=viz.INK2, lw=0.8)
    ax.set_ylabel("Uplift rate at SENG (mm/day)")
    ax.set_ylim(0, 13)
    ax.set_xlim(x0, x1)
    ax.xaxis.set_major_locator(matplotlib.dates.MonthLocator(bymonth=[1, 7]))
    ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%b\n%Y"))
    ax.grid(**GRID)
    save(fig, out, "rates")


def fig_gnss(cfg, cubes, out):
    """InSAR against GNSS change per inflation period, one panel per component."""
    inc = pd.read_csv(path(cfg, "results") / "gnss" / "increments.csv")
    e = inc[(inc.kind == "episode") & (inc.reliability.fillna("") == "")]
    style = (("los_asc", viz.ASC, "Ascending line of sight"), ("los_desc", viz.DESC, "Descending line of sight"),
             ("up", viz.INK, "Vertical"))
    hi = float(np.nanmax(e[["insar_mm", "gnss_mm"]].values)) * 1.08
    lo = -0.25 * hi
    fig, axs = plt.subplots(1, 3, figsize=(11.6, 4.3), sharex=True, sharey=True, layout="constrained")
    for ax, (comp, col, lab) in zip(axs, style):
        x = e[e.component == comp]
        rms = float(np.sqrt((x.diff_mm ** 2).mean()))
        ax.plot([lo, hi], [lo, hi], "-", lw=1.5, color=viz.MUTED, zorder=1)
        mk = {"los_asc": "o", "los_desc": "s", "up": "^"}[comp]
        ax.plot(x.gnss_mm, x.insar_mm, mk, ms=6, mfc="none", mec=col, mew=1.2, alpha=0.9, zorder=2)
        ax.set_title(lab, loc="left")
        ax.text(0.05, 0.95, f"RMS {rms:.0f} mm\n{len(x)} pairs", transform=ax.transAxes, va="top", fontsize=17,
                color=col if comp != "up" else viz.INK)
        ax.set_xlim(lo, hi)
        ax.set_ylim(lo, hi)
        ax.set_aspect("equal")
        ax.set_xlabel("GNSS (mm)")
        ax.grid(color="#e4e2dc", lw=0.8)
        ax.set_axisbelow(True)
    axs[0].set_ylabel("InSAR (mm)")
    save(fig, out, "gnss")


def fig_pattern(cfg, cubes, out):
    """Half maximum ellipses of the cycles before and after March 2024, and the shift of every
    fitted centre from the mean centre since March 2024 (question 3)."""
    pat = pd.read_csv(path(cfg, "results") / "cycles" / "pattern.csv")
    pat = pat[(pat.fit == "ok") & pat.resolved.astype(bool)].copy().reset_index(drop=True)
    pat["t"] = pd.to_datetime(pat.first_epoch)
    odd = {str(k) for k in cfg["cycles"].get("pattern_outliers", {})}
    pat["group"] = np.where(pat.first_epoch.isin(odd), "odd",
                            np.where(pat.t >= pd.Timestamp("2024-03-01"), "stable",
                                     np.where(pat.t < pd.Timestamp("2023-01-01"), "early", "odd")))
    col = {"early": viz.ASC, "stable": viz.DESC, "odd": viz.MUTED}
    st = pat[pat.group == "stable"]
    e0, n0 = st.east_offset_m.mean(), st.north_offset_m.mean()
    kx = 111.32 * np.cos(np.radians(63.87))
    ph = np.linspace(0, 2 * np.pi, 100)

    fig = plt.figure(figsize=(11.6, 5.0))
    ax = fig.add_axes([0.0, 0.04, 0.5, 0.8])
    mf.background(ax, cfg)
    for r in pat[pat.group != "odd"].itertuples():
        az = np.radians(r.azimuth_deg)
        u, v = r.half_max_major_km * np.cos(ph), r.half_max_minor_km * np.sin(ph)
        de, dn = u * np.sin(az) + v * np.cos(az), u * np.cos(az) - v * np.sin(az)
        ls = "--" if r.group == "early" else "-"
        ax.plot(r.lon + de / kx, r.lat + dn / 111.32, ls, color=col[r.group], lw=1.5, zorder=3)
        ax.plot(r.lon, r.lat, "x" if r.group == "early" else "+", ms=9, color=col[r.group], mew=2, zorder=5)
    ax.set_xlim(-22.585, -22.32)
    ax.set_ylim(63.828, 63.912)
    deg_axes(ax, dx=0.1, dy=0.04)
    scalebar(ax, 2)
    hs = [plt.Line2D([], [], color=col["early"], lw=2.5, ls="--"), plt.Line2D([], [], color=col["stable"], lw=2.5)]
    ax.legend(hs, ["2020 and 2022", f"Mar 2024 to Feb 2026 ({len(st)} cycles)"], loc="lower left",
              bbox_to_anchor=(0, 1.0), frameon=False, ncol=1, borderaxespad=0.2, handlelength=2.0)

    b = fig.add_axes([0.67, 0.12, 0.32, 0.82])
    y = np.arange(len(pat))[::-1]
    b.axvspan(0, 90, color=col["stable"], alpha=0.15, lw=0)
    b.text(160, (y[5] + y[6]) / 2, "< 90 m", color=col["stable"], fontsize=17, fontweight="bold", va="center")
    for yy, r in zip(y, pat.itertuples()):
        dist = np.hypot(r.east_offset_m - e0, r.north_offset_m - n0)
        sg = np.hypot(r.east_sigma_m, r.north_sigma_m)
        c = col[r.group]
        b.errorbar(dist, yy, xerr=sg, fmt={"early": "x", "stable": "+", "odd": "o"}[r.group], ms=10 if r.group != "odd" else 6,
                   color=c, mec=c, mfc="white",
                   mew=2 if r.group != "odd" else 1.2, elinewidth=1.2, capsize=0)
        if r.group == "odd":                                  # say on the plot why these are grey
            right = dist + sg + 750 < 1900
            b.text(dist + sg + 40 if right else dist - sg - 40, yy, "disturbed by a dike", fontsize=14,
                   color=viz.INK2, va="center", ha="left" if right else "right")
    b.set_yticks(y, [r.cycle.replace(" (open)", " (pause)") for r in pat.itertuples()])
    for tl, r in zip(b.get_yticklabels(), pat.itertuples()):
        tl.set_color(viz.MUTED if r.group == "odd" else viz.INK)
    b.set_xlim(0, 1900)
    b.set_ylim(-0.6, len(pat) - 0.4)
    b.set_xlabel("Shift of the centre (m)")
    b.grid(axis="x", color="#e4e2dc", lw=0.8)
    b.set_axisbelow(True)
    b.tick_params(axis="y", length=0)
    b.spines[["left"]].set_visible(False)
    save(fig, out, "pattern")


def fig_anim(cfg, cubes, out, fps=8, lim=300.0):
    """Animated GIF for the slides, October 2023 to the last decomposed epoch. Left: vertical
    displacement since the start of the current inflation period (results/cycles/rates.csv), so the
    map resets after every event and errors from the dike steps do not accumulate. Right: the
    series at the uplift centre with a moving cursor."""
    from PIL import Image
    d = cubes["dec"]
    sub = d.isel(**dict(zip(("lat", "lon"), viz.cropped(d, viz.ZOOM))))
    t_all = pd.to_datetime(d.time.values)
    since = pd.Timestamp(cfg["cycles"]["since"])
    starts = pd.read_csv(path(cfg, "results") / "cycles" / "rates.csv", parse_dates=["start"]).start
    starts = np.sort(starts[starts >= since].values)
    ks = np.where(t_all >= since)[0]
    up_all = sub["up"].values
    mask = sub["mask"].values > 0
    ref = []                                              # epoch index of the current period start
    for k in ks:
        s0 = starts[starts <= t_all[k]]
        s0 = s0[-1] if len(s0) else t_all[ks[0]]
        ref.append(int(np.argmax(t_all >= s0)))
    c = cfg["sites"]["svartsengi_uplift_centre"]
    cs = viz.window_series(d, "up", c["lat"], c["lon"], 1)
    cs = cs[cs.index >= since]
    cs = cs - cs.iloc[0]
    t = t_all[ks]
    ev = viz.load_events(cfg)
    sund = ev[(ev.location == "Sundhnukur") & ev.type.isin(["dike", "eruption"])].date.unique()
    p0 = pd.read_csv(path(cfg, "results") / "cycles" / "pause_rates.csv", parse_dates=["window_start"]).window_start.min()

    fig = plt.figure(figsize=(11.6, 5.0), dpi=100, facecolor="white")
    ax = fig.add_axes([0.08, 0.27, 0.36, 0.64])
    cax = fig.add_axes([0.09, 0.15, 0.34, 0.035])
    tax = fig.add_axes([0.56, 0.16, 0.42, 0.72])
    mf.background(ax, cfg, d)
    im = ax.imshow(np.full(mask.shape, np.nan), extent=viz.extent(sub), cmap=cmc.vik, vmin=-lim, vmax=lim,
                   interpolation="nearest", zorder=1)
    ax.plot(c["lon"], c["lat"], "+", color=viz.INK, ms=13, mew=2, zorder=6)
    ax.set_xlim(*viz.ZOOM["lon"])
    ax.set_ylim(*viz.ZOOM["lat"])
    deg_axes(ax, dx=0.15, dy=0.05)
    title = ax.set_title("", loc="left", fontsize=20, fontweight="bold")
    cb = fig.colorbar(im, cax=cax, orientation="horizontal", extend="both")
    cb.set_label("Uplift since the last event (mm)")
    x1 = t[-1] + pd.Timedelta(days=20)
    tax.axvspan(p0, x1, color="#e9eff7", lw=0, zorder=0)
    for e in sund:
        tax.axvline(e, color=viz.EVENT_COLOURS["Sundhnukur"], lw=1.0, alpha=0.45, zorder=1)
    tax.plot(cs.index, cs.values, "-", lw=1.6, color=viz.INK, zorder=3)
    cur = tax.axvline(t[0], color=viz.ASC, lw=1.5, zorder=4)
    dot, = tax.plot([t[0]], [0], "o", ms=5, color=viz.ASC, zorder=5)
    tax.text(p0 + pd.Timedelta(days=10), 0.97, "pause", transform=tax.get_xaxis_transform(), va="top",
             fontsize=16, color=viz.INK2)
    tax.set_title("Vertical at the uplift centre (+)", loc="left")
    tax.set_ylabel("mm")
    tax.set_xlim(t[0] - pd.Timedelta(days=10), x1)
    tax.xaxis.set_major_locator(matplotlib.dates.MonthLocator(bymonth=[1, 7]))
    tax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%b\n%Y"))
    tax.grid(**GRID)

    def grab(n):
        k = ks[n]
        im.set_data(np.where(mask, up_all[k] - up_all[ref[n]], np.nan))
        title.set_text(f"{t_all[k]:%d %b %Y}")
        cur.set_xdata([t_all[k], t_all[k]])
        dot.set_data([t_all[k]], [cs.iloc[n]])
        fig.canvas.draw()
        return Image.fromarray(np.asarray(fig.canvas.buffer_rgba())[..., :3].copy())

    # one shared palette without dithering, so unchanged pixels stay identical and the GIF stays small
    probe = [grab(n) for n in (0, len(ks) // 3, 2 * len(ks) // 3, len(ks) - 1)]
    mosaic = Image.new("RGB", (probe[0].width, probe[0].height * len(probe)))
    for n, p in enumerate(probe):
        mosaic.paste(p, (0, n * p.height))
    pal = mosaic.quantize(colors=255, method=Image.Quantize.MEDIANCUT)
    imgs = [grab(n).quantize(palette=pal, dither=Image.Dither.NONE) for n in range(len(ks))]
    cols = np.array(imgs[0].getpalette()).reshape(-1, 3)
    cols[(cols >= 245).all(1)] = 255                              # near white back to pure white (slide background)
    for im_ in imgs:
        im_.putpalette(cols.ravel().tolist())
    dur = [int(1000 / fps)] * (len(imgs) - 1) + [2500]           # hold the last frame
    imgs[0].save(out / "anim.gif", save_all=True, append_images=imgs[1:], duration=dur, loop=0, disposal=1)
    imgs[-1].convert("RGB").save(out / "anim_last.png")         # poster frame for the PDF
    plt.close(fig)
    print(f"  anim.gif ({len(ks)} frames, ±{lim:.0f} mm)", flush=True)


FIGS = {"events": fig_events, "locmap": fig_locmap,
        "anim": fig_anim, "study_area": fig_study_area, "maps": fig_maps, "centre": fig_centre,
        "episodes": fig_episodes, "gnss": fig_gnss, "sksh": fig_sksh, "rates": fig_rates, "pattern": fig_pattern}


def main() -> int:
    cfg = load_config()
    out = path(cfg, "figures") / "slides"
    out.mkdir(parents=True, exist_ok=True)
    cubes = viz.open_cubes(cfg)
    for n in sys.argv[1:] or list(FIGS):
        FIGS[n](cfg, cubes, out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
