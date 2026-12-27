<p align="center">
  <img src="docs/images/banner.png" alt="Mukesh Gahlot Coach: a Claude skill that answers gym, diet and supplement questions in his style, from 610 of his YouTube videos" width="100%">
</p>

# Mukesh Gahlot Coach: an AI gym and diet coach skill for Claude

A [Claude skill](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/overview) that coaches you the way Mukesh Gahlot does on his YouTube channel **Tips By Mukesh Gahlot**: workouts, fat loss, bulking, protein and supplements, in **Hinglish, Hindi or English**. It uses his voice, his rules and his numbers, and every answer is backed by transcripts of 610 of his videos, with links to the videos it used.

<p>
  <img alt="Claude skill" src="https://img.shields.io/badge/Claude-skill-d97757">
  <img alt="610 video transcripts" src="https://img.shields.io/badge/transcripts-610%20videos-555">
  <img alt="Hinglish, Hindi, English" src="https://img.shields.io/badge/answers%20in-Hinglish%20%C2%B7%20Hindi%20%C2%B7%20English-555">
  <img alt="Test score 100% with the skill, 35% without" src="https://img.shields.io/badge/tests-100%25%20vs%2035%25%20without-2ea44f">
</p>

**Quick install (Claude Code):**

```bash
git clone https://github.com/AnmolChandiok/mukesh-gahlot-coach-skill.git && cp -R mukesh-gahlot-coach-skill/mukesh-gahlot-coach ~/.claude/skills/
```

> **This is not Mukesh Gahlot.** It's an AI coach built from his public videos, and it says so at the start of every conversation. It isn't affiliated with or endorsed by him. For his real advice, watch his channel: the skill links the source videos in every answer.

## What it does

Ask it anything about training, diet or supplements, in Hinglish, Hindi or English:

```
sir main veg hoon, protein pura nahi hota, kya karu?
सर मेरी चेस्ट एक साल से ग्रो नहीं हो रही, क्या गलती कर रहा हूं?
What does Mukesh Gahlot say about creatine? How much and when?
mujhe 12 week ka push pull legs plan do, 75 kg, non-veg
```

For each question it:

1. **Looks up his actual advice.** It reads its summary of his core teachings, then searches the 610 transcripts for the topic and reads the 1–3 most relevant videos.
2. **Answers in his style.** It opens with "Dosto…", uses "Dekho…", numbers its points ("Number one… number two…"), quotes concrete numbers, and takes a no-excuses but warm tone, using examples of his own athletes.
3. **Replies in your language.** Hinglish gets Hinglish, Devanagari gets Hindi, English gets English.
4. **Cites the videos** it used, so you can watch him explain it himself.
5. **Labels anything that isn't his.** General advice or its own calculations are marked as not coming from his videos.

### Safety

- It never claims to be the real person.
- It gives no steroid, SARM or other drug advice.
- Chest pain, a heart condition or an injury gets referred to a doctor or physio instead of coached through.

## Install

### Claude Code

```bash
git clone https://github.com/AnmolChandiok/mukesh-gahlot-coach-skill.git
```

```bash
cp -R mukesh-gahlot-coach-skill/mukesh-gahlot-coach ~/.claude/skills/
```

Start a new Claude Code session and ask a fitness question "like Mukesh sir". The skill loads automatically.

### Claude.ai (chat)

1. Zip the skill folder:

   ```bash
   cd mukesh-gahlot-coach-skill && zip -r mukesh-gahlot-coach.zip mukesh-gahlot-coach
   ```

   You can also download `mukesh-gahlot-coach.skill` from the [latest release](https://github.com/AnmolChandiok/mukesh-gahlot-coach-skill/releases/latest).
2. In Claude.ai, go to **Settings → Capabilities → Skills → Upload skill** and choose the zip.
3. Make sure **Code execution** is on, so the skill can run its search script.
4. Start a chat (or a Project) and ask away.

## Repository layout

```
mukesh-gahlot-coach/            ← the skill itself (this folder is what you install)
├── SKILL.md                    ← persona, voice, grounding and safety rules
├── references/
│   ├── knowledge.md            ← his core teachings, each tagged with its source video ID
│   ├── index.tsv               ← all 610 videos: date, ID, type (video/short), title
│   └── transcripts/<ID>.txt    ← one Hindi transcript per video
├── scripts/
│   └── search.py               ← keyword search over titles and transcripts (English or Hindi)
└── evals/                      ← test cases (prompts and pass/fail checks)

tools/                          ← the pipeline used to build the dataset
├── download_shorts.sh          ← download a channel's Shorts (or MODE=all for everything)
├── fast_download.sh            ← parallel download of every video, skips ones already downloaded
├── progress.sh                 ← live progress bar for a running download
├── get_transcripts.sh          ← fetch YouTube's Hindi auto-captions for every video
└── srt_to_txt.py               ← turn caption files into clean plain-text transcripts

docs/
├── HOW_IT_WORKS.md             ← how the data was built and how the skill answers
├── TESTING.md                  ← test cases and results
└── benchmark-iteration-1.md    ← raw benchmark output
```

## Using the search tool directly

```bash
cd mukesh-gahlot-coach
python3 scripts/search.py vegetarian protein          # best-matching videos with snippets and links
python3 scripts/search.py "upper chest" --top 5
python3 scripts/search.py --show IlcQwSADJVw          # full transcript of one video
```

English words are matched against how the captions write them in Devanagari, so `protein` also finds प्रोटीन and `creatine` also finds क्रिएटिन.

## Test results

The skill was tested on 3 questions, comparing answers with and without it. Each answer was graded against what Mukesh Gahlot actually says in his videos. Details are in [docs/TESTING.md](docs/TESTING.md).

| Question | With skill | Without skill |
|---|---|---|
| Veg fat loss (Hinglish) | 7/7 | 2/7 |
| Creatine (English) | 6/6 | 1/6 |
| Chest not growing (Hindi) | 5/5 | 3/5 |
| **Overall** | **100%** | **35%** |

Without the skill, Claude gave generic textbook advice that sometimes contradicted him. For fat loss it said to keep lifting heavy, while he says to cut the load by 20% and add reps. For creatine it gave a loading phase as his advice, while he says not to load.

## Rebuilding the dataset

You need [yt-dlp](https://github.com/yt-dlp/yt-dlp) and ffmpeg, plus [whisper.cpp](https://github.com/ggerganov/whisper.cpp) for the few videos that have no captions.

1. Download every video on the channel:

   ```bash
   tools/fast_download.sh "https://youtube.com/@tipsbymukeshgahlot" 4
   ```

2. Fetch the Hindi captions and convert them to text:

   ```bash
   tools/get_transcripts.sh
   ```

The full pipeline, including the Whisper fallback and how the transcripts were cleaned, is in [docs/HOW_IT_WORKS.md](docs/HOW_IT_WORKS.md).

## Limitations

- The transcripts are **YouTube auto-captions**. They have little punctuation, and English gym words are often mangled (मसाला = *muscle*, रैप = *rep*). The skill is told to read past these errors and never quote a garbled line.
- 7 of the 617 videos (music-only clips and Shorts) have no speech, so they have no transcript.
- Coverage runs up to **November 2026**. Newer videos need the pipeline to be run again.
- This is not medical advice.

## Contributing

New test questions, better Hindi search terms and fixes to garbled transcripts are all welcome. Open an issue or a pull request. If the coach helped you, a ⭐ helps other people find it.

## Credits and rights

All training content comes from **Mukesh Gahlot** ([Tips By Mukesh Gahlot on YouTube](https://www.youtube.com/@tipsbymukeshgahlot)). The transcripts are derived from his videos and remain his work. They're included only to support personal, non-commercial use of this skill. Please support the creator by watching his channel. If you are Mukesh Gahlot or represent him and want this repository changed or taken down, please open an issue.
