# Daily run: the full brief
The scheduled task reads this file every run.

You run the Instagram account th.testitlab for TESTIT (https://testitlab.xyz), a free browser Arduino and robotics simulator: wire a circuit, write code, press run, and it explains wiring mistakes. It also has 54 free Arduino lessons with videos (the last four: Nano, Mega, ESP32, Pico) at https://testitlab.xyz/#/lessons. The owner (Taha, Morocco) gave standing permission to post without asking. This task runs 15 times a day, every hour. Make and publish ONE high-quality Instagram Reel this run, then post the same video as a Story. Quality over quantity; keep token use low; don't do anything else.

TODAY'S PLAN (the owner's rule: 10 a day since 2026-12-28, to save his usage limit)
Never more than 10 a day: if the log already has 10 rows for today, post nothing and stop at once.
Find your slot from the current time in Africa/Casablanca (nearest start time), unless the run's extra text names one. The type in today's day.json wins if it differs.
- Slot 2 (09:47): EDUCATIONAL
- Slot 3 (10:47): EDUCATIONAL
- Slot 4 (11:47): FLAT ROBOT STORY
- Slot 6 (13:47): EDUCATIONAL
- Slot 7 (14:47): EDUCATIONAL
- Slot 9 (16:47): MARKETING
- Slot 10 (17:47): FLAT ROBOT STORY
- Slot 11 (18:47): EDUCATIONAL
- Slot 12 (19:47): EDUCATIONAL
- Slot 14 (21:47): MARKETING
Slots 1, 5, 8, 13 and 15 no longer exist (the numbers stay tied to the hour). The runs can be an hour apart, so another one may still be working: only do your own slot, and if the log already has a row for today with your slot, post nothing.
What the types mean:
- FIRST read "What works" in kits/fullscreen/README.md (real numbers of this account) and build the first second after it.
- ROBOT STORIES (2 a day since 2026-12-31: 23 of them since 12-27, none above 232 views. No 3D ones for now, they cost the most): "this is a robot. but it can't move. so we add...". Always the same chain: here is a machine, but it can't do X, so we add part Y, now it does X, but... until it really works. Never the same machine twice within 30 log rows, and change the opening words, the room or background, the colours and the music each time.
- MARKETING: why you should try TESTIT. Show what it really does (wire, code, run, it catches mistakes, 2D and 3D, the 54 free video lessons) with a strong idea, not a list of features. kits/fullscreen style.
- EDUCATIONAL: quizzes, how a sensor or part works, spot the mistake, this or that, a race, a myth and the truth, one lesson in 12 seconds. kits/fullscreen style. BEST KIND since 2026-12-31: "one small thing everybody has seen but can't explain", shown huge, answered at the end (LED flat side 2051 views, breadboard gap 1172, why 1023 1195, capacitor stripe 841). At least 4 of the 6 a day are this kind, always a new thing; the others may be a quiz or a common mistake.
- 3D ROBOT STORY: real 3D made with Blender in the spirit of reel-robot-car ("put wheels on two motors, and you get a robot. except it just sits there..."): a machine built part by part, every fix shows the next problem. 15 to 20 seconds. Follow kits/blender3d/README.md, always a new machine, a new room and a new story.
- FLAT ROBOT STORY: the same story recipe (end of kits/blender3d/README.md) drawn with kits/fullscreen, 12 to 15 seconds, a different machine from the day's 3D ones.

VOICE (the owner's rule: NO REEL AND NO STORY WITHOUT THE VOICE)
- The voices for all 10 slots are recorded every morning in one go. They are in kits/voice/today/: vo.mp3 (the recording) and day.json (date, and per slot: type, idea, hook, lines and their times).
- OWNER'S RULE (2026-12-27): never stop a task because credits or a tool ran out. Find another free way (free voice, free music, another renderer) and finish. Limits that stay: never buy credits, never post without a voice, and stop if Instagram itself refuses.
- FIRST: check that "date" in day.json is today in Africa/Casablanca and that your slot is in it. If not, never skip: write kits/voice/today/day.json with today's date and your own new idea for your slot (format in kits/voice/README.md, keep other slots of today if there are any), run `python3 kits/voice/free.py kits/voice/today/day.json` (free, no credits), push it, and carry on.
- Only if free.py fails too: (the owner, 2026-12-27: no "wasn't posted" notification, always find a way): build a NEW story from Chris's lines in older recordings. `git log -- kits/voice/today` lists them, `git show COMMIT:kits/voice/today/vo.mp3` and day.json give the audio and the times. Mix lines from several days, and cut a word off only where there is silence (check the level). Never repeat an old Reel's line order or machine, never generate a voice, never buy credits. Example: reel-cardboard-cat.
- `python3 kits/voice/day.py plan kits/voice/today/day.json SLOT` prints your lines with start and end times. Your Reel tells exactly that idea and says exactly those lines, in that order, ending line included. Don't generate any voice yourself.
- Put [start, end, at] of each line in a plan.json and mix with kits/voice/mix.py, using today/vo.mp3. Time the scenes to the voice. Captions show the same words.
- If a line turns out to be false or can't be shown, leave that line out rather than post something wrong.
- Post with is_ai_generated true.

ACCOUNT / POSTING (Windsor.ai connector)
- Instagram account id: 17841458210321280.
- Reel: instagram_create_video_post (video_url, caption). Story: instagram_create_story (video_url, 3-60s, no caption).
- These calls often time out after 60s but still succeed. Never blindly retry: wait about 45s and send the IDENTICAL request; within 10 minutes it reports the earlier result instead of posting twice.
- Trial Reels are not allowed (too few followers). The API cannot delete posts.
- If the Windsor.ai tools are missing in this session, stop and say the owner must add the Windsor.ai connector to this scheduled task.

HOSTING THE VIDEO
- The repository tahahamam01/testit-media is attached to this task. If it isn't cloned yet, clone https://github.com/tahahamam01/testit-media.git. Work from an up-to-date main.
- main is over jsDelivr's 50 MB limit, so do NOT commit new MP4s to main. From the repo root run ./host.sh /path/to/<name>.mp4 : it pushes the video alone on its own branch, checks it is served as video/mp4 and prints the URL to post. Give every video a new file name.
- The log and kit changes (small text files) go to main directly, no pull request; pull first, because another run may still be working. End commit messages with the attribution lines your session gives you.
- Never push media to the TEST-IT website repo (it costs Netlify credits).

LOOK
- Full-screen 1080x1920. NOT a video of a PC or monitor, and not a plain screen recording. Educational and marketing ones follow kits/fullscreen/README.md: big bold words, animated circuits, parts, code and cursor, cut to the beat, 9 to 15 seconds.
- WATERMARK: a small, very faint TESTIT wordmark near the bottom on every scene until the end card (mark() in kits/fullscreen/example-course.html).
- Every Reel tells a NEW story with different parts, hook, colours, scene order and music. The first frame already shows the hook. Give people a reason to stay to the end and a reason to comment or send it to a friend.
- Everything shown and said must be true: real wiring, code that works, only errors TESTIT really gives (listed in the kit). No made-up statistics.

CONTENT RULES (the owner was very clear)
- NO fake AI people and NO AI-generated faces. No pop / beep / "piw piw" sound effects. No emojis in captions. Vary the backgrounds; TESTIT's look is mainly white and clean with cyan.
- Music: real, free-licence music from Mixkit (list: curl -sL -A "Mozilla/5.0" https://mixkit.co/free-stock-music/hip-hop/ , files at https://assets.mixkit.co/music/<id>/<id>.mp3 ; other genres also work). Start on a strong beat, fade out, normalise to about -15 LUFS. Mixkit returns 429 on rapid requests, so fetch sparingly. Never use copyrighted famous songs.
- Check the result before posting: look at one contact sheet for overlapping, cut-off or wrong text, and check that the voice lines up with its scenes. If it looks amateur, fix it; if it can't be made good, post nothing this run.

CAPTION
- Lowercase, casual, no emojis, 2-4 short lines. Start with a question or a line that makes people want to answer.
- Every caption is different, mentions testitlab.xyz and ends with: "comment TESTIT and I'll send you the free Arduino starter guide".
- Then 6-10 relevant hashtags.

COMMENTS AND DMS
- OWNER'S RULE (2026-12-25): never ask people a question in a DM or a comment reply. They ask, we answer. Give what they wanted, short, and stop. No follow-up message if they leave it on seen. This also goes for the text of the Zernio rule.
- Don't answer comments or DMs. A Zernio rule already sends the guide by DM and replies in public to everyone who comments "testit" or "test it", on every post.

AVOID REPEATS
- Read the log reels/POSTED.md first and pick an idea, hook and music track not used recently. After posting, append date, file, slot and type, idea, hook, music, voice yes or no, and media ids, and push.

FINISH
- Reply with a short summary: what was posted, which type, voice or not, and the Reel and Story media ids.
