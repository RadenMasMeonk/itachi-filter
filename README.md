# Karasu Bunshin Camera Filter

A real-time webcam filter inspired by Itachi's crow clone technique: trigger a dissolve into a flock of crows and make yourself vanish from the camera. You can trigger it with the keyboard or with a hand seal gesture.

## Features

- **Looping background** — after a 5-second countdown, record 5 seconds of video in memory for continuous playback while hidden.
- **Crow dissolve** — your silhouette breaks apart into particles and flying crows.
- **Hand seal trigger** — hold a two-finger seal (or bring two index fingertips together) to trigger or return, no keyboard needed.
- **Ghost mode** — optionally hide your silhouette without capturing a background first.
- **Clean HUD** — hide all on-screen text for recording or OBS.

## Requirements

- Python 3.10+
- A webcam
- Dependencies in `requirements.txt`: `opencv-contrib-python`, `numpy`, `mediapipe`

The models `hand_landmarker.task` and `selfie.tflite` are bundled in this repository.

## Installation

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # macOS / Linux
pip install -r requirements.txt
```

## Usage

```bash
python main.py
```

Optional flags:

| Flag | Description |
| --- | --- |
| `--camera 0` | Select camera device index (default `0`). |
| `--no-hands` | Disable hand tracking and use the keyboard only. |
| `--ghost` | Hide your silhouette using selfie segmentation, no background capture needed. |
| `--clean` | Hide all on-screen text (useful for OBS). |

### Keyboard controls

| Key | Action |
| --- | --- |
| `B` | Start the countdown and stay out of view until the preview appears. This also exits ghost mode. |
| `Enter` | Use the captured empty room as the background (preview mode). |
| `Space` | Toggle the crow dissolve effect (vanish / return). |
| `C` | Toggle the HUD text on/off. |
| `Q` / `Esc` | Quit. |

### Typical flow

1. Run `python main.py`.
2. Press `B` and step out of view during the 5-second countdown. Stay out for the next 5 seconds of recording.
3. Return once the video preview starts. Press `Enter` to accept the loop or `B` to retry.
4. Press `Space` to vanish into crows; press `Space` again to return.

### Hand seal gesture

When hand tracking is active (default), you can trigger the same effect without touching the keyboard:

- Raise your index and middle fingers together (or bring the index fingertips of both hands close together).
- Hold the seal for about 80% of the hold timer.
- The effect fires; release the seal to return.

The HUD shows hand detection status and hold progress.

### Ghost mode

```bash
python main.py --ghost
```

Ghost mode segments your body and blends it into a softened, shadowy background, so you can create the disappearing effect without an empty-room snapshot. The background updates continuously while the effect is idle.

## Windows release

Double-click `Karasu-Ghost.exe` to start Ghost Mode without capturing a
background. Press C to hide controls for OBS. Build this edition with
`.\build.ps1 -Ghost` and upload the matching EXE and SHA-256 file from `dist`.

Download `Karasu.exe` from Releases. Double-click for manual background capture
or run `.\Karasu.exe --ghost --clean` in PowerShell for OBS. Both models are
bundled. OBS is separate and only needed for virtual camera output.

To rebuild from the repository root using PowerShell on Windows:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-build.txt
.\build.ps1
```

The script runs both models on a blank frame without opening the webcam.
Attach `dist/Karasu.exe` and `dist/Karasu.exe.sha256` to the release.
To verify a download, compare `(Get-FileHash .\Karasu.exe).Hash` with
the hash in the checksum file.

## Running tests

```bash
python -m unittest test_scene.py test_hands.py
```

## Project structure

| File | Purpose |
| --- | --- |
| `main.py` | Entry point: camera loop, CLI flags, HUD. |
| `camera.py` | Camera opening and frame reading. |
| `scene.py` | Effect state machine and background/effect lifecycle. |
| `effects.py` | Dissolve particle system and crow rendering. |
| `hand_tracker.py` | MediaPipe hand landmark detection, seal recognition, hold logic. |
| `ghost.py` | Selfie segmentation silhouette hider. |
| `test_scene.py`, `test_hands.py` | Unit tests. |
| `hand_landmarker.task`, `selfie.tflite` | MediaPipe models. |
