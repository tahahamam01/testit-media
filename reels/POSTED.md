# Posted reels log

Owner instruction (2026-12-22): make the daily reels full-screen motion graphics, engaging, always a new story. Kit and steps: kits/fullscreen/README.md. This replaces plain screen recordings as the default. Do not use the desk monitor version (kits/desk-ad) unless the owner asks.


Earlier files (before this log): reel-launch, reel-meme, reel-robot, reel-servo, reel-websites, reel-wheel, reel-ohm-ep1, ohm-ep2, ohm-date, ugc-1, ugc-2.

| date | file | idea | hook | music | media id |
|---|---|---|---|---|---|
| 2026-12-18 | reel-no-resistor.mp4 | LED wired with no resistor, circuit check flags E102 and explains why | you forgot the resistor. again. | Mixkit 234 (from 20s) | reel 18028001696954392, story 18587729017074881 |
| 2026-12-19 | reel-pot-dimmer.mp4 | potentiometer dimmer demo: knob sweep fades LED in 2D, then same circuit running in 3D | dimming an LED with zero parts on my desk | Mixkit 738 (from 20s) | reel 18123481015998521, story 18024926597976911 |
| 2026-12-19 | reel-parking-sensor.mp4 | distance alarm demo: HC-SR04 slider dragged 400cm to 12cm, buzzer goes off; light cyan dot-grid bg, split canvas + slider cards | i built a parking sensor with zero parts | Mixkit 167 electronic (from 20s) | reel 17877346824640509, story 18097247351289987 |
| 2026-12-20 | reel-button-led.mp4 | push button demo: clicking the sim button toggles LED, serial monitor logs presses; blurred self bg, tight crop on circuit, 2 caption cards | your first Arduino button. zero parts needed. | Mixkit 257 hip-hop (from 20s) | reel 17919524631579417, story 18114649319108764 |
| 2026-12-20 | reel-before-you-buy.mp4 | listicle montage: 3 demos running (2D LED blink, 2D servo sweep, 3D DC motor + wheel), numbered cards; bright white blurred bg, tight crops | test these before you buy a single part | Mixkit 281 hip-hop (from 20s) | reel 18138631792688865, story 18035384837920014 |
| 2026-12-21 | reel-blink-speed.mp4 | code edit demo: LED Blink running at delay(1000), stop, type delay(100) on both lines, run again = fast blink; stacked canvas crop + large code crop over light blurred bg, 2 code-chip cards | change one number. watch the LED. | Mixkit 644 upbeat (from 20s) | reel 18225993499342272, story 18225358645349885 |
| 2026-12-21 | reel-traffic-light.mp4 | traffic light speedrun: 3 LEDs, 3 resistors, GND placed and wired from scratch, 19-line sketch, run cycles red/green/yellow; white to pale teal bg, rounded card, 3 caption cards | build a traffic light in 15 seconds | Mixkit 1003 funk (from 20s) | reel 18138666079739704, story 17921113533498448 |
| 2026-12-22 | reel-motor-no-driver.mp4 | DC motor wired straight to pin 9, circuit check flags E401 and explains why, then the L293D robot wheel demo spins both ways; white to warm peach bg, rounded canvas card, error panel card | POV: you plug a motor straight into pin 9 | Mixkit 623 (from 20s) | reel 18455243545178453, story 18046287128853203 |
| 2026-12-22 | reel-desk-ad.mp4 | motion-graphics TESTIT ad on a tracked desk monitor: logo hit, wire it, code it, run, LED blinks on beat, end card (kit: kits/desk-ad) | POV: you make an ad for your own Arduino simulator | Mixkit 282 hip-hop (from 13s) | reel 18104651621396617, story 18134866075883186 |
| 2026-12-22 | reel-servo-puzzle.mp4 | full-screen motion graphics puzzle: servo with no GND wire, 3-2-1 countdown with magnifier, zoom to E201, add wire, run, servo sweeps on beat (kit: kits/fullscreen) | this servo won't move. can you spot why? | Mixkit 400 hip-hop (from 13.25s) | reel 18103600655663377, story 18357162469252521 |
| 2026-12-22 | reel-pwm-lie.mp4 | full-screen motion graphics: how PWM fakes dimming. LED + resistor on pin 9, slow motion to on/off hits with pulse trace, 490 times a second, A/B/C quiz on analogWrite(9, 64) = 25%, number sweeps to 255 (kit: kits/fullscreen) | this LED isn't dim. it's lying to you. | Mixkit 868 funk (from 35.44s, P=.5) | reel 17939758359142565, story 18027067721726388 |
| 2026-12-22 | reel-code-quiz.mp4 | full-screen motion graphics quiz: for loop code card, A/B/C options, countdown bar, run, 5-LED chase on pins 2-6, then delay(180) to delay(90) (example: kits/fullscreen/example-code-quiz.html) | what does this code do? | Mixkit 267 hip-hop (from 11.63s, P=.3635) | reel 17981573546937408, story 18124360541050259 |
| 2026-12-23 | reel-echo-quiz.mp4 | full-screen motion graphics: how an HC-SR04 sees. blinking sensor, one screams / one listens, ping flies to a box and back, A/B/C quiz on 1160 µs = 20 cm (not 40, it went there and back), cm = us / 58 (kit: kits/fullscreen) | these aren't eyes. | Mixkit 371 hip-hop (from 29.83s, P=.4615) | reel 17942292768415513, story 18129680681317985 |

Hosting note (2026-12-23): main is over jsDelivr's 50 MB package limit, so new commits on main return 403. The echo quiz was served from a standalone commit holding only that MP4, on branch claude/festive-goodall-kbpol7. Main needs old videos removed (owner's decision) before its jsDelivr links work again.

| 2026-12-23 | reel-course.mp4 (branch host/reel-course) | full-screen motion graphics: promo for the 12 free lessons. dashed empty board, "learn it anyway", 12 mini scenes in 8 s with a progress bar, a gate opens for a car, end card (example: kits/fullscreen/example-course.html) | no arduino? | Mixkit 369 hip-hop (from 13.28s, P=.3215) | reel 17923866081495650, story 17917030197570685 |

Hosting, watermark and what to promote: see the end of kits/fullscreen/README.md (use ./host.sh, not main, for new MP4s).
