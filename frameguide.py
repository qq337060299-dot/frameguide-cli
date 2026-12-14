"""Create transparent safe-area guides for video and LED layouts."""
import argparse
import json
import re
import sys
from fractions import Fraction
from pathlib import Path
from xml.etree.ElementTree import Element, SubElement, tostring


def dimensions(value):
    pieces = re.fullmatch(r"([1-9][0-9]{0,4})[xX]([1-9][0-9]{0,4})", value)
    if not pieces:
        raise argparse.ArgumentTypeError("size must be WIDTHxHEIGHT, e.g. 3840x2160")
    return tuple(map(int, pieces.groups()))


def percent(value):
    if not re.fullmatch(r"[0-9]{1,2}(?:\.[0-9]{1,3})?", value):
        raise argparse.ArgumentTypeError("use a percentage from 0 to 49.999")
    result = Fraction(value)
    if result >= 50:
        raise argparse.ArgumentTypeError("each inset must be less than 50 percent")
    return result


def inset(size, p):
    amount = size * p / 100
    return (amount.numerator + amount.denominator - 1) // amount.denominator


def bounds(width, height, horizontal, vertical):
    x, y = inset(width, horizontal), inset(height, vertical)
    if width - 2 * x < 1 or height - 2 * y < 1:
        raise ValueError("insets leave no drawable area at this resolution")
    return {"x": x, "y": y, "width": width - 2 * x, "height": height - 2 * y}


def svg(width, height, box, thirds=False, center=False, stroke="#00E5FF"):
    root = Element("svg", {"xmlns": "http://www.w3.org/2000/svg",
                           "width": str(width), "height": str(height),
                           "viewBox": "0 0 {} {}".format(width, height)})
    group = SubElement(root, "g", {"fill": "none", "stroke": stroke,
                                   "stroke-width": str(max(1, round(min(width, height) / 720)))})
    SubElement(group, "rect", {k: str(v) for k, v in box.items()})
    x, y, w, h = (box[k] for k in ("x", "y", "width", "height"))

    def line(x1, y1, x2, y2):
        SubElement(group, "line", {name: format(val, ".6f").rstrip("0").rstrip(".")
                                  for name, val in zip(("x1", "y1", "x2", "y2"), (x1, y1, x2, y2))})
    if thirds:
        for n in (1, 2):
            px, py = x + w * n / 3, y + h * n / 3
            line(px, y, px, y + h)
            line(x, py, x + w, py)
    if center:
        cx, cy = width / 2, height / 2
        r = min(width, height) / 40
        line(cx - r, cy, cx + r, cy)
        line(cx, cy - r, cx, cy + r)
    return tostring(root, encoding="unicode") + "\n"


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--size", required=True, type=dimensions)
    p.add_argument("--inset-x", type=percent, default=Fraction(5), metavar="PERCENT")
    p.add_argument("--inset-y", type=percent, default=Fraction(5), metavar="PERCENT")
    p.add_argument("--color", default="#00E5FF", metavar="#RRGGBB")
    p.add_argument("--thirds", action="store_true")
    p.add_argument("--center", action="store_true")
    p.add_argument("--output", type=Path, metavar="FILE.svg",
                   help="write a new file; omit to print SVG to stdout")
    p.add_argument("--json", action="store_true", help="print only the safe-area coordinates")
    a = p.parse_args(argv)
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", a.color):
        p.error("color must be #RRGGBB")
    if a.json and a.output:
        p.error("--json cannot be used with --output")
    if a.output and a.output.suffix.lower() != ".svg":
        p.error("output filename must end in .svg")
    try:
        w, h = a.size
        box = bounds(w, h, a.inset_x, a.inset_y)
        if a.json:
            print(json.dumps({"canvas": {"width": w, "height": h}, "safe_area": box}))
        else:
            content = svg(w, h, box, a.thirds, a.center, a.color)
            if a.output:
                with a.output.open("x", encoding="utf-8", newline="\n") as stream:
                    stream.write(content)
            else:
                sys.stdout.write(content)
    except (OSError, ValueError) as exc:
        print("frameguide: {}".format(exc), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
