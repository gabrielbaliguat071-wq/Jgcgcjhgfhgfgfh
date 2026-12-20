---
tags: [index]
---
# START HERE

This repo is a **Remotion + Whisper Shorts editing setup**, and this `vault/` folder is its memory (open it in Obsidian, or just read the Markdown). A new session should read this file first, then follow the links.

## What the user wants
Edit podcast/streamer clips into viral vertical Shorts in a **meme / brainrot clipping style**, copying the references they gave and the patterns from researching 50 top Shorts. They give feedback on each version, so check the feedback log in the project note before editing again.

## User preferences
- (2026-12-19) Send each video ONE BY ONE as soon as it is finished, and with EVERY video send its own title (one code block) and its own caption (description + tags, second code block), individually, right after that video. Never batch them. Hook/top text must read human (lowercase, no "X… then Y" formula).
- (2026-12-20) Every video must have 3 things interesting within the first 3 seconds: the text hook, the visual and the audio. Cold open on the best reaction/moment, don't show the payoff (card) first, use b-roll, clean audio (speech clear, music ducked, no clipping). Titles, captions and hashtags must be different for every video. Modo Rips campaign dropped (user: stick with BYB).
- **No colour fades + only a little blur (2026-11-17).** No colour tints that fade in/out (green/red flash fades), no white fade-outs, no darkened/washed footage. Blur only lightly (a short whip is fine; no heavy blurred backgrounds or smeared frames).
- **Frame the person who is ACTUALLY talking (2026-11-01).** Before picking shots, check who speaks each line: run `scripts/voice_diarize.py` (voice clusters) + `scripts/speaker_check.py` (mouth motion per seat), then confirm with a frame strip. Laughing fools the mouth check. If unsure, use the wide shot.
- **Plain words only on screen (2026-11-01).** Captions and 3D text use words an average viewer knows. Swap hobby slang (auto → autograph, redeem → "why the wait", prism, numbered, etc.) for everyday words, or cut the line.
- **Every title + description must be brand new (2026-11-01).** Never reuse or lightly reword one sent before, even for a re-send. Check `vault/04 Projects/Titles used.md` first and add each new one there.
- **(2026-11-25) EVERY clip I send gets BOTH a TITLE and a DESCRIPTION** (title in its own code block; description + required tags/hashtags in a second code block), for every campaign, every time — user reminded again.
- **(2026-11-25) EVERY edit must be LONGER than 15 s** (ClipHouse min; aim 16 s+). Check durations before sending.
- **(2026-11-25) Top-text hooks in meme voice** like the user's own: "Imagine being so good you got gifted YOURSELF 💀" — relatable/ironic framing ("Imagine…", "POV:", "When…") + one CAPS payoff word, true to the clip.
- **(2026-11-25) NEVER a half-done edit:** always pick the BEST clips of the source, hook on all 3 (visual+audio+text) in the first 2–3 s, and the top text itself must be a reason to keep watching (curiosity gap / bold true claim).
- **(2026-11-23) VIRAL RULES for EVERY edit — the first 3 seconds must hook on all three channels:**
  1. **Visual:** open on the most interesting moment of the clip (something happening: a gesture, a reveal, a reaction, a strong face), never a static start.
  2. **Audio:** the first line heard must be the most interesting / surprising line (a question, a bold claim, a number).
  3. **Text:** a top text that makes the viewer stay (curiosity gap, true to the clip).
  - Colour grade only when it fits the clip (don't grade by default). Add SFX and reaction emojis where they add something, so it's never plain. Goal = viral, not random clips.
- **(2026-11-23) ALWAYS and ONLY use the original VverPaldo style** (Guess.tsx: hook → hard-cut flash → looping story, black frame + video box, top line + 💀, one-word captions, punch/tints/flash, standard G67 grade + crops, extras from the resources). User: "always and only use the original vverpaldo style", then "just do the normal one" — don't customise the grade/framing/look per campaign.
- **Captions ALWAYS on screen (2026-11-01):** each word stays until the next word, never blank gaps.
- **Title, description and tags go in chat inside code blocks** (one block for the title, one for description + tags) so the user can tap the copy button. (2026-11-01)
- **Always send a title + description with every video.** The description should be a short story or in-depth explanation (about 3–5 sentences, not too long), followed by tags that boost reach: 8–15 hashtags mixing broad (#shorts #nfl) and niche (#trevorlawrence #jaguars), plus a few plain keyword tags. (2026-10-26)
- **Always send the finished video file directly in chat** (SendUserFile) so they can download it. **(2026-11-17) Every finished video goes straight into this chat, every time, without being asked.** Copy finals to `deliver/` (gitignored) in the repo root and send them from there.
- iOS emoji only; Ref A glow font; whoosh = `fast-whoosh.mp3`, ding = `ding-2.mp3`.
- Music: **podcasts** → one meme song looped, loud (`du-bist-gut-genug.mp3`). **Non-podcasts** → the user's slowed Brazilian phonk list, drop timed to the big reveal (see [[SFX and music library#Music for NON-podcast clips (user's phonk list)]]).
- **Blur (and/or beep) cards until they're revealed**: makes viewers curious who was pulled. Don't name the player in the banner/hook before the reveal.
- Red circle must **really track** the face: use `scripts/track.py` (OpenCV CSRT), never hand-guessed keyframes.
- Add small punch-in zooms on key words (1.1–1.18×), only the relevant part of the frame.
- Big reveal = **green screen flash + falling money (💵💸💰) + ka-ching**, and it has to be **shocking**: white flash, shake, zoom slam, "1 OF 1" stamp. Before it, **build suspense** (slow-mo, heartbeat, riser, trembling zoom, vignette, "WAIT FOR IT", music cut right before the drop).
- **AI narration** (ElevenLabs) on card pulls, **ONLY the "Alex - Young American Male" voice** (`yl2ZDV1MzN4HbQJbMihG`); see [[Card pull playbook#AI narration]].

- **Length (2026-10-31, replaces 15–25): 15–30 s, aim for ~20 s, and the main point/story MUST finish before the video ends.**
- **Length: every Short 15–25 s** (30 s is too long, never under 15 s; go a bit over only if the moment really needs it). (2026-10-25)
- **Card edits: open with a hook clip from the user's hooks folder** (Drive `1DnNI_zX5q7eWpiDOP75SnCMDWNC5xYkI`, local `public/hooks/`). (2026-10-25)
- **Music variety: don't reuse one song for every video.** Rotate through the user's phonk list for card pulls. Podcast music by mood:
  - funny → Du bist gut genug;
  - wholesome → "Blue" (Yung Kai), edited as a **W speed edit** in our usual style;
  - serious → phonk. (2026-10-25)
- **Podcast captions stay in ONE fixed spot** (66% down the video box). Never move them per shot; covering a face sometimes is OK. (2026-10-25, replaces the earlier "under the faces" rule)
- **Podcast: motion-track the speakers**: the crop follows the face of whoever is talking, never random people in the background. `scripts/seat_track.py` only accepts faces near the seat and at seated head height. When people walk around, use wide shots instead. (2026-10-25)
- **Hook clips are ONLY for card pulls**, never in podcast videos. (2026-10-25)
- **W Speed edits:**
  - freeze the screen (`scripts/insert_freeze.py`) and put a **gray overlay** on it;
  - the "W TREVOR ❤️‍🩹" caption lands on Blue's **"I'd imagine we fell in love / under moonlight skies with you"** (song 55.7–65.4 s; the freeze starts on 59.9 s);
  - the narrated action text (*TREVOR WALKS IN*) gets a **keyboard typing SFX** (`sfx/keyboard-typing.mp3`). (2026-10-25)
- **Let the speaker finish the story before the video ends.** End cuts on a finished sentence, even if it runs a bit past 25 s. (2026-10-25)
- **ElevenLabs retries: don't wait long.** If a call is rate-limited, retry after a couple of minutes, not 15–30. On 2026-10-25 an immediate retry worked and two back-to-back calls went through. (2026-10-25)
- **Podcast clips:** use the Ref C layout (black bars, video box, plain top caption "Do you agree with this? 💀", cut-out photos of people mentioned) **on top of** our normal edit style. See [[Reference Shorts#Ref C: podcast layout (user: "for podcast style videos make it like this")]].

- **Card pulls (stream clips from the Backyard Breaks sheet):** follow [[Card pull playbook]] (white banner hook, whip transitions, tracked red circle + arrow, card title stack with price).

## Map
- **Research**
  - [[Shorts analysis - 50 clips]]: the 50 Shorts, views, format, hook and edit notes for each
  - [[Hooks and retention]]: how they hook and keep viewers watching
  - [[Editing playbook]]: what SFX, effects and memes go when and where
  - [[Reference Shorts]]: Refs A–C (A = same show as their footage, C = podcast layout)
  - [[Card pull and clip refs D-G]]: SFX, red circle/arrow tracking, transitions (round 2 training)
- **Style guide**
  - [[Caption style]]: font (Montserrat 800 + glow), keyword colors, iOS emoji
  - [[SFX and music library]]: every sound/music file, when to use it, licensing
  - [[Card pull playbook]]: template for card-pull stream clips
  - [[Edit3 kinetic storytelling compositing]]: **Edit3** (`src/E3Ant.tsx`): kinetic type + story graphics + text/photos behind the speaker; lessons from the 38% STW flop (no ad look, cold-open hook, sound design checklist)
  - [[Glass style]]: **current pick (2026-11-01)**: cinematic full-frame motion design (glass UI cards, serif words behind the head, orbit avatars, 2D football people, B&W beat), from the user's TikTok ref
  - [[Stacked style]]: VverPaldo concept as a split screen (wide shot + red ring on top, close-up below, seam captions with a yellow word box), no colour fades, `viral-short/src/Stack.tsx`
  - [[Meme clip style]]: VverPaldo concept in a full-screen look (white banner, glow captions, iOS emoji, whips), `viral-short/src/Meme.tsx`
  - [[Jorho style]]: copied from 4 Backyard Breaks Shorts: black bars, 💀 top line, one-word colored captions, punch-ins, exposure flash, meme cutouts
  - [[Motion graphics podcast style]]: **preset Edit2** (`src/Edit2.tsx` + `src/plans/edit2/`), the motion-graphics podcast edit, plus research on 6 viral refs
- **Workflow**
  - [[Edit workflow]]: step by step, from Drive link to rendered MP4
  - [[Environment notes]]: cloud-box gotchas (blocked hosts, Chrome path, fonts)
- **Projects**
  - [[NBA GOAT pick]]: Trevor Lawrence podcast clip: seat map, verified timings, **feedback log**
  - [[Cooper Flagg Arrivals 1-1]]: card pull from the sheet
  - [[Batch 1 - 6 big pulls + 6 Trevor clips]]: 12 Shorts from the sheet, how the batch pipeline works, titles/descriptions
  - [[Batch 2 - 6 big pulls + 6 Trevor clips]]: hooks, mood music, face tracking
  - [[Batch 3 - Edit3 4 cards + 4 Trevor]]: Edit3 style on black bars + card pulls, titles/descriptions

## Quick start (new session)
1. Read [[NBA GOAT pick]] (feedback log) and [[Caption style]].
2. `npm install` (and `pip install faster-whisper` if transcribing).
3. Download footage one file at a time with `scripts/drive_dl.sh` (parallel Drive pulls get blocked).
4. Transcribe with `scripts/batch_transcribe.py`.
5. Write a plan:
   - card pull → `src/plans/card/<name>.ts` with `makeCardPlan`;
   - podcast → `src/plans/pod/<name>.ts` with `makePodPlan`.
   Copy an existing plan as the template.
6. Check stills (`scripts/stills.sh`), then render with `scripts/render_card.sh <name>` / `scripts/render_pod.sh <name>`.
7. Send the MP4s in chat, plus titles and descriptions (see [[Batch 1 - 6 big pulls + 6 Trevor clips#Titles + descriptions (sent to user)]]).

## Repo layout
| Path | What |
|---|---|
| `src/plans/pod/*.ts` | podcast edit plans (`make.ts` = `makePodPlan` factory: captions, shots, SFX, music from a short spec) |
| `src/plans/card/*.ts` | card-pull edit plans (`make.ts` = `makeCardPlan` factory: suspense, reveal, narration, banner) |
| `src/activePod.ts`, `src/activeCard.ts` | which plan renders; switch with `node scripts/use-plan.mjs pod\|card <name>` |
| `src/ShortEdit.tsx`, `src/CardPull.tsx` | the Remotion renderers (podcast layout / card-pull layout) |
| `scripts/drive_dl.sh`, `batch_transcribe.py`, `prep_narr.py`, `track.py`, `seat_motion.py`, `stills.sh`, `render_*.sh` | batch pipeline (see [[Batch 1 - 6 big pulls + 6 Trevor clips#How it was built (reuse this)]]) |
| `scripts/transcribe_words.py` | faster-whisper word timestamps → `public/words.json` |
| `scripts/speech_segments.py` | real speech on/off times from the audio (to fix whisper timing) |
| `public/emoji-ios/` | Apple emoji PNGs (160 px) |
| `public/sfx/`, `public/music/` | sound effects and royalty-free music |
| `vault/assets/research/` | contact sheets of the 50 analysed Shorts + the hashtag pool |
| `vault/assets/references/` | full-res frames of the two reference Shorts |
- **Top captions must be creative and NOT about Trevor (2026-11-01).** Write it like a meme about the topic or the player ("This man is better than MJ and LeBron combined", "Real ball knowledge is knowing who the GOAT is"), never "Trevor's NBA GOAT". Every clip gets a new one.
- **VverPaldo Trevor batch tv5 (2026-11-17):** see [[Trevor x5 VverPaldo (Nov 17)]].
- **Keep usage low (2026-11-01):** batch similar clips in one file, check ONE stills grid per batch, render in one queue, no re-checks unless something is clearly broken.
- Campaign rule: Shorts must be 15 s+ (aim 16+). Never ship under 15 s.

## Clip choice + loudness (user, 2026-11-19)
- Every clip must be FUNNY and engaging — a moment people will actually watch to the end. Skip moments that are only informative.
- Don't make the volume too high: master to -16 LUFS / -2 dB true peak (was -14 / -1.5). Render scripts updated (render_youngla*, render_marlon).
- Keep videos short — "just enough" (~18-25 s), no filler (user, 2026-11-19). Funny ones get meme SFX on the beats (record scratch, huh, fahhh, oh hell nah, awk).
