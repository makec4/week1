#!/usr/bin/env python3
"""Edit Timeline.

Reads clips.csv, checks the edit, and draws the timeline as a PBM strip.

Run from the project directory:

    python3 timeline.py
"""

import csv

CLIPS_FILE = "clips.csv"
OUT_CSV = "timeline.csv"
OUT_TXT = "timeline.txt"
OUT_PBM = "timeline.pbm"

STRIP_WIDTH = 240
STRIP_HEIGHT = 20


def parse_time(stamp):
    """'01:05' -> 65.  A timestamp is text: split it, then convert."""
    parts = stamp.strip().split(":")
    if len(parts) != 2:
        raise ValueError("bad timestamp: %r" % stamp)
    minutes = int(parts[0])
    seconds = int(parts[1])
    if minutes < 0 or seconds < 0 or seconds >= 60:
        raise ValueError("bad timestamp: %r" % stamp)
    return minutes * 60 + seconds


def format_time(total):
    """65 -> '01:05'.  // gives the minutes, % gives the rest."""
    return "%02d:%02d" % (total // 60, total % 60)


def read_clips(path):
    """Read clips.csv and convert each timestamp once, right here."""
    clips = []
    with open(path, newline="") as handle:
        reader = csv.reader(handle)
        header = next(reader)
        if header[:3] != ["clip", "start", "end"]:
            raise ValueError("clips.csv must start with clip,start,end")
        for line_no, row in enumerate(reader, start=2):
            if not row or not row[0].strip():
                continue
            start_text = row[1].strip()
            end_text = row[2].strip()
            start_s = parse_time(start_text)
            end_s = parse_time(end_text)
            clips.append({
                "number": len(clips) + 1,
                "line": line_no,
                "name": row[0].strip(),
                "start": start_text,
                "end": end_text,
                "start_s": start_s,
                "end_s": end_s,
                "length": end_s - start_s,
            })
    return clips


def print_clips(clips):
    print("Reading %s" % CLIPS_FILE)
    for clip in clips:
        print(" %d  %-14s %7s %7s   = %3d s .. %3d s   length %2d s" % (
            clip["number"], clip["name"], clip["start"], clip["end"],
            clip["start_s"], clip["end_s"], clip["length"]))


def fit_check(clips):
    """Compare every end with the next start.  Never stop at the first problem."""
    problems = []
    for i in range(len(clips) - 1):
        left = clips[i]
        right = clips[i + 1]
        difference = right["start_s"] - left["end_s"]
        if difference > 0:
            kind, amount = "gap", difference
        elif difference < 0:
            kind, amount = "overlap", -difference
        else:
            kind, amount = "ok", 0
        problems.append({
            "left": left,
            "right": right,
            "kind": kind,
            "amount": amount,
        })
    return problems


def print_fit(problems):
    print("\nFit check")
    for problem in problems:
        if problem["kind"] == "ok":
            text = "ok"
        else:
            text = "%s %d s" % (problem["kind"], problem["amount"])
        print("  clip %d -> %d: %s" % (
            problem["left"]["number"], problem["right"]["number"], text))


def totals(clips, problems):
    """Add everything up with loops, never with sum()."""
    total = 0
    for clip in clips:
        total += clip["length"]

    gaps = 0
    overlaps = 0
    for problem in problems:
        if problem["kind"] == "gap":
            gaps += problem["amount"]
        elif problem["kind"] == "overlap":
            overlaps += problem["amount"]

    first = clips[0]["start_s"]
    last = clips[0]["end_s"]
    for clip in clips:
        if clip["start_s"] < first:
            first = clip["start_s"]
        if clip["end_s"] > last:
            last = clip["end_s"]
    span = last - first

    used = 100.0 * total / span if span > 0 else 0.0
    return total, gaps, overlaps, span, used


def print_totals(clips, problems, total, gaps, overlaps, span, used):
    broken = 0
    for problem in problems:
        if problem["kind"] != "ok":
            broken += 1
    print("\n%d clips, %d problems, %d s unused, %d s doubled" % (
        len(clips), broken, gaps, overlaps))
    print("Total length: %s (%d s)" % (format_time(total), total))
    print("Timeline span: %s (%d s)" % (format_time(span), span))
    print("Used: %.1f%%" % used)
    print("Check: %d s of clips + %d s of gaps - %d s of overlap = %d s span" % (
        total, gaps, overlaps, total + gaps - overlaps))


def build_strip(clips, origin, span, width=STRIP_WIDTH):
    """One block per clip, scaled by 240 / span; gaps stay empty."""
    scale = width / span if span > 0 else 0
    row = [0] * width
    starts = []
    for clip in clips:
        x0 = int((clip["start_s"] - origin) * scale + 0.5)
        x1 = int((clip["end_s"] - origin) * scale + 0.5)
        if x1 <= x0:
            x1 = x0 + 1              # never let a short clip disappear
        if x0 < 0:
            x0 = 0
        if x1 > width:
            x1 = width
        for x in range(x0, x1):
            row[x] = 1
        starts.append(x0)

    for i in range(1, len(starts)):
        x = starts[i]
        if 0 < x < width and row[x] == 1 and row[x - 1] == 1:
            row[x - 1] = 0           # one white pixel between two blocks
    return row, scale


def build_picture(row, width=STRIP_WIDTH, height=STRIP_HEIGHT):
    """A 240x20 PBM grid: the strip is a band in the middle."""
    picture = []
    for y in range(height):
        if 2 <= y < height - 2:
            picture.append(row[:])
        else:
            picture.append([0] * width)
    return picture


def print_strip(picture):
    print("\n%d x %d strip (one row shown, # = block, . = empty):" % (
        len(picture[0]), len(picture)))
    middle = picture[len(picture) // 2]
    print("".join("#" if pixel else "." for pixel in middle))


def write_pbm(path, picture):
    with open(path, "w") as handle:
        handle.write("P1\n")
        handle.write("%d %d\n" % (len(picture[0]), len(picture)))
        for line in picture:
            handle.write(" ".join(str(pixel) for pixel in line) + "\n")


def write_timeline_csv(path, clips):
    with open(path, "w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["clip", "start", "end", "length", "start_s", "end_s"])
        for clip in clips:
            writer.writerow([
                clip["name"], clip["start"], clip["end"],
                clip["length"], clip["start_s"], clip["end_s"],
            ])


def write_timeline_txt(path, clips, problems, total, gaps, overlaps, span, used):
    lines = []
    lines.append("EDIT TIMELINE")
    lines.append("")
    lines.append("%-3s %-14s %7s %7s %8s" % (
        "#", "clip", "start", "end", "length"))
    lines.append("%-3s %-14s %7s %7s %8s" % (
        "-", "----", "-----", "---", "------"))
    for clip in clips:
        lines.append("%-3d %-14s %7s %7s %6d s" % (
            clip["number"], clip["name"], clip["start"],
            clip["end"], clip["length"]))

    lines.append("")
    lines.append("Problems")
    broken = 0
    for problem in problems:
        if problem["kind"] == "ok":
            continue
        broken += 1
        lines.append("  clip %d -> %d: %s %d s  (%s and %s)" % (
            problem["left"]["number"], problem["right"]["number"],
            problem["kind"], problem["amount"],
            problem["left"]["name"], problem["right"]["name"]))
    if broken == 0:
        lines.append("  none")

    lines.append("")
    lines.append("Total length: %s (%d s)" % (format_time(total), total))
    lines.append("Timeline span: %s (%d s)" % (format_time(span), span))
    lines.append("Gaps: %d s, overlaps: %d s, used: %.1f%%" % (
        gaps, overlaps, used))

    with open(path, "w") as handle:
        handle.write("\n".join(lines) + "\n")


def read_back_csv(path):
    rows = 0
    total = 0
    with open(path, newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            rows += 1
            total += int(row["length"])
    print("\nRead back %s: %d rows, total length %s (%d s)" % (
        path, rows, format_time(total), total))


def main():
    clips = read_clips(CLIPS_FILE)
    print_clips(clips)

    for clip in clips:
        if clip["length"] == 0:
            print("  warning: %s is zero seconds long" % clip["name"])

    problems = fit_check(clips)
    print_fit(problems)

    total, gaps, overlaps, span, used = totals(clips, problems)
    print_totals(clips, problems, total, gaps, overlaps, span, used)

    origin = clips[0]["start_s"]
    row, scale = build_strip(clips, origin, span)
    picture = build_picture(row)
    print_strip(picture)
    print("Scale: %d pixels / %d s = %.3f pixels per second" % (
        STRIP_WIDTH, span, scale))

    write_pbm(OUT_PBM, picture)
    write_timeline_csv(OUT_CSV, clips)
    write_timeline_txt(OUT_TXT, clips, problems, total, gaps, overlaps, span, used)
    read_back_csv(OUT_CSV)

    print("\nWrote %s, %s, %s" % (OUT_CSV, OUT_TXT, OUT_PBM))


if __name__ == "__main__":
    main()
