# How it works

## 1. Building the dataset

| Step | Tool | Result |
|---|---|---|
| List the channel | `yt-dlp --flat-playlist` | 617 videos: 527 regular, 90 Shorts, 0 live streams |
| Download | `tools/fast_download.sh` | 617 MP4s at up to 1080p (5.0 GB), 4 downloads at a time |
| Captions | `tools/get_transcripts.sh` | YouTube's Hindi auto-captions (`hi-orig`) for 602 videos |
| English videos | yt-dlp with `--sub-langs en-orig` | 7 videos spoken in English keep their English captions instead of a machine translation into Hindi |
| No captions | whisper.cpp `large-v3-turbo`, `-l hi` | 8 videos without captions. Only 1 had speech ("Why Supplements?"); the other 7 were music only, so they were dropped |
| Clean-up | `tools/srt_to_txt.py` plus a regex pass | Removed timestamps, duplicate caption lines, `[Music]` tags, and words repeated 4+ times (a Whisper hallucination) |
| Total | | **610 transcripts, about 850k characters** |

### Notes on the download

- yt-dlp has to be up to date. An older version failed YouTube's "n challenge" check, and downloads were throttled to about 700 KB/s. Updating to 2026.11.23 fixed this.
- `--download-archive` keeps a list of finished videos, so a dropped connection never repeats work. Run the script again and it picks up where it stopped.
- Captions are fetched 3 at a time with `--sleep-requests 1`. Faster than that and YouTube returns HTTP 429 (too many requests).

## 2. The skill

```
User question
   │
   ▼
SKILL.md        persona, voice, language rule, safety, plan format
   │
   ├─► references/knowledge.md     his core rules, each with its source video ID
   │
   ├─► scripts/search.py <words>   ranks the 610 videos by title and transcript matches
   │        English words are expanded to their Devanagari spellings
   │        (protein → प्रोटीन, squat → स्क्वाट, creatine → क्रिएटिन / कृत्रिम …)
   │
   ├─► scripts/search.py --show ID read the 1–3 best transcripts in full
   │
   ▼
Answer in his voice, in the user's language, with
his numbers, clearly labelled extra advice, and video links
```

### Why it's built this way

- **The transcripts are there to look things up, not to load whole.** 850k characters of Hindi is far too much for one context window. So the skill keeps a short summary (`knowledge.md`) always to hand, and searches for the rest.
- **Search is keyword-based.** No embeddings or extra installs are needed, so it works in Claude Code and in Claude.ai's code sandbox.
- **His advice is kept apart from everything else.** Tests showed that a model writing in his voice tends to slip in mainstream advice as if it were his. The skill now makes it label anything that doesn't come from his videos.

### Voice features it reproduces

These are taken from the transcripts:

- Openers like "Dosto…", "Dekho…", "Bhaiya…", "Aap log galti kya karte ho…" and "Main apni baat karun to…"
- Numbered points ("Number one… number two…")
- Concrete numbers: kg × reps, grams of protein, minutes of cardio
- His athletes as proof. Rahul, for example, is pure vegetarian and natural, and squats 250 kg for 12 reps.
- A no-excuses stance on "natural hoon / veg hoon / paise nahi hain", with discipline, hunger and trust between coach and athlete
- Hindi, with English gym terms kept in English
