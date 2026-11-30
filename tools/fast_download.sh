#!/bin/zsh
# Fast, parallel download of every video on a channel. Skips anything already downloaded.
# Usage: ./fast_download.sh <channel-link> [parallel-jobs]
set -uo pipefail
link="${1%%\?*}"; link="${link%/}"
jobs="${2:-4}"
out="$HOME/Downloads/YouTube Channels"
archive="$out/.downloaded.txt"
mkdir -p "$out"; touch "$archive"

for pass in 1 2 3; do
  # Wait for internet if it's down
  until curl -s -o /dev/null --max-time 10 https://www.youtube.com; do echo "No internet, waiting..."; sleep 30; done

  todo=$(mktemp)
  for tab in videos shorts streams; do
    yt-dlp --flat-playlist --print id "$link/$tab" 2>/dev/null
  done | sort -u | while read -r id; do
    grep -q "youtube $id\$" "$archive" || echo "$id"
  done > "$todo"
  left=$(wc -l < "$todo" | tr -d ' ')
  echo "Pass $pass: $left videos left, $jobs at a time"
  (( left == 0 )) && { rm -f "$todo"; break; }

  xargs -P "$jobs" -I{} yt-dlp -q --no-warnings \
    -f "bv*[height<=1080][ext=mp4]+ba[ext=m4a]/bv*[height<=1080]+ba/b" \
    --merge-output-format mp4 -N 4 \
    --download-archive "$archive" --ignore-errors --no-overwrites \
    -o "$out/%(uploader)s/%(upload_date)s - %(title).80s [%(id)s].%(ext)s" \
    "https://www.youtube.com/watch?v={}" < "$todo"
  rm -f "$todo"
done
echo "Finished: $(wc -l < "$archive" | tr -d ' ') videos downloaded."
