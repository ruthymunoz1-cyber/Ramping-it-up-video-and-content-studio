#!/usr/bin/env python3
"""Continuity QA for talking-head / scene clips (Two Colleagues and similar).

Checks two things against REFERENCE pictures:
  1. ROOM   - does the clip still look like the locked master room?
              (ORB feature matching + colour palette similarity)
  2. PEOPLE - is each character's face still the same person?
              (ArcFace-style embedding cosine similarity, InsightFace "buffalo_s"
               recognition net, run with onnxruntime; faces found with MediaPipe)

This is a screening aid, not a judge: it flags clips worth a human look.
Stylised / AI faces score lower than real photos, so calibrate with --face
references taken from your own approved portraits (see docs/continuity-kit.md).

  pip install mediapipe opencv-python-headless numpy onnxruntime
  # models (download once):
  #   face_landmarker.task  https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task
  #   w600k_mbf.onnx        inside https://github.com/deepinsight/insightface/releases/download/v0.7/buffalo_s.zip
  python3 continuity_qa.py --landmarker face_landmarker.task --recog w600k_mbf.onnx \
      --room master.png --face maria=maria.png --face james=james.png clip1.mp4 clip2.mp4
"""
import argparse, os, sys
import numpy as np, cv2

ARC = np.array([[38.2946, 51.6963], [73.5318, 51.5014], [56.0252, 71.7366],
                [41.5493, 92.3655], [70.7299, 92.2041]], dtype=np.float32)


def load_image(path):
    im = cv2.imread(path)
    if im is None:  # webp etc.
        from PIL import Image
        im = cv2.cvtColor(np.array(Image.open(path).convert("RGB")), cv2.COLOR_RGB2BGR)
    return im


def frames_of(path, n):
    if path.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
        return [load_image(path)]
    cap = cv2.VideoCapture(path); total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)) or 1
    out = []
    for i in np.linspace(0, max(total - 1, 0), n + 2)[1:-1]:
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(i)); ok, f = cap.read()
        if ok: out.append(f)
    cap.release(); return out


class Faces:
    def __init__(self, landmarker, recog):
        import mediapipe as mp, onnxruntime as ort
        from mediapipe.tasks import python as mpp
        from mediapipe.tasks.python import vision
        self.mp = mp
        self.lm = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
            base_options=mpp.BaseOptions(model_asset_path=landmarker), num_faces=4))
        self.net = ort.InferenceSession(recog, providers=["CPUExecutionProvider"])
        self.inp = self.net.get_inputs()[0].name

    def embeddings(self, bgr):
        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
        res = self.lm.detect(self.mp.Image(image_format=self.mp.ImageFormat.SRGB, data=rgb))
        h, w = bgr.shape[:2]; embs = []
        for lms in res.face_landmarks:
            pt = lambda i: np.array([lms[i].x * w, lms[i].y * h], dtype=np.float32)
            if len(lms) > 473: le, re = pt(473), pt(468)  # iris centres (subject's left/right)
            else: le, re = pt(263), pt(33)
            # ArcFace order: viewer-left eye first
            e1, e2 = (re, le) if re[0] < le[0] else (le, re)
            m1, m2 = (pt(61), pt(291)) if pt(61)[0] < pt(291)[0] else (pt(291), pt(61))
            src = np.stack([e1, e2, pt(1), m1, m2])
            M, _ = cv2.estimateAffinePartial2D(src, ARC, method=cv2.LMEDS)
            if M is None: continue
            crop = cv2.warpAffine(bgr, M, (112, 112), borderValue=0)
            x = ((cv2.cvtColor(crop, cv2.COLOR_BGR2RGB).astype(np.float32) - 127.5) / 127.5).transpose(2, 0, 1)[None]
            v = self.net.run(None, {self.inp: x})[0][0]; embs.append(v / (np.linalg.norm(v) + 1e-9))
        return embs


def room_score(master, frame):
    """0..1. Mix of local-feature agreement and colour-palette similarity."""
    g1, g2 = [cv2.cvtColor(cv2.resize(i, (640, int(640 * i.shape[0] / i.shape[1]))), cv2.COLOR_BGR2GRAY) for i in (master, frame)]
    orb = cv2.ORB_create(1500); k1, d1 = orb.detectAndCompute(g1, None); k2, d2 = orb.detectAndCompute(g2, None)
    inl = 0
    if d1 is not None and d2 is not None and len(k1) > 8 and len(k2) > 8:
        good = [m for m, n in cv2.BFMatcher(cv2.NORM_HAMMING).knnMatch(d1, d2, k=2) if m.distance < 0.75 * n.distance] \
            if len(k2) > 2 else []
        if len(good) >= 8:
            H, mask = cv2.findHomography(np.float32([k1[m.queryIdx].pt for m in good]), np.float32([k2[m.trainIdx].pt for m in good]), cv2.RANSAC, 5.0)
            inl = int(mask.sum()) if mask is not None else 0
    feat = min(inl / 40.0, 1.0)
    hs = []
    for im in (master, frame):
        hsv = cv2.cvtColor(cv2.resize(im, (320, 180)), cv2.COLOR_BGR2HSV)
        hh = cv2.calcHist([hsv], [0, 1], None, [18, 8], [0, 180, 0, 256]); hs.append(cv2.normalize(hh, hh).flatten())
    pal = max(0.0, cv2.compareHist(hs[0].astype("float32"), hs[1].astype("float32"), cv2.HISTCMP_CORREL))
    return 0.5 * feat + 0.5 * pal, inl, pal


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("clips", nargs="+"); ap.add_argument("--landmarker", required=True); ap.add_argument("--recog", required=True)
    ap.add_argument("--room", help="locked master room picture"); ap.add_argument("--face", action="append", default=[], help="name=reference_portrait (repeatable)")
    ap.add_argument("--expect", default="", help="comma list of characters that must appear, e.g. maria,james"); ap.add_argument("--frames", type=int, default=6); ap.add_argument("--room-pass", type=float, default=0.55); ap.add_argument("--room-warn", type=float, default=0.40)
    ap.add_argument("--face-pass", type=float, default=0.45); ap.add_argument("--face-warn", type=float, default=0.30)
    a = ap.parse_args()
    F = Faces(a.landmarker, a.recog); master = load_image(a.room) if a.room else None; refs = {}
    for spec in a.face:
        name, path = spec.split("=", 1); e = F.embeddings(load_image(path))
        if not e: sys.exit(f"No face found in reference for {name}: {path}")
        refs[name] = e[0]
    print(f"{'clip':34} {'room':>6}  {'who (best match)':22} {'faceSim':>7}  verdict")
    for c in a.clips:
        fr = frames_of(c, a.frames); rs, best, seen = [], [], set()
        for f in fr:
            if master is not None: rs.append(room_score(master, f)[0])
            for e in F.embeddings(f):
                sims = {n: float(e @ r) for n, r in refs.items()}
                if not sims: continue
                n, v = max(sims.items(), key=lambda kv: kv[1]); best.append(v)
                if v >= a.face_warn: seen.add(n)
        room = float(np.median(rs)) if rs else None
        face = float(np.median(best)) if best else None
        flags = []
        if room is not None: flags.append("FAIL" if room < a.room_warn else "WARN" if room < a.room_pass else "PASS")
        if face is not None: flags.append("FAIL" if face < a.face_warn else "WARN" if face < a.face_pass else "PASS")
        missing = [n for n in (a.expect.split(",") if a.expect else []) if n and n not in seen]
        if missing: flags.append("FAIL")
        verdict = "FAIL" if "FAIL" in flags else "WARN" if "WARN" in flags else "PASS" if flags else "n/a"
        who = ",".join(sorted(seen)) or ("no match" if best else "no face")
        if missing: who += f" (missing {','.join(missing)})"
        print(f"{os.path.basename(c)[:34]:34} {('%.2f' % room) if room is not None else '  -':>6}  {who[:22]:22} {('%.2f' % face) if face is not None else '   -':>7}  {verdict}")

if __name__ == "__main__":
    main()
