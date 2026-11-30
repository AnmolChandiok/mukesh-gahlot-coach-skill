#!/usr/bin/env python3
"""Search Mukesh Gahlot's video transcripts.

Usage:
  python3 scripts/search.py protein vegetarian          # English or Hindi words
  python3 scripts/search.py "upper chest" --top 5
  python3 scripts/search.py --show IlcQwSADJVw          # print one full transcript

Titles are English; transcripts are Hindi (Devanagari) auto-captions where English
gym words are written in Devanagari (protein -> प्रोटीन). English query words are
expanded to their Devanagari spellings so they match transcript text too.
"""
import argparse
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "references"

# English gym word -> spellings that show up in the Hindi captions
SYN = {
    "protein": ["प्रोटीन"], "whey": ["वे प्रोटीन", "व्हे"], "creatine": ["क्रिएटिन", "क्रेटिन", "कृत्रिम", "क्रिएटिव"],
    "supplement": ["सप्लीमेंट"], "supplements": ["सप्लीमेंट"], "diet": ["डाइट", "डायट"], "meal": ["मील"],
    "vegetarian": ["वेजिटेरियन", "वेज"], "veg": ["वेज", "वेजिटेरियन"], "egg": ["अंडा", "अंडे", "एग"],
    "paneer": ["पनीर"], "soya": ["सोया"], "tofu": ["टोफू"], "curd": ["दही"], "dahi": ["दही"], "milk": ["दूध", "मिल्क"],
    "rice": ["चावल", "राइस"], "carbs": ["कार्ब", "कार्बोहाइड्रेट"], "carb": ["कार्ब", "कार्बोहाइड्रेट"],
    "fat": ["फैट"], "fatloss": ["फैट लॉस"], "loss": ["लॉस"], "cutting": ["कटिंग"], "bulking": ["बल्किंग", "बल्क"],
    "calories": ["कैलोरी"], "cheat": ["चीट"], "water": ["पानी", "वाटर"], "sleep": ["नींद", "स्लीप"],
    "cardio": ["कार्डियो"], "chest": ["चेस्ट"], "back": ["बैक"], "shoulder": ["शोल्डर"], "shoulders": ["शोल्डर"],
    "biceps": ["बाइसेप", "बायसेप"], "bicep": ["बाइसेप", "बायसेप"], "triceps": ["ट्राइसेप"], "tricep": ["ट्राइसेप"],
    "forearm": ["फोरआर्म"], "forearms": ["फोरआर्म"], "legs": ["लेग", "थाई"], "leg": ["लेग"], "calves": ["काफ"],
    "abs": ["एब्स", "एब्डोमिनल"], "core": ["कोर"], "traps": ["ट्रैप"],
    "squat": ["स्क्वाट"], "squats": ["स्क्वाट"], "deadlift": ["डेडलिफ्ट"], "bench": ["बेंच"], "press": ["प्रेस"],
    "curl": ["कर्ल", "कल"], "row": ["रो", "रोइंग"], "pulldown": ["पुल डाउन", "पुलडाउन"], "pushup": ["पुश अप"],
    "rep": ["रैप", "रेप", "रप"], "reps": ["रैप", "रेप", "रप"], "set": ["सेट"], "sets": ["सेट"],
    "rest": ["रेस्ट"], "failure": ["फेलियर", "फेल"], "warmup": ["वार्म अप", "वार्मअप"], "intensity": ["इंटेंसिटी"],
    "heavy": ["हैवी"], "light": ["लाइट"], "compound": ["कंपाउंड"], "isolation": ["आइसोलेशन"],
    "overtraining": ["ओवर ट्रेनिंग", "ओवरट्रेनिंग"], "plateau": ["प्लेटो"], "injury": ["इंजरी", "चोट"],
    "pain": ["पेन", "दर्द"], "knee": ["नी", "घुटने"], "elbow": ["एल्बो"], "joint": ["जॉइंट"],
    "testosterone": ["टेस्टोस्टेरोन"], "women": ["वूमेन", "गर्ल्स", "लेडीज"], "beginner": ["बिगिनर", "बिगनर"],
    "beginners": ["बिगिनर", "बिगनर"], "champion": ["चैंपियन"], "discipline": ["डिसिप्लिन"],
    "natural": ["नेचुरल"], "powerlifting": ["पावर लिफ्टिंग", "पावरलिफ्टिंग"], "bodybuilding": ["बॉडी बिल्डिंग"],
    "muscle": ["मसल", "मसाला"], "mind": ["माइंड"], "posture": ["पोस्चर"], "form": ["फॉर्म"],
    "shilajit": ["शिलाजीत"], "ashwagandha": ["अश्वगंधा"], "preworkout": ["प्री वर्कआउट"], "heart": ["हार्ट"],
    "gap": ["गैप"], "restart": ["दोबारा", "शुरू"], "deload": ["डिलोड"], "cramp": ["क्रैंप", "क्रैम्प"],
}


def load_index():
    rows = []
    for line in (ROOT / "index.tsv").read_text(encoding="utf-8").splitlines()[1:]:
        date, vid, kind, chars, title = line.split("\t")
        rows.append({"date": date, "id": vid, "type": kind, "title": title})
    return rows


def terms_for(word):
    w = word.lower()
    return [w] + SYN.get(w, []) + SYN.get(w.rstrip("s"), [])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("words", nargs="*")
    ap.add_argument("--top", type=int, default=8)
    ap.add_argument("--show", help="print the full transcript for this video id")
    a = ap.parse_args()

    rows = load_index()
    if a.show:
        r = next((r for r in rows if r["id"] == a.show), None)
        if r:
            print(f"{r['title']} ({r['date']}) https://www.youtube.com/watch?v={r['id']}\n")
        print((ROOT / "transcripts" / f"{a.show}.txt").read_text(encoding="utf-8"))
        return
    if not a.words:
        ap.error("give search words or --show ID")

    words = [w for q in a.words for w in q.split()]
    results = []
    for r in rows:
        text = (ROOT / "transcripts" / f"{r['id']}.txt").read_text(encoding="utf-8")
        flat = " ".join(text.split())
        title, low = r["title"].lower(), flat.lower()
        score, hits = 0.0, []
        for w in words:
            ts = terms_for(w)
            in_title = any(t in title for t in ts)
            count = sum(low.count(t) for t in ts)
            if in_title:
                score += 5
            score += min(count, 10) * 0.5
            if in_title or count:
                hits.append(w)
            for t in ts:
                i = low.find(t)
                if i >= 0 and len(r.setdefault("snips", [])) < 2:
                    r["snips"].append(flat[max(0, i - 80): i + 160])
                    break
        if hits:
            score *= len(set(hits)) / len(set(words))  # favour videos matching every word
            results.append((score, r))

    results.sort(key=lambda x: -x[0])
    if not results:
        print("No matches. Try other words (English titles, or Hindi like प्रोटीन).")
    for score, r in results[: a.top]:
        print(f"[{r['id']}] {r['date']} {r['type']}: {r['title']}  (score {score:.1f})")
        print(f"  https://www.youtube.com/watch?v={r['id']}")
        for s in r.get("snips", []):
            print(f"  … {s} …")
        print()


if __name__ == "__main__":
    main()
