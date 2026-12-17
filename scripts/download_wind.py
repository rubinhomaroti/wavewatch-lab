from pathlib import Path
import requests

BASE = "https://nomads.ncep.noaa.gov/pub/data/nccf/com/gfs/prod"
DATE, CYCLE, HOUR = "20261217", "12", "006"
TARGETS = ["UGRD:10 m above ground", "VGRD:10 m above ground"]


def url_grib(date, cycle, hour):
    return f"{BASE}/gfs.{date}/{cycle}/atmos/gfs.t{cycle}z.pgrb2.0p25.f{hour}"


def read_index(url):
    resp = requests.get(url + ".idx", timeout=30)
    resp.raise_for_status()
    text = resp.text
    return [line.split(":") for line in text.strip().splitlines()]


def interval(index, target):
    print(f"Searching for {target} in index {len(index)} entries")
    for i, fields in enumerate(index):
        if len(fields) >= 5 and f"{fields[3]}:{fields[4]}" == target:
            print(f"Found {target} at index {i}: {fields}")
            start = int(fields[1])
            next = index[i + 1] if i + 1 < len(index) else None
            end = int(next[1]) - 1 if next else ""
            return start, end
    raise ValueError(f"{target} not found in index")


def download_chunk(url, start, end):
    resp = requests.get(url, headers={"Range": f"bytes={start}-{end}"}, timeout=60)
    resp.raise_for_status()
    return resp.content


def main():
    url = url_grib(DATE, CYCLE, HOUR)
    index = read_index(url)
    out = Path("data/wind_10m.grib2")
    with out.open("wb") as arquivo:
        for target in TARGETS:
            start, end = interval(index, target)
            print(f"{target}: bytes {start}-{end}")
            arquivo.write(download_chunk(url, start, end))
    total = requests.head(url, timeout=30).headers.get("Content-Length")
    print(f"Full file: {total} bytes | Slice: {out.stat().st_size} bytes")


if __name__ == "__main__":
    main()