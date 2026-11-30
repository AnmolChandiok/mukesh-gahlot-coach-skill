#!/bin/zsh
# Fetch YouTube's Hindi auto-captions for every downloaded video and make plain-text transcripts.
set -uo pipefail
base="$HOME/Downloads/YouTube Channels"
out="$base/Tips By Mukesh Gahlot/Transcripts"
mkdir -p "$out/srt" "$out/txt"
here="${0:A:h}"

for pass in 1 2 3; do
  todo=$(mktemp)
  awk '{print $2}' "$base/.downloaded.txt" | while read -r id; do
    ls "$out/srt/"*"[$id]"*.srt >/dev/null 2>&1 || echo "$id"
  done > "$todo"
  left=$(wc -l < "$todo" | tr -d ' ')
  echo "Pass $pass: $left videos still need captions"
  (( left == 0 )) && { rm -f "$todo"; break; }
  xargs -P 3 -I{} yt-dlp -q --no-warnings --skip-download \
    --write-auto-subs --sub-langs "hi-orig,hi" --convert-subs srt \
    --sleep-requests 1 \
    -o "$out/srt/%(upload_date)s - %(title).80s [%(id)s].%(ext)s" \
    "https://www.youtube.com/watch?v={}" < "$todo"
  rm -f "$todo"
done

python3 -I "$here/srt_to_txt.py" "$out/srt" "$out/txt"
echo "SRT files: $(ls "$out/srt" | wc -l | tr -d ' ')   TXT files: $(ls "$out/txt" | wc -l | tr -d ' ')"
