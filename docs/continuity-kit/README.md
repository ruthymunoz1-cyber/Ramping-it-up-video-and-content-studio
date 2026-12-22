# Continuity kit (same room, same people, clip after clip)

Honest scope: nothing guarantees identical rooms and faces from a video model. This kit lowers the odds of drift and
catches drift before you spend lip-sync or editing time. Test any new video engine against the benchmark brief first.

## 1. Reference pictures (already approved in the Two-Colleagues repo)
`reference-board.jpg` collects them: room master (`location/rustic-master-wide-v1.png`), Maria and James approved faces and
the two in-room stills. Never describe the room or faces in words alone: feed the pictures.

## 2. Rules for every clip
1. **Start frame = a still from the locked room**, with that character in it. Not a text description.
2. **Attach references** (video tools accept a start frame, an end frame and several reference images): room master + the character's approved face.
3. **Chain shots**: when two clips are one scene, the second clip starts on the last frame of the first.
4. **Same camera sides every time**: Maria faces counter/window; James faces wine shelf/archway.
5. **Paste the same one-line description** (furniture, light, Maria's low bun and two studs per ear) into every prompt.
6. **Check before polishing**: run the checker below on every new clip; only PASS clips go on to lip-sync.

## 3. Checker: `tools/continuity_qa.py`
Room score (feature matching + palette against the master) and face match (face-recognition embedding against approved faces).

    pip install mediapipe opencv-python-headless numpy onnxruntime
    # models: face_landmarker.task (mediapipe URL in the script header) and w600k_mbf.onnx (inside buffalo_s.zip from the insightface v0.7 release)
    python3 tools/continuity_qa.py --landmarker face_landmarker.task --recog w600k_mbf.onnx \
      --room master.png --face maria=maria.png --face james=james.png --expect maria clip.mp4

Calibration on the repo's own material (Dec 22 2026): all 27 existing recap/outro clips PASS (room ~0.96; Maria 0.74-0.84, James 0.51-0.60);
James vs Maria faces score ~0.10; a different restaurant photo fails the room test (0.26). Defaults: room pass >= 0.55, warn >= 0.40;
face pass >= 0.45, warn >= 0.30. Not checked: hair/earring details, props moving, lighting mood (still a human look).

## 4. Next (needs a decision)
New camera angles of the room (counter close-up, door side) generated from the master with an image-edit model, then locked as
extra reference stills. Needs the master uploaded to the image tool; costs a few cents per angle.
