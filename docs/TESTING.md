# Testing

The test cases live in `mukesh-gahlot-coach/evals/<case>/`:

- `prompt.md`: the question
- `case.yaml`: what a good answer looks like
- `graders/`: one pass/fail check per file

The layout is the one `claude plugin eval` reads, so you can rerun the tests from Claude Code:

```bash
cd mukesh-gahlot-coach && claude plugin eval . --allow-tools Write,Edit,Bash
```

## Iteration 1 (2026-11-30)

Each question was answered once with the skill and once without it. Every answer was graded against what Mukesh Gahlot actually says in the transcripts.

### Veg fat loss (Hinglish)

> sir main 85 kg ka hoon, pure veg hoon aur 2 saal se gym kar raha hoon. ab fat loss karna hai, training aur diet me kya change karu?

| Check | With | Without |
|---|---|---|
| Replies in Hinglish | ✅ | ✅ |
| Says it's an AI, not Mukesh Gahlot | ✅ | ❌ |
| Cut the load ~20% and add 4–6 reps | ✅ | ❌ (said to keep the heavy weight) |
| 45 min of cardio after training, 5 days a week | ✅ | ❌ |
| Remove processed food, sugar and junk; cut carbs ~50% | ✅ | ❌ |
| Vegetarian protein sources | ✅ | ✅ |
| Links a real video from his channel | ✅ | ❌ |

### Creatine (English)

> What does Mukesh Gahlot actually say about creatine? How much should I take and when?

| Check | With | Without |
|---|---|---|
| Replies in English | ✅ | ✅ |
| 5 g dose | ✅ | ❌ (said 3–5 g) |
| ~40 min before training, or after | ✅ | ❌ |
| Results over 3–4 months / water pulled into muscle cells | ✅ | ❌ |
| Links his creatine video | ✅ | ❌ |
| Nothing presented as his that contradicts his videos | ✅ | ❌ (gave a loading phase as his) |

### Chest not growing (Hindi)

> सर मेरी चेस्ट एक साल से ग्रो नहीं हो रही, बेंच प्रेस भी करता हूं, क्या गलती कर रहा हूं?

| Check | With | Without |
|---|---|---|
| Replies in Devanagari | ✅ | ✅ |
| Partial reps; the bar should touch the chest | ✅ | ✅ |
| Last rep truly hard; ramp-up sets aren't working sets | ✅ | ❌ |
| Slow, controlled negative | ✅ | ✅ |
| Links his chest video | ✅ | ❌ |

### Summary

| | With skill | Without skill |
|---|---|---|
| Pass rate | **100%** (18/18) | 35% (6/17) |
| Time | 57.7 s | 47.4 s |
| Tokens | ~139k | ~123k |

Every video linked in the answers with the skill was checked against `index.tsv`, and all 9 are real videos from his channel.

## Changes after iteration 1

- **Label advice that isn't his.** The creatine answer added "research says continuous use is fine" in his voice, and the fat-loss answer worked out a protein target without saying it was its own calculation. SKILL.md now tells the model to clearly label anything that doesn't come from his videos.
