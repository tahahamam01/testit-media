# Desk ad kit
A motion-graphics TESTIT ad playing on a real, tracked desk monitor (first one: reels/reel-desk-ad.mp4).

Work in a copy outside the repo. Do not commit the stock clip, music or frames.
1. `curl -L -A "Mozilla/5.0" -o desk.mp4 https://assets.mixkit.co/videos/13209/13209-720.mp4` (quad.npy = screen corners for this clip, 363 frames at 30fps).
2. Get a Mixkit music track; find its beat period and a strong downbeat. Set `P` in anim.html to the seconds per beat, so scene changes (every 4 beats) land on the kicks. First ad: track 282, P=0.3948, start 13.0s.
3. Edit the scenes in `draw(t)` in anim.html (b = beat number). New story every time: other parts, code and words, keep the brand look.
4. `mkdir fr; for w in 0 1 2 3; do NODE_PATH=$(npm root -g) node ren.cjs $w 4 <frames> & done; wait`
5. Edit the two captions in cap.cjs and run it.
6. In comp.py set N (at most 363) and .3948 to your values. Run ranges in parallel: `python3 comp.py 0 89`, `89 178`, ... giving segNNN.mp4.
7. Concat the segments, add music (loudnorm I=-15, fade out), check a contact sheet.
