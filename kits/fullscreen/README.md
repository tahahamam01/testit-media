# Full-screen motion-graphics kit (the owner's favourite format)
1080x1920 animated TESTIT reels, no footage, no monitor. First one: reels/reel-servo-puzzle.mp4.

Work in a copy outside the repo; don't commit frames or music.
1. Pick a Mixkit track not used recently. Find the beat period and a strong downbeat. Set `P` in anim.html to seconds per beat; put scene changes on the kicks. First one: track 400, P=.4135, start 13.25s.
2. Rewrite the scenes in `draw(t)` (b = beat number). Reuse the helpers (slam text, circuit, wire, ring, magnifier, cursor, confetti, wordmark), but tell a NEW story with different parts, words, colours and scene order. Never repost the servo puzzle.
3. `mkdir fr; for w in 0 1 2 3; do NODE_PATH=$(npm root -g) node ren.cjs $w 4 <frames> & done; wait`
4. ffmpeg: frames at 30fps + music, loudnorm I=-15, fade out. Check a contact sheet for overlapping text.

## What works now (2026-12-31, 43 Reels since 12-27; newer than the section below, so it wins)
- Educational: 4 of 12 above 800 views. The winners explain one small thing everybody has seen: LED flat side 2051, why 1023 1195, breadboard gap 1172, capacitor stripe 841. One idea, shown huge from the first frame.
- Marketing: 3 of 8 above 1100: a choice or a picture people know (how many of these parts do you own 1258, which board would you pick 1243, LED graveyard 1138).
- Robot stories: 0 of 23 above 232.
- Update 2027-01-02 (the 20 Reels of 12-31 and 01-01): educational 6 of 12 above 900 (knob's three legs 1567, servo's three wires 1502, chip notch 1471, wire colours 1378, clear LED 1321, reset button 912). A visible feature of ONE part and "why?" works best. Marketing best 217, robot stories best 178.

## What works (numbers of 2026-12-26, 11:20 UTC)
Small samples, and the Reels of 12-25 were only 12 to 27 hours old. Trust the direction, not the exact numbers. Views per Reel:
- before 12-22 (screen recordings, UGC style, Ohm): 17 Reels, median 117, best 137.
- full-screen graphics WITHOUT voice (12-22, 12-23): 6 Reels, median 125, best 133. The graphics alone did not bring more views.
- WITH the voice (robot car, the 5 of 12-24, the 14 of 12-25): 20 Reels, median 271, six above 900. Never post without it.
- 12-25 by type: robot stories median 454 (7), educational 265 (4), marketing 159 (3).

Every Reel above 900 views had an average watch time of 6.4 s or more. No Reel with a skip rate above 65% got past 150 views. So the first second decides: make it better before anything else.

Make more:
- "This is a X. But it can't Y." with a thing everybody knows (arm 1302, train gate 1160, solar panel 975, robot car 1287).
- One small thing everybody has seen but can't explain, shown huge: led legs 1379, inside a breadboard 1332.
- Marketing as a picture you recognise yourself in: messy desk or clean tab 683 (21 likes, 9 saves, the best marketing Reel).

Make less:
- Marketing that opens with a list or a price: receipt 120 views, 82% skipped.
- Code words or numbers as the hook (delay or millis 148, 262 or 440 Hz 174). Start from the thing that goes wrong, show the code after.
- Seasonal hooks (gift tree 111).
Not clear yet: the same recipe also gave 127 to 188 (cat feeder, bin, air boat), so one weak Reel is no reason to drop a format.

What makes it engaging:
- Frame 0 already shows the problem and the hook. No logo intro.
- Give people a reason to stay: a puzzle, a countdown, a guess, a this-or-that, a payoff at about 10s.
- Something changes at least every second. Text is huge and at most about 4 words a line.
- Keep text between y=200 and y=1600 (Instagram's buttons cover the rest).
- End on the wordmark, testitlab.xyz and "comment TESTIT for the free Arduino guide".
- Be truthful: only show errors TESTIT really gives. They are E102 LED without resistor, E201 missing ground, E301 pin conflict, W101 floating input, E401 motor without a driver, E402-E405 and W401/W403 for L293D wiring. It does NOT detect a backwards LED. No made-up statistics.

`example-code-quiz.html` is a second example (reels/reel-code-quiz.mp4): code card, A/B/C options, countdown bar, glowing LED row. The owner wants 3 posts a day, so check the log for what already went out the same day.

`example-course.html` is a third example (reel-course.mp4): 12 mini scenes in 8 seconds, one per 2 beats, then a gate that opens.

Hosting: main is over jsDelivr's 50 MB limit. Do NOT commit new MP4s to main. Run `./host.sh /path/to/reel.mp4` from the repo root: it pushes the video on its own branch and prints the URL to post.

Watermark (owner's rule, 2026-12-23): every Reel carries the TESTIT wordmark, small, centred at about y=1575, very faint (opacity about .3, see `mark()` in example-course.html), until the end card shows the real logo.

Something to promote: testitlab.xyz has 12 free Arduino lessons and a final project at https://testitlab.xyz/#/lessons. A Reel can teach one lesson and end with "lesson N is free at testitlab.xyz".

Story type to use at most once a day: "fix one problem, the next one shows up". The recipe is at the end of kits/blender3d/README.md.

`example-blink-race.html` is a fourth example (reel-blink-race.mp4): split-screen race with live counters; the race starts on the music drop.

Music note (2026-12-23): the Mixkit listing page can answer 429 with a bot check. Direct files at assets.mixkit.co/music/<id>/<id>.mp3 still worked; 270 and 285 are used; 274 (P=.3335, full from 21.6s) is unused and available.

`example-resistor-side.html` is a fifth example (reel-resistor-side.mp4): this-or-that with two wire loops, moving current dots, a burnt LED and an error card.

Voice (2026-12-23): the owner wants the voice in most Reels. See kits/voice/README.md. Time the scenes to the voice first, then to the beat.

`example-ctrl-z.html` is a sixth example (reel-ctrl-z.mp4): keycaps, a burnt LED, wires that draw and undo, motor and pin-conflict drawings, error cards. TESTIT really has Undo on Ctrl+Z.

`example-flat-3d.html` is a seventh example (reel-flat-3d.mp4): a flat circuit that pops into real 3D (three.js, no Blender, about a minute to render). The 3D model (Uno, breadboard, LED, servo, wires) is in `example-flat-3d.scene.js`: `npm i three@0.160 esbuild`, `npx esbuild example-flat-3d.scene.js --bundle --format=iife --minify --outfile=bundle.js`, then render with `ren-3d.cjs` (4th argument = a comma list of frames for a quick look). `render3({el,az,d,...,k})` sets the camera and the height k (keep k at .03 or more, lower makes the labels flicker).

`example-haunted-button.html` is an eighth example (reel-haunted-button.mp4): a push button with a floating leg, a drawn ghost, a zoom, a typed code fix, a pin reading pill and the W101 card. Music trick: 276 has a quiet break before its drop at 48.0s, good for a mystery with a reveal.

`example-gift-tree.html` is a ninth example (reel-gift-tree.mp4): a gift box, snow, a multi-LED circuit with one column per pin and no crossing wires, a typed code card, a day-to-night switch on the drop. Unused tracks checked: 272 (P=.5334), 284 (P=.3636, full from 17.5s), 288 (P=.5458).

`example-breadboard-xray.html` is a tenth example (reel-breadboard-xray.mp4): a full breadboard with real hole columns, an x-ray of its metal strips, a camera that zooms to each section, current dots that follow the wires. In TESTIT the breadboard is only a visual part, so don't claim it simulates the strips. Track 284 is now used.

`example-receipt.html` is an eleventh example (reel-receipt.mp4): a printed receipt that tears, detailed Uno / HC-SR04 / servo drawings with real pin headers and wires that reach the right pins, a browser tab with a run button. Track 288 is now used (quiet break before its drop at 25.9s).

`example-robot-arm.html` is a twelfth example (reel-robot-arm.mp4): a jointed arm with inverse kinematics (`ik(x,y,wrist)` and the KEY pose list), cables that follow the arm, four servos on a separate 5 V supply with common GND, a claw that carries a box. Track 272 is now used. Trap: write `opacity=${x} />` with a space, without it the tag never closes and the next shapes vanish.

`example-led-legs.html` is a thirteenth example (reel-led-legs.mp4): a giant LED with one camera (`CAM` key list) that zooms along its legs and pulls back into a full circuit, colour wipes per scene. Track 286 is now used (quiet until its drop at 9.31s). Unused track checked: 280 (P=.528).

`example-pin-conflict.html` is a fourteenth example (reel-pin-conflict.mp4): Uno with the real header order, LED + servo circuit, a freeze and zoom, the E301 card, a jumper pulled out by the cursor. Track 293 is now used (short breaks before its drops at 42.25s and 49.63s). Truth check (site code, 2026-12-25): E301 only appears when two different Arduino pins are wired together ("Arduino pins D9, D13 are wired directly together."). An LED and a servo sharing one pin give NO error.

`example-smart-bin.html` is a fifteenth example (reel-smart-bin.mp4): a character bin with a servo lid, HC-SR04 eyes with pupils that follow a drawn hand, a banana peel, goo, an Uno with the real header order and a small +/- rail. Track 296 is now used (quiet break before its drop at 30.95s). Track checked: 291 (P=.5174) is flat, no drop.

`example-buzzer-notes.html` is a sixteenth example (reel-buzzer-notes.mp4): an A/B split screen with a countdown, a passive buzzer with sound arcs, a scrolling square wave with the true frequency ratio (`wave()`), real tones mixed softly into a ducked music bed before mix.py. Track 294 is now used (quiet second before its drops at 20.99s and 43.1s). Track checked: 290 is flat, no drop.

`example-messy-desk.html` is a seventeenth example (reel-messy-desk.mp4): a wooden desk with a wire tangle (`curve()`, `pt()`), a before/after divider that wipes, returns to the middle and sweeps away, a clean Uno + rail + servo + LED + potentiometer circuit without crossing wires. Track 295 is now used (P=.75, short break before its drop at 48.02s). Tracks checked: 289 (P=.625) has a quiet part from 50.6s and comes back at about 61s, unused; 292 is flat, no drop.

`example-train-gate.html` is an eighteenth example (reel-train-gate.mp4): a road in perspective with a car seen from behind (`CARY`, `hw(y)` sets its size), a toy train (`train()`, `front(t)`), a striped gate on a servo, a camera that pans to a sensor and back, a signal dot that runs along the wires (`run()`). Track 298 is now used (quiet until its drops at 16.0s and 64s). Track checked: 301 (P=.515) is flat, no big drop.

`example-sleepy-button.html` is a nineteenth example (reel-sleepy-button.mp4): an Uno with a face (`uno(eye,lx,ly,t)`), a quilt, a pointing finger, a code card with a running-line highlight (`card()`), LEDs + button on one GND rail without crossing wires, a when-does-it-read timeline. Track 289 is now used (quiet from 50.6s, drop at 61.27s).

`example-cat-feeder.html` is a twentieth example (reel-cat-feeder-2.mp4): a drawn cat with moods (`cat(t,o)`: eyes, mouth, paw, belly, head), a growing food pile (`pile(s)`), falling kibble, a window and wall clock that run through a day, an Uno with A0-A5 and a clock module. Track 305 is now used (quiet from 38s, drop at 50.5s). Tracks checked: 300 (P=.484) has no clear drop; 309 (P=.4285) has a one-second gap at 81s, unused. Trap: things that land with `spr()` overshoot, use -Math.abs() so they bounce on the floor instead of sinking into it.

`example-button-knob.html` is a twenty-first example (reel-button-knob.mp4): a giant push button (`bigB(p)`) and giant knob with a tick ring (`bigK(v,n,col)`), a button with a 10k pull-down and a potentiometer on the same Uno + LED board without crossing wires (`circB`, `circK`). Track 309 is now used (silent from about 81s, drop at 82.28s). Track checked: 283 is flat, no drop.

`example-staircase.html` is a twenty-second example (reel-staircase.mp4): a 50-step world with one camera (`cam(t)`, zooms from an overview to the ball), a ball that hops along a list (`AR` arrivals in beats, `HOPS`), a small animated drawing per lesson (`ART`), a sky that changes with height. Track 313 is now used (quiet about 50 to 51s, drop at 51.40s). Tracks checked: 310 and 311 have no clear drop. The site has 50 lessons in 6 chapters (2026-12-26), older notes about 12 are out of date.

`example-umbrella.html` is a twenty-third example (reel-umbrella.mp4): an umbrella with a real linkage (`runner(th)`: servo arm, rod, runner; `ribs(ry)`; `canopy(a)`), a cake with moods (`cake()`), a sky that turns from sun to rain (`dk`), rain that stops at the canopy, a signal dot along the wires (`lerpP`). Track 320 is now used (silent from 34.0s, drop at 34.9s). Tracks checked: 315 (P=.4615) has a quiet break near 37s, unused; 306 has no clear drop; 317 doesn't download.

`example-resistor-stripes.html` is a twenty-fourth example (reel-resistor-stripes.mp4): a giant resistor (`bigR(bands,hi)`), a camera that dives into a stripe until it fills the screen (`KEY`, `camAt`), digit slots, a colour chart and a chip row (`chips`), a countdown quiz. Track 315 is now used (quiet break before its drop at 39.46s).

`example-parcel-snail.html` is a twenty-fifth example (reel-parcel-snail.mp4): a snail character (`snail(ph,o)`: lids, look, happy, with or without its box), a parcel that opens (`parcel(open)`), a day/night sky with a day counter, a three-LED traffic light circuit, a road strip that reacts to the LEDs (`strip`, `SX`). Track 326 is now used (almost silent from 36s, drop at 51.45s). Tracks checked: 322 and 324 have no clear drop.

`example-hungry-fish.html` is a twenty-sixth example (reel-hungry-fish.mp4): a fish with moods (`fish(t,o)`: belly, mouth, lid, look, angry), a tank with water, weed and bubbles, a food jar on a servo (`TH`), flakes that are eaten or settle (`serve(...,eat)`), a day/night room (`nt`), a big button on pin 2 to GND (INPUT_PULLUP) and a pointing hand (`hand()`), servo and button wired without crossing wires. Track 335 is now used (quiet from 58.0s, drop at 58.75s). Tracks checked, unused: 331 (P=.7502) has a very strong drop at 47.97s, 328 (P=.6616) one at 43.87s.

`example-two-doors.html` is a twenty-seventh example (reel-two-doors.mp4): number characters that walk, bump and get dizzy (`kid(n,col,t,o)`), a door with a face (`door(op,col,mood,t,inside)`), a stamp, two code cards (`card(eq,col)`). Track 331 is now used (silent from 47.5s, drop at 47.97s). Trap: JetBrains Mono joins == into one long sign, set font-variant-ligatures:none.

`example-old-pc.html` is a twenty-eighth example (reel-old-pc.mp4): devices with eyes (`oldpc`, `laptop`, `tablet`, moods in `o`) that all show the same live browser page (`page(t)`, 780x540: tab, typed address, parts, wires, run button), an installer window that falls, a heavy box. Track 328 is now used (quiet from 43.4s, drop at 43.87s).

`example-mailbox.html` is a twenty-ninth example (reel-mailbox.mp4): a mailbox with a face whose mouth is the flap (`box(o)`), a penguin in slippers (`pen(o)`: walk phase, flippers, sad, joy, wow), three trips with a day label (`TR`), winged letters (`fly`), a soil cutaway with the Uno, a microswitch on pin 2 to GND and an LED on a window sill. Track 358 is now used (P=.4615, quiet second before its drop at 66.46s). Tracks checked, unused: 355 (P=.3333) drops at 41.3s after a quiet part, 348 (P=.5) has no strong drop.

`example-servo-inside.html` is a thirtieth example (reel-servo-inside.mp4): a servo with a face (`shell`) and its cutaway (`guts(t,th,o)`: motor, gears seen from the side with `wheel()`, potentiometer, board with eyes, `hi` lights up one part), a top-view servo dial with a target and a compare-and-correct panel. Track 355 is now used (steady beat, bars of 2.667s from 37.32s).

`example-bird-house.html` is a thirty-first example (reel-bird-house.mp4): a bird house with a door disc on a servo arm (`TH`), an orange cat with moods (`cat(t,x,y,o)`: sly, surprised, bonked, sad; walk, crouch, paw) that follows a path (`CX_`), a blue bird (`bird(o)`), an HC-SR04 seen from the side with a live distance tag, a garden fence that carries the wiring. Track 376 is now used (P=.601, quieter until its drop at 37.2s). Track checked: 368 (P=.4285) has no clear drop.

`example-two-loops.html` is a thirty-second example (reel-two-loops.mp4): an LED character with brightness, moods and rays (`led(x,y,s,br,o)`), one circuit that morphs from a series loop (`serC`) into a two-rung ladder without crossing wires (`parC`), volts as coins that get eaten, a split screen where one LED leaves. Track 382 is now used (P=.4107, drop at 29.54s). Tracks checked, unused: 385 (P=.5) is flat, 387 (P=.375) and 390 (P=.3995) have no strong drop.

`example-cardboard-cat.html` is a thirty-third example (reel-cardboard-cat.mp4): a cardboard robot cat on wheels (`cat(t,o)`: motor, servo, HC-SR04 eyes, moods, facing `f` with text that never mirrors), a wind-up mouse (`mouse()`), a long room with a camera (`CAM`), a leg that hops. Its voice is made from lines of older recordings. Track 412 is now used (P=.5188, quiet until its drop at 11.03s). Tracks checked, unused: 407 (P=.4789, comes in at 15s), 395 and 401 have no clear drop.

`example-curtain.html` is another example (reel-curtain-2.mp4): a curtain with moods that bunches up on its rod (`OP` = how open, `cface`), a bear in bed (`bear(m,t,lx,ly)`), a day/night room driven by `DAY` and a clock (`TM`), a stepper + ULN2003 + Uno + light sensor without crossing wires, a curtain wipe to the end card. Track 432 is now used (P=.5714, quiet until its drop at 18.25s). Tracks checked, unused: 443 (P about .77) comes in at 16.3s, 421 has no clear drop.

`example-shower.html` is another example (reel-shower.mp4): a shower head with a face (`head(m,t)`), a rubber duck with moods and foam (`duck(m,t,foam,sing)`), water that really starts and stops at the head (`ONS` = when it is on, drops already falling keep falling), an overflowing tub, relay + 12V supply + valve + Uno without crossing wires, a code card on the tub, a countdown clock, a wave wipe. Track 452 is now used (P=.469, quiet until its drop at 12.0s). Tracks checked, unused: 478 (P about .72) comes in at 11s, 465 and 494 have no clear drop.

`example-ir-remote.html` is another example (reel-ir-remote.mp4): a TV remote with a face and an LED on its head (`remote(on,o)`), a dark-to-purple reveal of the invisible light on the drop, an IR receiver with eyes that eats flashes (`recv(o)`), a pulse line where short gaps are 0 and long gaps are 1 (24 = button 2 of the kit remote, NEC), receiver + LED on an Uno without crossing wires, a phone that shows the glow. Track 470 is now used (P=.4725, quiet second before its drop at 15.07s). Tracks checked, unused: 474 (P=.4955) drops at about 16s, 461 (P=.4) and 466 (P=.517) have no clear drop.

`example-cookie-jar.html` is another example (reel-cookie-jar.mp4): a glass cookie jar with a face (`jface(m,t)`), a lid on a servo (`TH`), a raccoon with moods (`rac(m,t,lx,ly)`) and a stealing arm (`arm`, `paw`), a 4x4 keypad whose keys light up when pressed (`PR` = who presses what, when), 8 keypad wires (rows 7 6 5 4, columns A3 to A0) and the servo on one Uno without crossing wires, a giant cookie wipe. Track 490 is now used (P=.5, quiet until its drop at 16.0s). Tracks checked, unused: 475 drops at 78.4s after a quiet part, 480 (P about .75) has short breaks before 18.0s and 23.25s, 485 and 500 have no clear drop.

`example-pir-feels.html` is another example (reel-pir-feels.mp4): a PIR motion sensor with a face that sleeps and wakes (`pir(t,o)`), a side-view hoodie person with a walk cycle (`walk(ph,o)`, `person(pose,th)`: th=1 draws the same pose as a heat picture), a heat-vision sweep, a hall lamp, a PIR on an Uno (GND, OUT to pin 2, VCC to 5V) without crossing wires, a bathroom where the light goes out. Track 474 is now used (P=.4955, quiet from 14.5s, drop at 15.88s).

`example-empty-drawer.html` is another example (reel-empty-drawer.mp4): a chest of drawers that opens towards you (`drawer(o,front,inside,glow)`, `cab()`), an LED character (`led(o)`), big animated parts (`oled`, `keypad`, `ring`, `esp`, `servo`, `joy`), a parts fountain (`FL`), a wall with all 64 part names from the site (`NM`, checked in the site code on 2026-12-27). Track 510 is now used (P=.513, quiet until its drop at 13.73s, another at 69.1s). Tracks checked, unused: 520 and 530 (P=.5) have no clear drop.

`example-led-graveyard.html` is another example (reel-led-graveyard.mp4): an LED character that burns out (`led(t,o)`: k glow, dead, fear, shut, peek, joy), a 220 ohm resistor character (`res(t,o)`: sad, hand, cape), the Uno power header in its true order, an LED graveyard (`stone`), the E102 card with its real title "LED CURRENT LIMIT". Track 480 is now used (P=.75, quiet from 15.7s, drop at 18.01s, second quiet part from 21.6s and drop at 23.25s). Track checked, unused: 475 (quiet from 76s, drop at 79.0s).

`example-cradle.html` is another example (reel-cradle.mp4): a wooden cradle with a face (`cface`) that rolls on its real rocker arc (`th(t)`, `loc()`), a servo arm and a fixed-length rod that follow it (`tip()`), a baby elephant (`baby(m,t)`: cry, calm, sleep), a sound sensor with a live value, servo + sensor + rails on one Uno without crossing wires, a patchwork quilt wipe (`quilt()`). Track 478 is now used (P=.7143, quiet until its drop at 11.42s).

`example-board-shop.html` is another example (reel-board-shop.mp4): the five TESTIT boards with their true sizes and pin places (`B`, `brd(id,o)`, optional eyes), an LED customer with bendable legs (`led(x,y,s,o)`), wires that morph from board to board (`path(id)`, `poly`), a run button and cursor. Truth check (site code, 2026-12-27): clicking another board swaps it and the wires move along, but the code keeps its pin numbers; pin 5 exists on all five. Track 560 is now used (P=.5659, quiet until its drop at 23.2s). Tracks checked, unused: 540 and 570 have no clear drop, 550 (P=.6616) comes back at about 64s after a quiet part.

`example-pixel-candy.html` is another example (reel-pixel-candy.mp4): NeoPixels with faces (`pix(o)`: held colour with full cheeks, lit, joy, sleep, dead), wrapped candies as colour data (`candy`), a zigzag 8-pixel strip whose candies run along the data wire (`DP`, `dist(i)`, `poly`), a strip on an Uno (5V, GND, DIN on pin 6) without crossing wires and with the real 10+8 header order, a "number 4 breaks, who goes dark?" quiz. Track 610 is now used (P=.4998, fades from 46.1s, drop at 47.49s, another short break before 7.5s). Tracks checked, unused: 580 has no clear drop, 590 (P=.459) builds slowly from about 15s to 27s.

`example-no-esp32.html` is another example (reel-no-esp32.mp4): an ESP32 DevKit with eyes and the real 15+15 pin order (`esp(o)`), a dashed outline with a face (`ghost`), a desk seen from above, a parts tray with a drag, a knob (`pot(v)`), wires that draw themselves (`wr(d,c,k)`), ESP32 + LED + knob without crossing wires, same pins as lesson 53. Track 620 is now used (P=.6571, quiet from 29.5s, drop at 31.4s). Tracks checked, unused: 640 (P=.6668) comes in at about 8.6s after a quiet intro, 660 and 680 have no clear drop.

`example-toaster.html` is another example (reel-toaster.mp4): a toaster with moods (`body(m,t,hot)`), a slice of toast whose colour goes from white to golden to black (`shade(k)`, `toast(k,m,t)`), a lever that follows a servo arm (`lev(t)`), a butter pat (`butter(m,t,melt)`), smoke, a racing clock and a kitchen timer, servo on an Uno with the real header order without crossing wires, a melted butter wipe. Track 640 is now used (P=.6667, very quiet intro, so raise it about 10 dB before mixing; drop at 8.96s). Tracks checked, unused: 550, 690, 700 and 730 have no clear drop, 710 is quiet and uneven.

`example-keypad-octopus.html` is another example (reel-keypad-octopus.mp4): a 4x4 keypad as an octopus with 8 cable tentacles (`octo(t,o)`: x = see inside, leg = dangling or plugged in, row/col = lit wires, hit = pressed key), its row and column wires routed without shorts (`RP`, `CP`) to pins 9 to 2 of an Uno, a "row 3, column 4 = ?" countdown, a tentacle wipe. Track 770 is now used (P=.5141, quiet until its kick comes in at 32.88s, no big drop). Tracks checked, unused: 750, 790 and 820 have no clear drop.

`example-one-kit.html` is another example (reel-one-kit.mp4): pencil students with moods (`pen(col,o)`), a starter kit box with a face (`kit(t,o)`), arms with mittens (`arm`), a tug of war, a browser window with a peeking pupil (`win(i,o,t)`) and five small circuits without crossing wires (`circ(i,k,br,t)`), a camera that pulls out from one window to a 6x5 grid. Track 880 is now used (P=.6165, fades to silence from 44.5s, drop at 46.25s, another at 55.52s). Tracks checked, unused: 800 (P=.484) gets louder at about 15.4s, 840 and 860 have no clear drop.

`example-dog-door.html` is another example (reel-dog-door.mp4): a sliding flap with a face on rails (`lev(t)`, `face`), a servo arm in a slotted handle, a front-facing dog (`dog(m,t,o)`: tag, wet, glow) and cat (`cat(m,t,o)`: sly, wow, sad) that hop into a clipped opening (`jump`), rain, an RC522 reader with its real header order (`reader`, `WR`), a paw-print wipe. Track 920 is now used (P=.6676, quiet from 58.3s, drop at 58.67s). Tracks checked, unused: 940 (P=.4964) gets louder at about 52s, 900, 960 and 980 have no clear drop. Posting note: Instagram once answered "could not process the video" (container status ERROR) for a good file; nothing was posted, and the same request worked two minutes later.

`example-light-sensor.html` is another example (reel-light-sensor.mp4): a light sensor with a face and sunglasses (`ldr(t,o)`), a winding road with electron characters (`onR(s)`, `elec`), a street that goes from day to night (`street(t)`, `n`), a lamp post with an Uno turned around under the ground (analog side up) without crossing wires, a bird (`bird(t,o)`), a sun wipe. Track 1060 is now used (P=.6316, quiet until its drop at 8.84s, intro raised 12 dB before mixing). Tracks checked, unused: 1000 and 1040 have no clear drop.

`example-open-all-night.html` is another example (reel-open-all-night.mp4): a phone character that walks (`phone(o)`), a robot that goes from dashed idea to real (`robot(k,o)`), shops with faces and a flipping door sign (`shop`), a camera that stops at each shop (`camS`), a shutter that rolls up on shelves of parts (`testit`, `PART`), a waving servo with a mitten on an Uno without crossing wires. Track 1160 is now used (P=.6, quiet until its drop at 9.6s). mix.py's loudnorm flattens a drop, so raise the part after it again with a volume step and a limiter. Tracks checked, unused: 1080 (P=.72) gets louder at 7.5s, 1100 at 21.5s, 1120 (P=.604) at 4s, 1140 at 7.5s.

`example-toy-piano.html` is another example (reel-toy-piano.mp4): a piano with a face whose mouth is the keyboard (`piano(t,o)`), a mouse that hops along a list of keys (`HOPS`, `mpos`), a buzzer with a face (`buz`), four buttons on pins 5 to 2 with one GND rail and no crossing wires, six audience animals that doze off or dance (`crit(k,m,t,o)`), a theatre curtain wipe (`curt`). Track 1220 is now used (P=.8127, almost silent from 63.1s, very strong drop at 64.55s). Tracks checked, unused: 1180, 1200 and 1240 have no clear drop.

`example-zero-counts.html` is another example (reel-zero-counts.mp4): a knob character on its three legs (`knob(t,o)`: v = where it points, run, wow), a 1024-step staircase with one camera (`steps(cx,cy,k,t)`, `sAt(t)` = the step it is on), a zoom out to the whole staircase with a counter (`zoom`), a knob on an Uno without crossing wires with 10 bit lamps that show the real binary value (`bits`), a stair wipe. Track 1280 is now used (P=.492, quiet from about 85s, drop at 87.62s; other drops after quiet parts at about 32.5s and 56s). Tracks checked, unused: 1260 (P about .61) comes in at about 9.5s after a quiet intro, 1300, 1320 and 1360 have no clear drop.

`example-snooze-runaway.html` is another example (reel-snooze-runaway.mp4): a digital alarm clock with a face and seven-segment digits (`body(m,t,o)`, `dig`), a tray with Uno, buzzer, L298N, battery and two wheeled motors without crossing wires (`rig(m,t,o)`), a sloth (`sloth(m,t)`) with a long arm that comes out from under its blanket (`arm`), a scrolling hallway chase (`chase(t)`), a blanket wipe. Track 1260 is now used (P=.6086, quiet until its drop at 9.49s, another at 66.82s). Tracks checked, unused: 1100 (P=.7084) drops at 21.82s, 1120, 1180, 1200, 1240, 1300 and 1320 have no clear drop.

Eight Reels made in one go (2026-12-29): `example-scarecrow.html`, `example-four-legs.html`, `example-toy-digger.html`, `example-toy-crocodile.html`, `example-capacitor-stripe.html`, `example-54-days.html`, `example-rain-window.html`, `example-i2c-houses.html`. They share one engine, so a new Reel only needs its own `CAPS` (captions), `scene(t)` and `endc(t)`: `fc()` is a face with moods for any object, `panel()` an Uno with a + / - rail, `wr()` a wire that draws itself, `servo()`, `cam()`, `burst()`, and `draw(t)` with the end card and wipe. Tracks 475, 1100, 1120, 1200, 1300, 1340, 1360 and 1380 are now used. Track ids 1400 to 1600 in steps of 20 did not download. Trap: don't name a const `top`, the browser owns it.

`example-fridge-door.html` is another example (reel-fridge-door.mp4): a mint fridge with a face on its freezer door (`fridge(t,a,m,hot,o)`: a = how open, the door swings in perspective and shows its inside), sweating food (`food`), a buzzer character that sleeps or shouts (`buz`), a hippo in a nightcap (`hippo(t,m,push,ears)`), a clock and moon that run through the night, buzzer and door switch on one Uno without crossing wires. Track 1150 is now used (P=.5488, quiet from 61s, comes in at 69.8s, soft drop). Tracks checked, unused: 1080 (P=.7184) and 1140 (P=.4989) come in at 7.5s, 590, 670 and 1020 have no clear drop. Trap: `${ex}/>` after an unquoted attribute leaves the tag open, write `${ex} />`.

`example-led-flat-side.html` is another example (reel-led-flat-side.mp4): an LED with a face from above (`topv`, flat edge on the right) and from the side (`side(m,t,a,b)`, a and b = leg lengths), scissors that cut both legs (`sci`), pin 13 + 220 ohm + LED + GND rail without crossing wires. Track 1140 is now used (P=.4989, drop at 7.98s).

`example-desk-fan.html` is another example (reel-desk-fan.mp4): a desk fan with a face on its hub (`fan(t,m,o)`, speed from `spd(t)`), a lion whose mane blows back and freezes (`lion(t,m,w,ice)`), a day/night room with a thermometer (`night(t)`, `thermo`), L298N + 9V battery + DHT22 on one Uno without crossing wires. Track 407 is now used (P=.4789, very quiet until its drop at 15.35s, intro raised 10 dB). Tracks checked, unused: 800 gets louder at about 15.5s, 443 has no clear drop.

`example-breadboard-gap.html` is another example (reel-breadboard-gap.mp4): a real-pitch breadboard seen from above (`board(o)`: rows a-e and f-j, gap with a face), whole rows cut into halves by a rolling saw (`whole`, `half`, `saw`), an 8-leg chip with a face (`chip(m,t)`, pin 1 top left, 8 top right), a "no gap?" what-if. Track 1080 is now used (P=.7184, comes in at 7.6s).

`example-holiday-tab.html` is another example (reel-holiday-tab.mp4): a grey cat (`head(o)`: look, lid, yawn, joy; `paw`), a pendulum clock with a face, a browser tab that opens the page, a servo with a waving hand (`arm(a)`), servo + HC-SR04 + rail on one Uno without crossing wires (VCC runs behind the sensor board). Track 1240 is now used (P=.5, sparse ticks from 56s, drop at 64.0s). Track checked, unused: 1320 (P=.818) comes in at 7.9s.

`example-party-hat.html` is another example (reel-party-hat.mp4): a party hat with a face (`hat(t,m,o)`, grey to striped), a 12-pixel NeoPixel ring drawn in a back and a front half (`ringHalf`), a hippo and a chick (`hippo`, `chick`), sunglasses for any face (`shades`), light that washes the room out (`wash`), ring + knob + rail on one Uno without crossing wires (the knob's GND wire runs behind its body). Track 1320 is now used (P=.5455, drop at 8.19s). Tracks checked, unused: 1020 and 1040 have no clear drop. Trap: `hex()` needs six-digit colours, `#fff` turns black.

`example-piggy-bank.html` is another example (reel-piggy-bank.mp4): a pig with moods (`pig(t,m,o)`: zip, open, sunglasses), coins that fall through a slot (`CO` = the moments they cut the beam, `cnt(t)` is the true count), an IR break-beam pair, an OLED that shows the count, a mouse (`mouse()`), all wires nested without crossings. Track 1310 is now used (quiet from 54.5s, drop at 57.58s). Track checked, unused: 1210 (drop at about 25.6s).

`example-little-wave.html` is another example (reel-little-wave.mp4): the Uno's digital header with GND, 13 to 0 and the ~ marks (`board(t)`, `PX(n)` = pin x), one camera that zooms out from a single label, an LED whose brightness is a number (`led(m,t,k,...)`), two LEDs on pins 9 and 8 with a shared GND loop and no crossing wires. Track 1210 is now used (P=.8, drop at 25.6s).

`example-chip-notch.html` is another example (reel-chip-notch.mp4): a DIP chip lying down with a face and a notch (`chip(m,t,o)`: hi = notch glow, burn, on(n) = lit leg; `lp(n)` = place of leg n, 1-4 bottom, 8-5 top), leg numbers that turn with the chip but stay upright (`badges`), ATtiny85 power on its real legs (8 = VCC, 4 = GND), smoke. Track 1370 is now used (P=.652, drop at 20.52s). Tracks checked, unused: 1330, 1110 and 443 have no clear drop, 1230 comes in at 6.25s, 1250 at 4.5s.

`example-melting-snowman.html` is another example (reel-melting-snowman.mp4): a snowman that melts into a puddle with one number (`snow(t,mood,m,o)`, `melt(t)`), a sun with moods (`sun`), a bear that runs with an umbrella (`bear`, `umb(k)`), a buzzer and a DHT22 on stakes (`buz`, `dht`) wired to one Uno without crossing wires. Track 1390 is now used (P=.461, quiet until its strong drop at 14.74s). Tracks checked, unused: 1290 gets louder at about 74s and 86.8s, 355 at 10.6s; 1170 has no clear drop.

`example-letter-l.html` (reel-letter-l.mp4): a macro zoom on an Uno's L light (`lamp(t,k)`, `board(t)`), an ant for scale (`ant(t,walk,sunglasses)`), parts with faces that get swept away (`parts`), a 480 ms blink on the beat with the running code line lit (`ON`, `GL`, `code`). Track 1330 is now used (P=.48, drop at 15.33s, so it does have one).

`example-three-wires.html` (reel-three-wires.mp4): a servo with a face (`sv(m,t,{a,L})`, a = angle as in servo.write), fat wires with plugs that drop into sockets (`hexs`, `plug`, `sock`), a background that takes the colour of the wire, a pulse train whose width follows the angle (`wave`), balloons popped at 0, 90 and 180 (`bal`, `BA`). Track 1350 is now used (P=.5, bass from 7.75s, strong kick at 8.5s). Tracks checked, unused: 1230 (P=.8) comes in at 6.4s, 1250 has no clear drop.

`example-three-doors.html` (reel-three-doors.mp4): a game-show stage with three doors with faces (`door(i,t,o)`), an owl host (`owl(o)`: look, wow, joy, flap), door leaves as the wipe (`leaves(i,k)`), and three full lesson circuits with the site's own pins and no crossing wires, reusable at any size: robot arm with claw (`sA`), radar with sweep (`sB`), smart gate with a car (`sC`). Track 720 is now used (P=.4865, very quiet until its strong drop at 22.91s, intro raised 13 dB). Tracks checked, unused: 1130 gets louder at about 9s, 650 at 27.5s, 1090 has no clear drop.

`example-reset-button.html` (reel-reset-button.mp4): a macro zoom on an Uno's reset button with a face (`rbtn(t,mood,pressed)`, `board(t,m)`), a white glove that points and presses (`hand()`, tip at 0 0), a sheet of code with a face, line highlight and green checks (`sheet(t,m,{hi,ck})`), a counter that starts over at each press (`PR`, `hit`). Track 1110 is now used (P=.445, drop at 13.36s). Tracks checked, unused: 1250 (P=.668) jumps at 20.56s, 1290 (P=.4) at 23.56s.

`example-buzzer-sticker.html` (reel-buzzer-sticker.mp4): a buzzer from above with a face whose mouth is the sound hole (`disc(m,t,{open})`), a round sticker that peels off with a real fold (`peel(k)`), sound rings (`rings`), a factory wash line with buzzers from the side (`side`), spray and bubbles. Track 1250 is now used (P=.668, onset at 20.49s, raised 4 dB from there). Track checked, unused: 1290 is uneven, no clear drop.

`example-not-eyes.html` (reel-not-eyes.mp4): an HC-SR04 from the front in real proportions (`mod(o)`, its cans `can({eye,lx,ly,lid})` are eyes or mesh), a can as a mouth and as an ear (`ear`), rings that run out or in (`ripple`), an echo measurement from above with ruler, box and a true time and distance (`SH` = start and cm of each click; leave about a second after each so the result can be read). Track 800 is now used (P=.485, drop at 15.49s, intro raised 5 dB). Tracks checked, unused: 1130 (P=.5725) gets louder at 9.2s and 16.6s, 650 and 850 have no clear drop.

`example-teddy-hug.html` (reel-teddy-hug.mp4): a big teddy with a face whose arms go from open to hug with one number (`bear(t,m,{a})`, `A(t)`), one chest servo that pulls both arms with two rods (`armPt`), a cat that gets squeezed and turns purple (`cat(t,m,{sq,j})`), a touch pad on the foot (`tsen(k,on)`), a blanket fort with a patchwork quilt (`room`), servo on pin 9 and touch on pin 2 without crossing wires. Track 1130 is now used (P=.5725, bass comes in at 9.145s, raised 3 dB from there; stronger again at 17.16s).

`example-wire-colours.html` (reel-wire-colours.mp4): jumper wires as characters (`jum(x,y,s,col,{m,lx,ly,r,sway})`, tip of the pin at 0 0), one 5V + resistor + LED circuit without code whose two wires take any colour (`circ(t,col,on,m,k,dash)`), cut wires that show their copper (`slice`), a nest of crossing wires with giant eyes behind it (`nest`). Track 1010 is now used (P=.5, quiet from 36.5s, drop at 44.0s). Tracks checked, unused: 1070 (P=.4287) jumps at about 13.5s, 930 (P=.4687) drops at about 62s after a quiet part, 870 and 1030 have no clear drop.

`example-knob-legs.html` (reel-knob-legs.mp4): a potentiometer from the front, legs down (`pot({th,m,open,live,legs})`, th -140 to 140 clockwise, right leg = 5V so the value rises), legs that walk in sneakers (`leg`, `shoe`), a cap with a face that flies off (`cap`), jumpers that plug on a leg from below (`plug`), the pot upside down under an Uno without crossing wires (5V, A0, GND over the top). Track 930 is now used (P=.46875, drop at 61.86s, intro raised 6 dB). Track checked, unused: 890 has no clear drop.

`example-three-leds.html` (reel-three-leds.mp4): three LED characters with their own resistors on a breadboard with + and - rails fed by an Uno, no code (`circ(t,{fix,on,m})`, fix draws the missing GND wire), a magnifying glass that really magnifies (`lens_` clip, `LK` path), a countdown ring, the E201 card with its real text (`card`). Track 1290 is now used (P=.8, fades out from 72.5s, drop at 74.03s, another quiet part before 86.77s). Track checked, unused: 1070 has no clear drop.

`example-sun-plant.html` (reel-sun-plant.mp4): a sunflower in a pot with a face that wilts or blooms with one number (`flower(t,m,{w})`), a moving sunbeam in a dark room (mask, `BX`, `beamP`), a cart with Uno, L293D, 9V battery and two motors wired without crossing wires (`cart`), two light sensors with live readings (`ldr`, `rd`), and a cart that really follows the brighter side (`SIM`). Track 1215 is now used (P=.4615, drop at 14.76s).

`example-silver-lid.html` (reel-silver-lid.mp4): an ESP32-WROOM-32 from above in real proportions (`base({on})`, `lid(m,t)`, `inside(t,m1,m2)` with chip and memory as characters), a 30-pin dev board with the real pin order (`dev()`), spiky noise balls that hit and bounce on the beat (`noi`, `NS`). Track 1050 is now used (P=.76, very quiet until its drop at 11.97s, intro raised 12 dB). Tracks checked, unused: 940 (P=.744) gets louder at 51.5s, 820 and 700 have no clear drop.

`example-clear-led.html` is another example (reel-clear-led.mp4): a giant LED with its real inside (`led(t,o)`: on, tint, face, leg lengths, cup, chip, bond wire), jumper ends that grip the legs (`grip`, `wires(q)`), a log zoom into the chip. Track 1070 is now used (P=.4285, drop at 13.72s). In CAPS the y is the baseline of the first line: keep it at 250 or more.

`example-ten-tutorials.html` (reel-ten-tutorials.mp4): ten tabs with faces that close one by one (`tabs(t)`, `ORD`, `KEEP`), a popcorn bucket (`bucket()`), a cursor character that sleeps and wakes (`curs()`), a dusty breadboard with cobwebs and a spider (`dusty()`), a TESTIT window with an LED that blinks on the beat and a lit code line. Track 1295 is now used (near silence before its drop at 7.69s). Track checked, unused: 1302 is uneven, no clear beat.

`example-sensor-holes.html` (reel-sensor-holes.mp4): a DHT11 with real see-through slots (`grille(o)`), eyes behind them (`peep`), cloud characters (`puff`), its inside (`th`, `hu`), an open/taped race. Track 1055 is now used (quiet second before its drop at 43.0s). Tracks checked, unused: 1085 (P=.5) has no clear drop, 1145 gets louder at 9.6s, 1225 (P=.47) at 20.2s.

`example-snail-race.html` (reel-snail-race.mp4): a snail from the side (`snail(t,m,o)`) and from above on a two-motor cart (`top_(t,m,o)`: b = the axle splits, n = second motor lands, w = its wires), an ant from both views, a winding track (`tx(y)`, `track`) with a camera that follows, a garden that scrolls (`garden(t,sc)`). Track 1145 is now used (P=.6757, quiet until its drop at 10.77s, intro raised 9 dB). Tracks checked, unused: 1095 (P=.4789) gets louder at 15s, 1235 is uneven.
