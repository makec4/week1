#!/usr/bin/env python3
"""check.py - reads the files timeline.py produced, not the code.

Run it in the project directory:

    python3 check.py
"""

import csv
import os

failures = 0


def check(name, ok, detail=""):
    global failures
    if not ok:
        failures += 1
    line = "%s  %s" % ("PASS" if ok else "FAIL", name)
    if detail:
        line += "  (%s)" % detail
    print(line)


def parse_time(stamp):
    parts = stamp.strip().split(":")
    return int(parts[0]) * 60 + int(parts[1])


def read_clips():
    clips = []
    with open("clips.csv", newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            clips.append({
                "name": row["clip"].strip(),
                "start": parse_time(row["start"]),
                "end": parse_time(row["end"]),
            })
    return clips


def runs_of_one(row):
    runs = []
    width = 0
    for pixel in row:
        if pixel == 1:
            width += 1
        elif width:
            runs.append(width)
            width = 0
    if width:
        runs.append(width)
    return runs


def main():
    if not os.path.exists("clips.csv"):
        check("clips.csv exists", False)
        print("\n1 check(s) failed")
        return 1

    check("clips.csv exists", True)
    clips = read_clips()
    check("clips.csv has eight clips", len(clips) == 8, "%d found" % len(clips))

    durations = 0
    shortest = None
    for clip in clips:
        length = clip["end"] - clip["start"]
        durations += length
        if shortest is None or length < shortest:
            shortest = length
    check("every clip ends after it starts", shortest is not None and shortest >= 0)
    check("clips.csv has a one-second clip", shortest == 1)

    gaps = 0
    overlaps = 0
    problems = 0
    for i in range(len(clips) - 1):
        difference = clips[i + 1]["start"] - clips[i]["end"]
        if difference > 0:
            gaps += difference
            problems += 1
        elif difference < 0:
            overlaps += -difference
            problems += 1
    check("clips.csv has a gap and an overlap", gaps > 0 and overlaps > 0,
          "%d s gap, %d s overlap" % (gaps, overlaps))

    first = clips[0]["start"]
    last = clips[0]["end"]
    for clip in clips:
        if clip["start"] < first:
            first = clip["start"]
        if clip["end"] > last:
            last = clip["end"]
    span = last - first
    check("durations + gaps - overlaps = span",
          durations + gaps - overlaps == span,
          "%d + %d - %d = %d" % (durations, gaps, overlaps, span))

    header = []
    rows = []
    if os.path.exists("timeline.csv"):
        with open("timeline.csv", newline="") as handle:
            reader = csv.reader(handle)
            header = next(reader)
            for row in reader:
                rows.append(row)
    check("timeline.csv has the required header",
          header == ["clip", "start", "end", "length", "start_s", "end_s"])
    check("timeline.csv has one row per clip", len(rows) == len(clips),
          "%d rows" % len(rows))

    csv_ok = len(rows) == len(clips)
    csv_total = 0
    for i, row in enumerate(rows):
        if len(row) < 6:
            csv_ok = False
            break
        start_s = parse_time(row[1])
        end_s = parse_time(row[2])
        length = int(row[3])
        csv_total += length
        if (row[0] != clips[i]["name"] or start_s != int(row[4])
                or end_s != int(row[5]) or length != end_s - start_s):
            csv_ok = False
    check("timeline.csv seconds and lengths agree with clips.csv", csv_ok)
    check("total length read back from timeline.csv matches",
          csv_total == durations, "%d s" % csv_total)

    width = 0
    height = 0
    pixels = []
    if os.path.exists("timeline.pbm"):
        with open("timeline.pbm") as handle:
            tokens = handle.read().split()
        if len(tokens) >= 3 and tokens[0] == "P1":
            width = int(tokens[1])
            height = int(tokens[2])
            pixels = [int(token) for token in tokens[3:]]
    check("timeline.pbm header is P1 240 20",
          width == 240 and height == 20, "%d x %d" % (width, height))
    check("timeline.pbm has 240 * 20 binary pixels",
          len(pixels) == 240 * 20 and all(p in (0, 1) for p in pixels),
          "%d pixels" % len(pixels))

    middle = pixels[10 * 240:11 * 240] if len(pixels) >= 11 * 240 else []
    runs = runs_of_one(middle)
    check("the strip has one block per clip", len(runs) >= len(clips),
          "%d blocks" % len(runs))
    check("the smallest block is visible and clearly the smallest",
          bool(runs) and min(runs) >= 1 and max(runs) >= 10 * min(runs),
          "smallest %d px, biggest %d px" % (
              min(runs) if runs else 0, max(runs) if runs else 0))

    report = ""
    if os.path.exists("timeline.txt"):
        with open("timeline.txt") as handle:
            report = handle.read()
    check("timeline.txt exists", bool(report))
    check("timeline.txt reports the gap and the overlap",
          ("gap %d s" % gaps) in report and ("overlap %d s" % overlaps) in report)

    notes = ""
    if os.path.exists("notes.md"):
        with open("notes.md", encoding="utf-8") as handle:
            notes = handle.read()
    check("notes.md has the timestamp section",
          "## The New Thing – a timestamp is not a number" in notes)
    check("notes.md has the strip section",
          "## The New Thing – scaling to a strip" in notes)

    print("")
    if failures:
        print("%d check(s) failed" % failures)
        return 1
    print("all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
