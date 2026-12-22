# Full-screen motion-graphics kit (the owner's favourite format)
1080x1920 animated TESTIT reels, no footage, no monitor. First one: reels/reel-servo-puzzle.mp4.

Work in a copy outside the repo; don't commit frames or music.
1. Pick a Mixkit track not used recently. Find the beat period and a strong downbeat. Set `P` in anim.html to seconds per beat; put scene changes on the kicks. First one: track 400, P=.4135, start 13.25s.
2. Rewrite the scenes in `draw(t)` (b = beat number). Reuse the helpers (slam text, circuit, wire, ring, magnifier, cursor, confetti, wordmark), but tell a NEW story with different parts, words, colours and scene order. Never repost the servo puzzle.
3. `mkdir fr; for w in 0 1 2 3; do NODE_PATH=$(npm root -g) node ren.cjs $w 4 <frames> & done; wait`
4. ffmpeg: frames at 30fps + music, loudnorm I=-15, fade out. Check a contact sheet for overlapping text.

What makes it engaging:
- Frame 0 already shows the problem and the hook. No logo intro.
- Give people a reason to stay: a puzzle, a countdown, a guess, a this-or-that, a payoff at about 10s.
- Something changes at least every second. Text is huge and at most about 4 words a line.
- Keep text between y=200 and y=1600 (Instagram's buttons cover the rest).
- End on the wordmark, testitlab.xyz and "comment TESTIT for the free Arduino guide".
- Be truthful: only show errors TESTIT really gives. They are E102 LED without resistor, E201 missing ground, E301 pin conflict, W101 floating input, E401 motor without a driver, E402-E405 and W401/W403 for L293D wiring. It does NOT detect a backwards LED. No made-up statistics.

`example-code-quiz.html` is a second example (reels/reel-code-quiz.mp4): code card, A/B/C options, countdown bar, glowing LED row. The owner wants 3 posts a day, so check the log for what already went out the same day.
