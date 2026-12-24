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

OWNER'S RULE (2026-12-24, newer than the routine's stored prompt): NO Reel or Story without the voice. Check for the aitopia tools and the credits FIRST, before making anything. If the tools are missing or the credits are used up, post nothing, and notify the owner: say which one it is, and that aitopia has to be added under Connectors in the routine if the tools are missing.

Cheaper (2026-12-24): one recording with the lines of TWO Reels (290 characters, no timestamps, ending from cta.mp3) cost 2 credits in total. Separate recordings cost 2 to 3 each. Put several Reels in one recording when you can.
