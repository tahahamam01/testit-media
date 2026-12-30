# Real 3D Reels with Blender

`car.py` builds and films a robot car (chassis, TT motors, wheels, battery, L293D driver, Uno, HC-SR04, room, toy blocks) with Blender's Python package. `cap.py` adds captions, part labels, the faint TESTIT mark and the end card.

    uv venv --python 3.13 v && uv pip install --python v/bin/python bpy pillow
    v/bin/python car.py an 144 256 2 0 662 6      # tiny preview of the motion, about a minute
    v/bin/python car.py proj                      # label positions
    v/bin/python car.py fin 576 1024 10 0 662 1   # final frames, about 90 min on 4 cores: run in the background, it resumes
    v/bin/python cap.py fin cap 0 738 1           # then ffmpeg at 24 fps with music

## Making a new film in a scheduled run (15 to 20 seconds)

- Work in a copy outside the repo. Keep from `car.py`: the materials, the helpers (box, cyl, ball, text, wire), the lights, the render settings, `look()`, `snap()`, `bump()`. Replace: the object between "the car" and "the room", the room colours and props, and all of `pose(t)`. Set `END`. In `cap.py` replace `CAP`, every 662 and the end-card frame.
- NEVER reuse the robot car film. New machine, new room colours, new story each time (robot arm, line follower, automatic door, plant waterer, parking gate, fan, radar, alarm, traffic light, walking robot...).
- Write the voice first, then time `pose(t)` to it. See kits/voice.
- Check stills of 6 moments, then a tiny preview of the motion, before the real render.
- Time 3 real frames first. Total render must stay under about 70 minutes (480 frames at 8 s each on 4 cores). If it is slower, use fewer samples or a smaller size. Run it in the background and wait for it; it resumes if it stops.
- If Blender won't install or the film doesn't look good, tell the same story with kits/fullscreen instead, with the voice.

`aud.py` cuts a narration (`vo.mp3`) into lines, places each on its scene and dips the music under it. An AI voice needs `is_ai_generated: true` when posting. For new films use kits/voice/mix.py.

## The story recipe (works in the flat 2D kit too)

Learned from a viral robot-arm video the owner likes (2026-12-23). Take the idea, never its scenes or words.
1. Second 0: the simplest version, half built, parts flying in. "put X on Y and you get a Z."
2. Straight away: it fails, and you see it fail.
3. Fix it with ONE part. That fix shows the next problem. Repeat 4 to 6 times, 2 to 3 seconds each.
4. The same object stays on screen and grows. Short captions, one or two coloured words, small part labels.
5. End with the finished thing working, and call back the first line.

`example-plant.py` + `example-plant-cap.py` are a second film (reel-thirsty-plant.mp4, 331 frames, about 35 min on 4 cores): a potted sunflower that droops and rises (`plant(w,sway,t)`), a drawn pot face (`face()`), glass, water, pump, tube, window with hills. Same usage as car.py / cap.py. Trap: clamp `snap()` with max(0, ...) for things that land on a surface, or they sink into it. Track 280 is now used.

`example-solar.py` + `example-solar-cap.py` are a third film (reel-solar-tracker.mp4, 346 frames, about 30 min on 4 cores as two processes with split frame ranges): a solar panel on a tilted axle (`panA(t)`), a toy sun that really lights the scene (`sunA(t)`), wires that follow a moving part (`setw()`), a battery with a face and charge bars, a desert. Captions sit in the sky (y 262) so they don't cover the machine. Trap: the last lines overwrite the names S, H, R, a, b, so don't use them for scene constants. Track 303 is now used.

`example-boat.py` + `example-boat-cap.py` are a fourth film (reel-air-boat.mp4, 326 frames, about 50 min on 4 cores as two processes with 2 threads each): an air boat in a bathtub, water with ripples and wake (`hgt(x,y,t)`), a foam trail, a boat that follows a path (`path(s)`), air streaks that bend at the rudder, a duck that watches. Denoiser prefilter FAST and quality BALANCED save about 25% per frame with no visible loss. Track 291 is now used.

`example-lighthouse.py` + `example-lighthouse-cap.py` are a fifth film (reel-lighthouse.mp4, 351 frames, about 37 min on 4 cores as four processes with TH=1, each taking every 4th frame): a lighthouse with a face, a rotating hood around a fixed lamp, a see-through light beam (`beam()`), a bumpy sea made only with the material, day and night (`day(t)` changes sky, lights, sea and sensor value), a small ship on a path. Trap: the last lines overwrite `a`, `b`, `st`, `o`, `H`. Track 318 is now used.

`example-snow-plough.py` + `example-snow-plough-cap.py` are a sixth film (reel-snow-plough.mp4, 298 frames, about 37 min on 4 cores as four processes with TH=1, each taking every 4th frame): an orange truck with a face, a blade on a hinge with a servo and link, a snow surface recomputed every frame with numpy (`RF`, front position `fr`, pile `pile`), a village of `house()` and `pine()`, an ice cream van. Trap: snow deeper than about .55 hides the blade. Track 340 is now used.

`example-crane.py` + `example-crane-cap.py` are a seventh film (reel-harbour-crane.mp4, 326 frames at 720x1280 and 12 samples, about 48 min on 4 cores as four processes with TH=1, each taking every 4th frame): a red crane with a fixed face and a turning head (`phi(t)`), a hanging hook with sway (`Lc(t)`, `sway(t)`), containers, a ship with a face, a gull. Traps: bumpy water speckles at the horizon, so a green strip hides it; the `proj` part no longer overwrites `R`. Track 364 is now used.

`example-drawbridge.py` + `example-drawbridge-cap.py` are an eighth film (reel-drawbridge.mp4, 341 frames at 720x1280 and 12 samples, about 45 min on 4 cores as four processes with TH=1, each taking every 4th frame): a yellow bridge tower with a face, a leaf on a hinge (`ang(t)`), a boat that comes toward the camera (`sy(t)`), a reverse shot from upstream for the sensor, sound rings, a frog, a car. Track 1029 is now used.

`example-lawn-mower.py` + `example-lawn-mower-cap.py` are a ninth film (reel-lawn-mower.mp4, 341 frames at 648x1152 and 10 samples, about 45 min on 4 cores as four processes with TH=1, each taking every 4th frame): a cyan mower with a face, real grass as one numpy mesh that grows and gets cut (`grass(t)`, `cutT()`), a mower that drives by speed and heading (`run()`), flowers with faces (`flower()`), a snail. Traps: `keys()` returns the first value before the first knot, so start speed lists at 0; keep the MP4 under 20 MB for jsDelivr (crf 23). Track 530 is now used.

`example-ferris-wheel.py` + `example-ferris-wheel-cap.py` are a tenth film (reel-ferris-wheel.mp4, 341 frames at 648x1152 and 10 samples, about 28 min on 4 cores as four processes with TH=1, each taking every 4th frame): a pink base with a face, a turning wheel (`TB` holds angle, speed and cabin swing), six animals in cabins, striped tents (`tent()`), day to night (`SKY`, `n`), a mouse that jumps on a button. Traps: clamp the cabin swing inside the integration, or it winds up and stays tilted; the watermark sits at y 1715 so it doesn't cross the face, dark by day and white by night. Track 780 is now used.

`example-car-wash.py` + `example-car-wash-cap.py` are an eleventh film (reel-car-wash.mp4, 341 frames at 648x1152 and 10 samples, about 35 min on 4 cores as four processes with TH=1, each taking every 4th frame): a blue gate with a face, spinning brushes (`brush()`), a car with a face, mud and foam (`dirty`), water as one numpy mesh of drops (`setwater()`, times in `ON`, `OFF`, `ON2`), a duck that gets angry. Trap: for close shots raise the look target so the sign stays under the caption. Track 1077 is now used.

`example-elevator.py` + `example-elevator-cap.py` are a twelfth film (reel-toy-elevator.mp4, 341 frames at 648x1152 and 10 samples, about 50 min on 4 cores as four processes with TH=1, each taking every 4th frame): a cutaway doll house with three rooms, a cabin with a face (`zc(t)` is its height), a pig, a cat whose head follows the cabin, a winch and boards on the roof (`RG`), a limit switch whose lever is pressed by a red flag. Trap: the pig is scaled to .86 inside the cabin, or its ears poke through the roof. Track 1180 is now used.

`example-garage.py` + `example-garage-cap.py` are a thirteenth film (reel-toy-garage.mp4, 341 frames at 648x1152 and 8 samples, about 33 min on 4 cores as four processes with TH=1, each taking every 4th frame): a mint garage with a face whose sectional door is the mouth (`setdoor(q)`, 0 to 1), an open car, a frog with arms and a turning head, a rope winch, rain as one numpy mesh (`setrain()`), sunny to rainy sky (`sky(r)`). Trap: a box with bevel 0 next to bevelled ones shades like a bulge, give it .004. Track 1270 is now used.
