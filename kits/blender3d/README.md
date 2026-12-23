# Real 3D Reels with Blender

`car.py` builds and films a robot car (chassis, TT motors, wheels, battery, L293D driver, Uno, HC-SR04, room, toy blocks) with Blender's Python package. `cap.py` adds captions, part labels, the faint TESTIT mark and the end card.

    uv venv --python 3.13 v && uv pip install --python v/bin/python bpy pillow
    v/bin/python car.py an 144 256 2 0 662 6      # tiny preview of the motion, about a minute
    v/bin/python car.py proj                      # label positions
    v/bin/python car.py fin 576 1024 10 0 662 1   # final frames, about 90 min on 4 cores: run in the background, it resumes
    v/bin/python cap.py fin cap 0 738 1           # then ffmpeg at 24 fps with music

Too slow for the scheduled posts; make these by hand. Never reuse the same film: change the story and the build.

`aud.py` cuts a narration (`vo.mp3`) into lines, places each on its scene and dips the music under it. An AI voice needs `is_ai_generated: true` when posting. The scheduled posts stay without a voice.

## The story recipe (works in the flat 2D kit too)

Learned from a viral robot-arm video the owner likes (2026-12-23). Take the idea, never its scenes or words.
1. Second 0: the simplest version, half built, parts flying in. "put X on Y and you get a Z."
2. Straight away: it fails, and you see it fail.
3. Fix it with ONE part. That fix shows the next problem. Repeat 4 to 6 times, 2 to 3 seconds each.
4. The same object stays on screen and grows. Short captions, one or two coloured words, small part labels.
5. End with the finished thing working, and call back the first line.
