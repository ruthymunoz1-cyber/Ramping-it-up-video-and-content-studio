#!/usr/bin/env python3
"""Lip-sync QA — measures whether a talking-head clip's mouth tracks its audio.
Method (from the Two Colleagues benchmark brief): find REAL silent windows in the
audio with ffmpeg silencedetect, then measure mouth openness in the video frames
inside each window. PASS = mouth closed/neutral through the pause. FAIL = mouth
held open through a measured pause.

Usage: python3 lipsync_qa.py clip.mp4 [more.mp4 ...] --model face_landmarker.task
Needs: ffmpeg, python3, mediapipe, opencv-python-headless, numpy.
Model: https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task
"""
import re, subprocess, sys, argparse
import cv2, numpy as np
import mediapipe as mp
from mediapipe.tasks import python as mpp
from mediapipe.tasks.python import vision

def pauses(path, noise="-30dB", d=0.05, min_len=0.4):
    r = subprocess.run(["ffmpeg", "-i", path, "-af", f"silencedetect=noise={noise}:d={d}", "-f", "null", "-"], capture_output=True, text=True)
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r.stderr)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r.stderr)]
    return [(a, b) for a, b in zip(st, en) if b - a >= min_len and a > 0.15]

def openness_series(path, model):
    lm = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
        base_options=mpp.BaseOptions(model_asset_path=model), running_mode=vision.RunningMode.VIDEO,
        output_face_blendshapes=True, num_faces=1))
    cap = cv2.VideoCapture(path); fps = cap.get(cv2.CAP_PROP_FPS) or 24; out = []; i = 0
    while True:
        ok, fr = cap.read()
        if not ok: break
        res = lm.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)), int(i * 1000 / fps))
        if res.face_blendshapes:
            bs = {c.category_name: c.score for c in res.face_blendshapes[0]}
            out.append((i / fps, bs.get("jawOpen", 0.0)))
        else: out.append((i / fps, None))
        i += 1
    return out, fps

def grade(path, model, open_thr=0.12):
    series, fps = openness_series(path, model); wins = pauses(path)
    rep = {"clip": path, "pauses": []}; worst = "PASS"
    for a, b in wins:
        vals = [v for t, v in series if v is not None and a + 0.12 <= t <= b - 0.08]
        if not vals: continue
        frac_open = float(np.mean([v > open_thr for v in vals]))
        mean = float(np.mean(vals))
        verdict = "FAIL" if (frac_open > 0.6 or mean > 0.14) else ("BORDERLINE" if (frac_open > 0.25 or mean > 0.06) else "PASS")
        rep["pauses"].append({"window": (round(a, 2), round(b, 2)), "mean_jawOpen": round(float(np.mean(vals)), 3), "pct_frames_open": round(100 * frac_open), "verdict": verdict})
        if verdict == "FAIL": worst = "FAIL"
        elif verdict == "BORDERLINE" and worst == "PASS": worst = "BORDERLINE"
    rep["overall"] = worst if rep["pauses"] else "NO-PAUSE (nothing to test)"
    return rep

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("clips", nargs="+"); ap.add_argument("--model", required=True); a = ap.parse_args()
    for c in a.clips:
        r = grade(c, a.model); print(f"{c}: {r['overall']}")
        for p in r["pauses"]: print("   pause", p["window"], "jawOpen mean", p["mean_jawOpen"], f"{p['pct_frames_open']}% frames open ->", p["verdict"])
