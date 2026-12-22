# tools/

## lipsync_qa.py
Automated lip-sync check for talking-head clips, built from the Two Colleagues
benchmark brief (`restaurant-track/test-clip/video-studio-benchmark-brief.md`
in the Two-Colleagues-YouTube-Channel repo). Finds real silent windows with
ffmpeg silencedetect, measures mouth openness (MediaPipe face landmarker,
`jawOpen`) inside each window, and grades PASS / BORDERLINE / FAIL.

    pip install mediapipe opencv-python-headless numpy      # plus ffmpeg
    curl -O https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task
    python3 lipsync_qa.py --model face_landmarker.task clip1.mp4 clip2.mp4

Calibrated against the 16 graded recap clips: reproduces the brief's m7 PASS,
m6 FAIL, and m4/m5 BORDERLINE. Does not check identity drift or background
artifacts (still a human check).

## continuity_qa.py
Checks each clip against the locked room picture and approved character faces (face-recognition embeddings).
See `docs/continuity-kit/README.md` for setup, thresholds and the calibration run.
