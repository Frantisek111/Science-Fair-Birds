"""A shared, zero-based 24 fps clock for the Windows Blender projects."""
from dataclasses import dataclass
from pathlib import Path
import json


FPS = 24
RATE = 48000
SAMPLES = RATE // FPS
SIZE = (3840, 1608)
LENGTH = 110
TITLE = "THE HIDDEN HOURS"
QUESTION = "At what time of day do birds visit a bird feeder most frequently?"
# Shot 12 uses the shorter question specified for the return to this feeder.
END_QUESTION = "At what time of day do birds visit the feeder most frequently?"
AUTHOR = "František Bajgar"
OUTDOOR = {"01", "02", "03", "04", "05", "06", "07", "10a", "10c", "10e", "10f", "12"}
BIRD = OUTDOOR - {"01", "02", "10f"}
# Start in seconds, board name, internal cuts, actions in absolute seconds.
BOARD = {
    "01": (0, "Garden", (), {}),
    "02": (7, "Bamboo", (10.45,), {}),
    "03": (13, "Watch", (), {}),
    "04": (18, "Launch", (), {"launch": 18.86}),
    "05": (24, "Contact", (28.18,), {"contact": 27.0}),
    "06": (30, "Feed", (32.12, 35.33), {"bite": 33.25}),
    "07": (38, "Record", (40.25,), {"capture": 43.07}),
    "08": (44, "Notice", (), {"notice": 44.68, "tap": 49.05}),
    "09": (51, "Enter", (54.55, 58.2), {"key": 56.16}),
    "10a": (62, "Morning", (), {}),
    "10b": (64.5, "Message", (), {"notice": 64.93, "tap": 65.98}),
    "10c": (66.5, "Noon", (), {}),
    "10d": (69.5, "Row", (), {"key": 70.53}),
    "10e": (71.5, "Afternoon", (), {}),
    "10f": (74.5, "Dusk", (), {}),
    "11": (77, "Hours", (80.07,), {}),
    "12": (91, "Return", (101.65,), {"depart": 98.42, "title": 102.2}),
}


def smooth(value):
    a = max(0.0, min(1.0, value))
    return a*a*(3-2*a)


def plan(seconds=LENGTH, start_sample=0, snap=None):
    """Translate the storyboard to whole frames. Never retime the recording."""
    frames = round(seconds*FPS)
    if frames < 90*FPS or frames > 120*FPS:
        raise ValueError("Choose a passage between 90 and 120 seconds")

    def at(sec, radius):
        target = round(sec*frames/LENGTH)
        return int(snap(target, radius)) if snap else target

    starts = [0]+[at(start, 6 if start < 62 or start >= 77 else 4)
                  for start, *_ in list(BOARD.values())[1:]]+[frames]
    items = []
    for (name, (_, label, cuts, cues)), a, b in zip(BOARD.items(), starts, starts[1:]):
        events = {key: at(value, 12 if key == "contact" else 4)-a
                  for key, value in cues.items()}
        items.append(dict(id=name, label=label, start=a, n=b-a, events=events,
                          cuts=[at(t, 3)-a for t in cuts]))
    result = dict(fps=FPS, frames=frames, rate=RATE, start_sample=int(start_sample), scenes=items)
    validate(result)
    return result


def validate(edit):
    if (edit["fps"], edit["rate"]) != (FPS, RATE):
        raise ValueError("The camera, voice and mix need 24 fps and 48 kHz")
    if type(edit["start_sample"]) is not int or edit["start_sample"] < 0:
        raise ValueError("The source time must be a nonnegative sample index")
    ids = [row["id"] for row in edit["scenes"]]
    if ids != list(BOARD):
        raise ValueError("Shot order differs from the production board")
    expected = 0
    for item in edit["scenes"]:
        n, sid = item["n"], item["id"]
        if item["start"] != expected or type(n) is not int or n < 24:
            raise ValueError(f"{sid} needs a continuous frame range")
        cuts = item["cuts"]
        if sorted(set(cuts)) != cuts or len(cuts) != len(BOARD[sid][2]):
            raise ValueError(f"{sid} has an unexpected camera cut")
        if set(item["events"]) != set(BOARD[sid][3]):
            raise ValueError(f"{sid} has an unexpected action map")
        for offset in [*cuts, *item["events"].values()]:
            if type(offset) is not int or not 0 < offset < n-1:
                raise ValueError(f"{sid} has a marker outside the shot")
        if sid == "05" and not (24 <= item["events"]["contact"] < cuts[0]-7):
            raise ValueError("The toe contact needs room before the wide recovery")
        expected += n
    if expected != edit["frames"] or not 90*FPS <= expected <= 120*FPS:
        raise ValueError("The edit and the sum of its scenes disagree")


def read(path):
    data = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    validate(data)
    return data


@dataclass
class Shot:
    id: str
    label: str
    start: int
    n: int
    cuts: tuple
    events: dict
    fps: int = FPS
    photo: object = None
    data: object = None

    @property
    def shot(self):
        return int(self.id[:2])

    @property
    def contact(self):
        return self.events.get("contact", self.n//2)

    def event(self, name):
        return self.events[name]

    def u(self, i):
        return min(1.0, max(0.0, i/(self.n-1)))

    def day(self, i):
        a, b = {"01": (.035, .105), "02": (.105, .135), "03": (.135, .15),
                "10a": (.07, .27), "10c": (.36, .57), "10e": (.61, .8),
                "10f": (.82, .96), "12": (.93, 1.)}.get(self.id, (.15, .15))
        return a + (b-a)*smooth(self.u(i))

    def segment(self, i):
        a = 0
        for k, b in enumerate((*self.cuts, self.n)):
            if a <= i < b:
                return k, (i-a)/max(1, b-a-1)
            a = b
        raise IndexError(i)

    def type_box(self, i):
        # Unit gate. The large sweep of the near wing arrives from below.
        if self.id == "04":
            return (.064, .705, .462, .931)
        if self.id == "05":
            if i < self.cuts[0]:
                return (.061, .574, .423, .838)
            return (.063, .664, .396, .922)
        return None

    def sharp(self, i):
        return (i in (0, self.n-1) or i in self.cuts or i+1 in self.cuts
                or i in self.events.values())


def scene(edit, name):
    row = next(item for item in edit["scenes"] if item["id"] == name)
    return Shot(**{**row, "cuts": tuple(row["cuts"])})


def markers(edit):
    for item in edit["scenes"]:
        start = item["start"]
        yield start, item["id"]+" | "+item["label"]
        for j, offset in enumerate(item["cuts"], 2):
            yield start+offset, f"{item['id']} | {item['label']} {j}"
        for key, offset in item["events"].items():
            yield start+offset, key.capitalize()
