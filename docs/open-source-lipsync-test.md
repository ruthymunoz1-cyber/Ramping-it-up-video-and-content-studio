# Open-source lip-sync test (InfiniteTalk on a rented GPU)

**Goal:** see if a free, open model can match the quality bar in the Two Colleagues
benchmark brief (clip m7 = pass, m6 = fail) at far lower cost than fal OmniHuman
(~$0.63 per clip). This is a TEST of 3 clips: m6 (the one that failed), m7 (the
one that passed), m4 (borderline).

**Model:** InfiniteTalk (MeiGen-AI) — audio-driven talking video from a still + audio.
Code and weights are Apache 2.0 (commercial use allowed). It builds on Wan 2.1 (Apache 2.0).
Honest unknowns: nobody has proven it beats OmniHuman on *these* faces; that is what the test shows.
The README's audio encoder is a Chinese-trained wav2vec2; English should work but check lip sync.

**Expected cost of the whole test:** roughly $1–$5 of GPU rental, mostly the time spent
setting up. Prices change; RunPod listed A100 around $1.4–$2.2/hr and RTX 4090 around $0.34–$1.15/hr
(varies by page and tier — check the live page). Per-second billing; always STOP the pod when done.
Setup (downloading ~60+ GB of model files) is the slow part; it costs rental time but is done once.

## Ruthy's steps (one at a time)
1. Make an account at runpod.io and add $10 credit. (That caps your risk.)
2. Click **Pods → Deploy**. Pick a GPU with **80 GB** memory (A100 80GB or H100). Template: **RunPod PyTorch**. Disk: **150 GB**. Deploy.
3. When it shows Running, click **Connect → Web Terminal** (or Jupyter terminal).
4. Paste these, one block at a time:

        git clone https://github.com/MeiGen-AI/InfiniteTalk && cd InfiniteTalk
        pip install torch==2.4.1 torchvision==0.19.1 torchaudio==2.4.1 --index-url https://download.pytorch.org/whl/cu121
        pip install -U xformers==0.0.28 --index-url https://download.pytorch.org/whl/cu121
        pip install misaki[en] ninja psutil packaging wheel flash_attn==2.7.4.post1
        pip install -r requirements.txt librosa
        apt-get update && apt-get install -y ffmpeg
        pip install "huggingface_hub[cli]"
        huggingface-cli download Wan-AI/Wan2.1-I2V-14B-480P --local-dir ./weights/Wan2.1-I2V-14B-480P
        huggingface-cli download TencentGameMate/chinese-wav2vec2-base --local-dir ./weights/chinese-wav2vec2-base
        huggingface-cli download TencentGameMate/chinese-wav2vec2-base model.safetensors --revision refs/pr/1 --local-dir ./weights/chinese-wav2vec2-base
        huggingface-cli download MeiGen-AI/InfiniteTalk --local-dir ./weights/InfiniteTalk

   (These are the commands from the InfiniteTalk README. If a step errors, copy the error to Claude.)
5. Upload the folder `tools/lipsync-test-pack` from this repo into `InfiniteTalk/` (drag into the Jupyter file panel, or `git clone` this repo and copy it).
6. Run one clip at a time, starting with m6:

        python generate_infinitetalk.py --ckpt_dir weights/Wan2.1-I2V-14B-480P \
          --wav2vec_dir weights/chinese-wav2vec2-base \
          --infinitetalk_dir weights/InfiniteTalk/single/infinitetalk.safetensors \
          --input_json lipsync-test-pack/m6.json --size infinitetalk-480 \
          --sample_steps 40 --mode streaming --motion_frame 9 --save_file out_m6

   Use `--size infinitetalk-720` for a sharper look. Add `--num_persistent_param_in_dit 0` if it runs out of memory.
   Tip from the README: raise audio guidance (3–5) for tighter lip sync.
7. Download the finished `out_m6.mp4`, `out_m7.mp4`, `out_m4.mp4`, then **STOP and DELETE the pod** (otherwise it keeps billing).
8. Give the three files to Claude. Claude grades them with `tools/lipsync_qa.py`
   (measured pause test) and compares side-by-side against the fal OmniHuman versions, plus the
   eye-color / face-drift / background checks the brief lists. You make the final call.

## Pass bar (from the brief)
Beat m6's failure and match m7: mouth closed through real pauses, no face morphing, steady background.
If it can't, it is not ready to replace OmniHuman, whatever the savings.
