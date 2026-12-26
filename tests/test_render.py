#!/usr/bin/env python3
"""Runs the renderer through every style, slide type and failure mode. Usage: python3 tests/test_render.py"""
import json, os, subprocess, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = os.path.join(ROOT, "skills", "swipe-studio", "scripts", "render.py")
sys.path.insert(0, os.path.dirname(R))
import render  # noqa: E402

EX = json.load(open(os.path.join(ROOT, "examples", "study.json")))
fails = 0


def run(spec, expect):
    global fails
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "s.json")
        json.dump(spec, open(p, "w"))
        r = subprocess.run([sys.executable, "-I", R, p, os.path.join(d, "out")], capture_output=True, text=True)
        ok = r.returncode == expect
        print(("PASS" if ok else "FAIL"), spec.get("_name", ""), "exit", r.returncode)
        if not ok:
            fails += 1
            print(r.stdout)
        return d, r


for st in render.STYLES:
    for fmt in render.FORMATS:
        s = dict(EX, style=st, format=fmt, _name=f"{st}/{fmt}")
        run(s, 0)
run(dict(EX, style="nope", _name="unknown style"), 2)
run(dict(EX, slides=[{"type": "banana"}], _name="unknown type"), 2)
run(dict(EX, slides=[{"type": "cover"}], _name="missing field"), 2)
long = "word " * 400
run(dict(EX, slides=[{"type": "cover", "title": "Hi"}, {"type": "point", "title": "T", "body": long}, {"type": "cta", "title": "Bye"}], _name="overflow is caught"), 1)
run(dict(EX, accent="#FFF6CC", style="clean-corporate", _name="low-contrast accent is caught"), 1)
run(dict(EX, background="#777777", fg="#888888", _name="low-contrast text is caught"), 1)
print("ALL PASSED" if not fails else f"{fails} FAILED")
sys.exit(1 if fails else 0)
