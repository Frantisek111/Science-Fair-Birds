"""Local feeder visits for the phone, spreadsheet and hourly count.

The film uses example() only. For a later private review, read_csv(path)
accepts a UTF-8 table with id,date,time,species and local YYYY-MM-DD dates.
It preserves the original rows and returns a separate, non-demo dataset.
One row means one visit. Missing observation coverage cannot be inferred
from an empty bin.
"""
import csv
from datetime import date
from pathlib import Path
import re


_FIELDS = ("id", "date", "time", "species")
_FOCUS = ("first", "later", "noon", "late")
_MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def _when(row, number, demo):
    """Parse local wall time without reference to the PC's locale or zone."""
    stamp, clock = row["date"], row["time"]
    try:
        if demo:
            day, month = stamp.split(" ")
            if not re.fullmatch("[0-9]{2}", day):
                raise ValueError
            # Yearless display dates all belong to one illustrative year.
            visit = date(2000, _MONTHS.index(month) + 1, int(day))
        else:
            visit = date.fromisoformat(stamp)
            if visit.isoformat() != stamp:
                raise ValueError
    except ValueError:
        raise ValueError(f"Check the calendar date in visit {number}") from None
    if not re.fullmatch(r"(?:[01][0-9]|2[0-3]):[0-5][0-9](?::[0-5][0-9])?", clock):
        raise ValueError(f"Check the local time in visit {number}")
    if demo and len(clock) != 5:
        raise ValueError("Illustrative timestamps use HH:MM")
    return visit, int(clock[:2]), int(clock[3:5]), int(clock[6:] or 0)


def _counts(rows, demo):
    if not isinstance(rows, list) or not rows:
        raise ValueError("Expected a nonempty list of visits")
    counts = [0] * 24
    seen = set()
    previous = None
    for i, row in enumerate(rows, 1):
        if not isinstance(row, dict) or set(row) != set(_FIELDS):
            raise ValueError(f"Check the four fields in visit {i}")
        for field in _FIELDS:
            value = row[field]
            if (not isinstance(value, str) or not value or value != value.strip()
                    or not value.isprintable()):
                raise ValueError(f"Check {field} in visit {i}")
        key = row["id"]
        if key in seen or (demo and key != f"A{i:03d}"):
            raise ValueError(f"Check the unique visit ID in row {i}")
        seen.add(key)
        when = _when(row, i, demo)
        # Two distinct visits may have been recorded within the same minute.
        if previous is not None and when < previous:
            raise ValueError(f"Visits are out of chronological order at row {i}")
        counts[when[1]] += 1
        previous = when
    return counts


def _dataset(rows, demo, focus):
    if type(demo) is not bool:
        raise ValueError("Specify whether these are demonstration data")
    counts = _counts(rows, demo)
    if not isinstance(focus, dict):
        raise ValueError("Expected a mapping of featured visits")
    if demo or focus:
        if set(focus) != set(_FOCUS):
            raise ValueError("Check the four featured visit names")
        last = -1
        for name in _FOCUS:
            index = focus[name]
            if type(index) is not int or not last < index < len(rows):
                raise ValueError(f"Check the row index for the {name} visit")
            last = index
    if demo:
        day = rows[focus["first"]]["date"]
        if any(rows[i]["date"] != day or rows[i]["species"] != "Eurasian robin"
               for i in focus.values()):
            raise ValueError("The illustrated robin visits must share one date")
    return dict(demonstration=demo, rows=rows, counts=counts, focus=focus)


def validate(data):
    """Reject malformed or stale records, including a correct total in wrong bins."""
    if not isinstance(data, dict):
        raise ValueError("Expected a visit dataset")
    checked = _dataset(data.get("rows"), data.get("demonstration"), data.get("focus"))
    counts = data.get("counts")
    if (not isinstance(counts, list) or len(counts) != 24
            or any(type(n) is not int or n < 0 for n in counts)
            or sum(counts) != len(data["rows"]) or counts != checked["counts"]):
        raise ValueError("The 24 hourly counts must account for every visit exactly once")
    return data


def example():
    """Fresh fictional rows on each call. There is deliberately no winner."""
    days = (
        ("08 Jan", ("07:56", "08:41", "11:35")),
        ("09 Jan", ("08:18", "09:44", "12:21", "14:12", "15:04")),
        ("10 Jan", ("08:06", "10:37", "12:49", "16:02")),
        ("11 Jan", ("09:10", "12:16", "13:27", "14:53")),
        ("12 Jan", ("08:59", "10:17", "12:08", "15:26")),
    )
    rows = []
    for day, times in days:
        for clock in times:
            rows.append(dict(id=f"A{len(rows)+1:03d}", date=day, time=clock,
                             species="Eurasian robin"))
    focus = dict(zip(_FOCUS, range(len(rows)-4, len(rows))))
    return _dataset(rows, True, focus)


def read_csv(path):
    """Load a separate private table for review, never append it to the example.

    Dates must already be local ISO dates. Times use HH:MM or HH:MM:SS.
    No automatic sorting, deduplication, species substitution or featured
    visits. A later edit can set focus indices explicitly and validate again.
    """
    try:
        with Path(path).open("r", encoding="utf-8-sig", newline="") as stream:
            reader = csv.DictReader(stream, strict=True)
            if tuple(reader.fieldnames or ()) != _FIELDS:
                raise ValueError("Use CSV columns id,date,time,species in that order")
            rows = list(reader)
    except (csv.Error, UnicodeError):
        raise ValueError("Check the CSV quoting and UTF-8 encoding") from None
    except OSError:
        raise OSError("Cannot read the private visits file") from None
    return _dataset(rows, False, {})
