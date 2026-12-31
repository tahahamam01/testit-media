# Voice for Reels (the owner loves it, 2026-12-23)
One voice for the whole account: ElevenLabs v3 "Chris", through the aitopia connector.

1. Write the script like someone telling a friend: short lines, contractions, a small surprise. Read it once for truth.
2. Price it with `dryRun: true`, then generate ONCE: `generate_audio`, selectedModelId `elevenlabs/v3`, input `{"voice":"Chris","stability":0.5}`. Start with a tag such as `[casual, amused]` and put `[pause]` between lines so they can be cut apart.
   Cost: the estimate says 1 credit per 200 characters, but three scripts of about 190 characters really cost 7 credits (2026-12-24). Plan for 2 to 3 per Reel. The account gets 10 free credits a day for ALL runs, so about 4 voices. Never retry a paid run.
   Do not generate the ending: `cta.mp3` already says "Comment test it, I'll send you the guide." (2.2 s). Join it on with `ffmpeg -i vo.mp3 -i cta.mp3 -filter_complex "[0:a][1:a]concat=n=2:v=0:a=1" vo2.mp3`.
3. `python3 mix.py lines vo.mp3` lists the chunks. Match them to the script in order (a long line can split in two), choose when each starts, and time the scenes to them.
4. `python3 mix.py mix vo.mp3 music.mp3 plan.json aud.m4a` places the lines and dips the music. It refuses overlapping lines.
5. Captions show the same words as the voice. Say "test it" in the script for TESTIT.
6. Post the Reel with `is_ai_generated: true` (Instagram asks for the label on realistic AI voices).

OWNER'S RULE (2026-12-24): NO Reel or Story without the voice.

# The morning recording (one recording for all 10 Reels)
Done every morning by the owner's main session, the only one with the aitopia tools. The posting runs only use the result.
1. `git pull`. Read "What works" in kits/fullscreen/README.md, kits/DAILY.md (today's plan by slot) and the last 30 rows of reels/POSTED.md. Think of 10 new ideas, all different from each other and from the log.
2. Write kits/voice/today/day.json: date (Africa/Casablanca) and for each slot type, idea (2 sentences: what is shown, which parts, which pins, what is the payoff), hook, lines. Slots are 2, 3, 4, 6, 7, 9, 10, 11, 12, 14. Educational: 2, 3, 6, 7, 11, 12 (at least 4 of them "one small thing everybody has seen but can't explain"). Marketing: 9, 14. Robot stories (4, 10): 5 to 6 very short lines in the chain "but it can't..., so we add...". The others: 3. No ending line, it is added. The printed text, tags included, must stay under 1800 characters (the price is about 1 credit per 200, and there are 10 free credits a day). Every line must be true.
3. `python3 day.py text today/day.json` gives the text. dryRun, read the balance, then generate ONCE (elevenlabs/v3, `{"voice":"Chris","stability":0.5}`). If the estimate is above the balance minus 1, shorten lines, then leave out whole slots in this order: 10, 14, 4, 12. Never retry a paid or limited run by yourself. **No credits, or aitopia refuses: never skip the day (the owner, 2026-12-27). Run `python3 free.py today/day.json` instead: a free voice for all slots, times included, then go to step 5.**
4. Download it to a scratch folder, `python3 day.py cut today/day.json raw.mp3`, and read the list: each length must fit its words (about 14 characters a second). Then ALWAYS `python3 align.py today/day.json raw.mp3` (pip install pocketsphinx, in a venv): it finds each line by its words and fixes the times. On 2026-12-25 cut alone had 8 lines shifted by one.
5. Commit today/ to main (it replaces yesterday's) and push.
