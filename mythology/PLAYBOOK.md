# Hindu Mythology Daily Build

The scheduled Claude task follows this file every evening. It makes tomorrow's two videos, queues them, and pushes. Posting is automatic after that.

## 1. Set Up

```bash
cd <repo> && git pull -q
bash mythology/setup.sh
```

Read `channels/hindu-mythology/brand.yaml`, the month's file in `channels/hindu-mythology/topics/`, and `mythology/used.json`.

## 2. Pick Tomorrow's Topics

- Take the two rows dated tomorrow (India date). The **AM** row goes to the 08:30 slot and the **PM** row to 19:30.
- Skip any topic already listed in `used.json > made`.
- For a festival row, confirm the date on Drik Panchang before writing. If it moved, swap that row with the nearest story row and note it in the commit message.

## 3. Fact-Check Before Writing

- Search the story in at least two sources before writing a line. Prefer the original text (Valmiki Ramayana, Mahabharata Critical Edition, the named Purana) over blogs.
- Label each beat as scripture (name the text and book or chapter), popular text (Ramcharitmanas, vrat katha) or tradition (लोक परंपरा / मान्यता). Use "कथा है" or "मान्यता है" in the voiceover for anything that is not scripture.
- Never invent a fact, a quote, a date or a ritual. If a detail can't be verified, leave it out.
- Spellings: माणबसा and माण with ण.

## 4. Write The Script

- Hindi voiceover in Devanagari, female voice `hf_alpha`, under 2:59. This full video goes to YouTube and Facebook.
- **Instagram cut**: Instagram's API refuses reels over about 90 seconds (every one over 1:31 was refused on 5 and 6 Dec 2026). When the full video is over 88 seconds, also make a 75 to 88 second cut for Instagram. Keep the story full and intact: drop the source scene and any source mention, then tighten the wording sentence by sentence. Never cut a story beat. Copy the folder to `<folder>-ig`, rewrite the `SCRIPT` in its `voice.py` (paths pointing at the new folder), remove the source scene from its `scenes.py` `SCENES` and fix its timing path, then voice, render and mix it the same way. Pass the result as `ig_video` to `queue_add.py`.
- **Hook first**: the opening line is the curiosity question, never the event name. Example: "गणेश भगवान ने चंद्रमा को श्राप क्यों दिया? और क्या है गणाधिप संकष्टी चतुर्थी का महत्व?"
- Use "Lord" and "Goddess" in English captions. In Hindi use भगवान and देवी.
- **Two-part topics** (marked "Part 1/2" in the topic file): part 1 must be a complete story on its own. The last line can say "भाग 2: आज शाम" or "भाग 2: कल". Never "follow for part 2".
- **Banned**: watch till end, send to someone, follow for more, like and share, comment below, or any other engagement bait.

## 5. Draw And Render

- Copy the nearest past video folder under `/home/claude/` (for example `sankashti/` for Ganesha, `draupadi/` for Krishna, `brahma/` for temples, `tulsi/` for Vishnu) and write new `voice.py`, `scenes.py` and `cover.py` in a new folder.
- Reuse characters through `importlib` from the past folders (`ganesha()` in `ganesha/scenes.py`, `krishna()` in `draupadi/scenes.py`, `brahma()` in `brahma/scenes.py`, `woman()`, `deity()`, `prince()`, `monkey()`, `ascetic()`, `asura()` in the shared libs). Add a new character only when a topic needs one, and give it its own function so later videos can reuse it.
- **Motion every few seconds**: camera push and pan from `common_v.Story.cam`, a flash on each cut, and at least one action in every scene (falling, flying, glowing, waning, walking).
- **Palette**: use the palette in `brand.yaml` for the topic's deity or theme. If the previous video used the same palette, use the next closest one. Record it in `used.json > recent_palettes` (keep the last 6).
- Minimal on-screen text: captions plus at most one tag and one source card per scene. No source card in the Instagram cut.
- Captions at y=1640, never over faces. Font `Hind` via `VFONT=Hind`.
- Before the full render, draw 8 to 12 still frames at the busiest moments and look at them. Fix overlaps first.
- Render with the folder's `render.py`, join scenes with ffmpeg concat (`-c copy`), and mix the voice with `synth_bed` at -22 dB using `render/audio.py`. Mux the final file with `-c:a aac -ar 48000 -ac 2 -b:a 128k -movflags +faststart`. The post step re-encodes a copy to Instagram's Reels spec anyway.

## 6. Cover

The cover is mandatory on all three platforms. The post code sets it as the YouTube thumbnail, the Instagram reel cover and the Facebook thumbnail, and keeps retrying any that are missing.

- `common_v.cover()`, 1080x1920.
- Yellow banner on top with the day's greeting, for example "गीता जयंती की शुभकामनाएँ". If the topic is not tied to that day's event, use a topic banner such as "महाभारत कथा", "शिव पुराण कथा" or "मंदिर कथा". Never a greeting for an unrelated festival.
- Big two-line hook text in the centre, the main character in the middle third.

## 7. Captions And Metadata

**Instagram and Facebook caption**, exactly this layout:

```
<greeting> 🙏

<paragraph, 60 to 110 words, Hindi, hook first, sources named>

<greeting> 🙏

#h1 #h2 #h3 #h4 #h5

.
.
.
.
.
.
.
.
.

<keyword list without #: topic words, then: explore explorepage explorepage✨ viral viralreels trending trendingreels reels reelsinstagram reelitfeelit reelkarofeelkaro instareels instagood instadaily instagram fyp foryou foryoupage viralvideo trendingnow reelsindia indianreels instaindia reelsvideo reelstrending explorereels feedfeed igreels dailyreels contentcreator>
```

- Exactly 5 hashtags, the first is `#hindumythology`. No "Hashtags" label line above them.
- For a story not tied to an event, the greeting line is the topic banner plus 🙏, for example "महाभारत कथा 🙏".

**YouTube**:
- Title: the hook question in Hindi, then ` | ` and the topic in Hindi, under 100 characters.
- Description: the caption paragraph, a blank line, "स्रोत:" with each source on its own line (text and chapter, or "लोक परंपरा"), a blank line, then `#HinduMythology #PauranikKatha #Shorts` plus two topic hashtags.
- Tags: 15 to 25 from `brand.yaml > youtube > tag_pool` plus topic tags.

## 8. Queue And Push

For each video write an entry file and add it:

```bash
python mythology/queue_add.py /tmp/entry-am.json
python mythology/queue_add.py /tmp/entry-pm.json
```

`publish_at` is `<date>T03:00:00Z` for AM and `<date>T14:00:00Z` for PM. Each call pushes the video, cover and entry to a temporary branch `hm-drop/<id>`. `hm-intake.yml` moves them into the release and the queue, uploads to YouTube with the slot time and deletes the branch. Don't try to create releases from the session: they're blocked there.

Then copy the new folder's `voice.py`, `scenes.py`, `render.py`, `cover.py` and `timing.json` to `mythology/studio/<folder>/`, update `used.json`, and commit and push those to `main` as `Archana Panda <103558334+archanacontent@users.noreply.github.com>` with the message `Hindu Mythology: <date>`. No co-author line. Never commit video or image files to `main`.

`hm-post.yml` posts to Instagram and the Facebook Page at each slot.

## 9. Report

Send one short message: the two titles, their slots, and anything skipped or swapped and why. If a video failed, say which and why, and don't queue a half-finished file.
