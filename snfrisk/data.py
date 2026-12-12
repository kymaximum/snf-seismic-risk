"""Loaders for the public inputs."""
import csv
import re
import numpy as np
import pandas as pd

CCN = "CMS Certification Number (CCN)"


def load_cms(path):
    """California records from the CMS Nursing Home Provider Information file."""
    d = pd.read_csv(path, low_memory=False, dtype={CCN: str, "ZIP Code": str})
    ca = d[d["State"] == "CA"].copy()
    out = pd.DataFrame({
        "ccn": ca[CCN],
        "name": ca["Provider Name"],
        "address": ca["Provider Address"],
        "city": ca["City/Town"],
        "zip": ca["ZIP Code"].str[:5],
        # Four newly certified facilities have no bed count in this release; they stay in the
        # inventory with zero beds, so they count as facilities but add nothing to bed totals.
        "beds": ca["Number of Certified Beds"].fillna(0).astype(int),
        "hospital_based": ca["Provider Resides in Hospital"].eq("Y"),
        "cms_lat": ca["Latitude"].astype(float),
        "cms_lon": ca["Longitude"].astype(float),
    })
    return out.sort_values("ccn").reset_index(drop=True)


def load_geocodes(path):
    """Census batch geocoder output: one row per CCN with match status and coordinates."""
    rows = []
    for r in csv.reader(open(path, newline="")):
        if not r:
            continue
        lon = lat = np.nan
        if len(r) > 5 and r[5]:
            lon, lat = (float(v) for v in r[5].split(","))
        rows.append({"ccn": r[0], "geo_status": r[2], "geo_match": r[3] if len(r) > 3 else "",
                     "geo_lat": lat, "geo_lon": lon})
    return pd.DataFrame(rows)


def build_inventory(cms, geo):
    """Use the geocoded coordinate where the address matched, the CMS coordinate otherwise."""
    m = cms.merge(geo, on="ccn", how="left")
    ok = m["geo_status"].eq("Match")
    m["lat"] = np.where(ok, m["geo_lat"], m["cms_lat"])
    m["lon"] = np.where(ok, m["geo_lon"], m["cms_lon"])
    m["coord_source"] = np.where(ok, "census_geocoder", "cms")
    m["geo_match"] = m["geo_match"].fillna("")
    return m[["ccn", "name", "address", "city", "zip", "beds", "hospital_based",
              "lat", "lon", "coord_source", "geo_match", "cms_lat", "cms_lon"]]


def load_hazard_grid(path, bbox=(-125.0, -113.5, 32.0, 42.5)):
    """NSHM gridded hazard curves (lon, lat, then one column per PGA level) inside a bounding box."""
    lo0, lo1, la0, la1 = bbox
    parts = [c[(c.lon >= lo0) & (c.lon <= lo1) & (c.lat >= la0) & (c.lat <= la1)]
             for c in pd.read_csv(path, chunksize=200_000)]
    g = pd.concat(parts)
    levels = np.array([float(c) for c in g.columns[2:]])
    lons, lats = np.sort(g.lon.unique()), np.sort(g.lat.unique())
    full = pd.MultiIndex.from_product([lats, lons])
    rates = g.set_index(["lat", "lon"]).reindex(full).to_numpy().reshape(len(lats), len(lons), -1)
    return lons, lats, levels, rates


def read_shakemap(path):
    """ShakeMap grid.xml or uncertainty.xml -> (DataFrame of fields, grid specification dict)."""
    s = open(path).read()
    cols = [n for _, n in re.findall(r'<grid_field index="(\d+)" name="(\w+)"', s)]
    body = s[s.index("<grid_data>") + 11:s.index("</grid_data>")]
    df = pd.DataFrame(np.array(body.split(), float).reshape(-1, len(cols)), columns=cols)
    spec = dict(re.findall(r'(\w+)="([^"]+)"', re.search(r"<grid_specification[^>]+>", s).group(0)))
    spec = {k: (int(v) if k in ("nlon", "nlat") else float(v)) for k, v in spec.items()}
    return df, spec


def in_footprint(spec, lon, lat):
    return ((lon >= spec["lon_min"]) & (lon <= spec["lon_max"])
            & (lat >= spec["lat_min"]) & (lat <= spec["lat_max"]))


def sample_shakemap(df, spec, column, lon, lat):
    """Bilinear interpolation of one ShakeMap field at points (grid rows run north to south)."""
    nlon, nlat = spec["nlon"], spec["nlat"]
    a = df[column].to_numpy().reshape(nlat, nlon)
    x = (np.asarray(lon) - spec["lon_min"]) / (spec["lon_max"] - spec["lon_min"]) * (nlon - 1)
    y = (spec["lat_max"] - np.asarray(lat)) / (spec["lat_max"] - spec["lat_min"]) * (nlat - 1)
    ix = np.clip(np.floor(x).astype(int), 0, nlon - 2)
    iy = np.clip(np.floor(y).astype(int), 0, nlat - 2)
    tx, ty = x - ix, y - iy
    return ((1 - tx) * (1 - ty) * a[iy, ix] + tx * (1 - ty) * a[iy, ix + 1]
            + (1 - tx) * ty * a[iy + 1, ix] + tx * ty * a[iy + 1, ix + 1])
