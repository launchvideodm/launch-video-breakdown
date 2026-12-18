# Launch Video Breakdown

A Codex skill for motion designers who want to study how a launch film works. Give it a local video and get an interactive HTML storyboard. Click a colored segment to replay a scene, step through a transition frame by frame, or search for a technique like rack focus.

**[Download the skill ZIP](https://github.com/launchvideodm/launch-video-breakdown/archive/refs/heads/main.zip)**

## Install

1. Extract the ZIP. Rename the folder containing `SKILL.md` to `launch-video-breakdown`.
2. Put that folder inside `.agents/skills/` in your project. The file should be at `.agents/skills/launch-video-breakdown/SKILL.md`.
3. Install Python 3.10 or newer and FFmpeg. Make sure both `ffmpeg` and `ffprobe` are on your PATH. Use Segoe UI or DejaVu Sans for the contact sheets.
4. From the skill folder, run `python -m pip install -r requirements.txt` in the Python environment Codex will use. Reopen the project in Codex.

## Try it

Place a video in your workspace and ask Codex:

> Use $launch-video-breakdown on Orbit.mp4. Break it down scene by scene and show me how the transitions work.

## What you get

- **index.html** — a browser viewer with a color-coded timeline, scene playback, waveform and downloadable stills.
- **board-01.jpg** and additional sheets for longer films — one representative frame per scene with timing and story role.
- **breakdown.json** — structured notes on shots, camera moves, on-screen text, sound cues and story structure.

The Python scripts measure frame timestamps and suggest cuts. Codex reviews the footage and writes the annotations. Smooth transitions can have approximate boundaries. Sound analysis depends on whether your agent can listen to the audio.

## Sharing a report

The viewer includes real footage and stills. For playback files of 90 MB or more, keep `playback.mp4` next to `index.html`. Check your rights to share the footage and keep working files such as `film.json` private because they contain local paths.
