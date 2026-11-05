#!/usr/bin/env python3
"""Saves real Verstappen lap data from OpenF1 and Jolpica into tools/data/."""
import datetime as dt, json, pathlib, time, urllib.error, urllib.parse, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent
API = "https://api.openf1.org/v1/"
JOLPICA = "https://api.jolpi.ca/ergast/f1/"
GAP_SECONDS = 0.5


def read_json(url):
    request = urllib.request.Request(url, headers={"User-Agent": "theme-wallpapers"})
    with urllib.request.urlopen(request, timeout=60) as reply:
        return json.load(reply)


def get(endpoint, query):
    url = API + endpoint + "?" + urllib.parse.urlencode(query, safe="<>=")
    for attempt in range(6):
        time.sleep(GAP_SECONDS * (attempt + 1) ** 2)
        try:
            return read_json(url)
        except urllib.error.HTTPError as error:
            if error.code != 429:
                raise
    raise RuntimeError(f"rate limited: {url}")


def stamp(moment):
    return moment.strftime("%Y-%m-%dT%H:%M:%S")


def fastest_lap(session_key, driver_number):
    session, driver = {"session_key": session_key}, {"driver_number": driver_number}
    laps = [l for l in get("laps", session | driver)
            if l.get("lap_duration") and not l.get("is_pit_out_lap")
            and all(l.get(f"duration_sector_{i}") for i in (1, 2, 3))]
    lap = min(laps, key=lambda l: l["lap_duration"])
    start = dt.datetime.fromisoformat(lap["date_start"])
    end = start + dt.timedelta(seconds=lap["lap_duration"])
    window = {"date>": stamp(start - dt.timedelta(seconds=1)), "date<": stamp(end + dt.timedelta(seconds=1))}
    seconds = lambda row: (dt.datetime.fromisoformat(row["date"]) - start).total_seconds()
    stint = next(s for s in get("stints", session | driver) if s["lap_start"] <= lap["lap_number"] <= (s["lap_end"] or 999))
    return {
        "lap_number": lap["lap_number"],
        "lap_duration": lap["lap_duration"],
        "sectors": [lap[f"duration_sector_{i}"] for i in (1, 2, 3)],
        "compound": stint["compound"],
        "location": sorted((seconds(r), r["x"], r["y"]) for r in get("location", session | driver | window)),
        "speed": sorted((seconds(r), r["speed"]) for r in get("car_data", session | driver | window)),
    }


def parse_laptime(text):
    minutes, seconds = text.split(":")
    return int(minutes) * 60 + float(seconds)


def race_positions(season, race):
    """Per-lap positions, for races older than OpenF1's coverage."""
    url = f"{JOLPICA}{season}/{race}/drivers/max_verstappen/laps.json?limit=100"
    laps = read_json(url)["MRData"]["RaceTable"]["Races"][0]["Laps"]
    return [(int(l["number"]), int(l["Timings"][0]["position"]), parse_laptime(l["Timings"][0]["time"])) for l in laps]


for entry in json.load(open(ROOT / "laps.json")):
    if "style" in entry:
        continue
    if entry.get("source") == "jolpica":
        positions = race_positions(entry["season"], entry["round"])
        trace = fastest_lap(entry["trace_session_key"], entry["driver"])
        number, position, duration = positions[-1]
        assert position == 1, "the final lap must end in the lead"
        record = {"lap_number": number, "lap_duration": duration, "sectors": None, "compound": None,
                  "location": trace["location"], "speed": None, "positions": positions, "trace_lap_duration": trace["lap_duration"]}
    else:
        record = fastest_lap(entry["session_key"], entry["driver"])
    json.dump(record, open(ROOT / "data" / f"{entry['slug']}.json", "w"))
    print(entry["slug"], record["lap_number"], record["lap_duration"], record["compound"], len(record["location"]))
