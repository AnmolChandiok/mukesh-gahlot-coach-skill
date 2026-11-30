#!/bin/zsh
# Download every Short (and only Shorts) from a YouTube channel.
# Usage: ./download_shorts.sh <channel-link> [output-folder]
# Example: ./download_shorts.sh https://www.youtube.com/@somechannel
set -euo pipefail

if [[ $# -lt 1 ]]; then
  echo "Usage: $0 <channel-link> [output-folder]" >&2
  exit 1
fi

link="$1"
# Strip query string, trailing slash, and any tab (/videos, /featured, /streams, /shorts...)
link="${link%%\?*}"
link="${link%/}"
link="$(echo "$link" | sed -E 's#/(videos|featured|streams|shorts|playlists|community|about|live)$##')"
out="${2:-$HOME/Downloads/YouTube Shorts}"
if [[ "${MODE:-shorts}" == "all" ]]; then
  # Channel root = Videos + Shorts + Live tabs together
  shorts_url="$link"
  out="${2:-$HOME/Downloads/YouTube Channels}"
else
  shorts_url="$link/shorts"
fi
mkdir -p "$out"

echo "Downloading (${MODE:-shorts}) from: $shorts_url"
echo "Saving to: $out"

yt-dlp \
  -f "bv*[height<=1080][ext=mp4]+ba[ext=m4a]/bv*[height<=1080]+ba/b" \
  --merge-output-format mp4 \
  --download-archive "$out/.downloaded.txt" \
  --ignore-errors --no-overwrites \
  -o "$out/%(uploader)s/%(upload_date)s - %(title).80s [%(id)s].%(ext)s" \
  "$shorts_url"

echo "Done. Re-run any time: already-downloaded Shorts are skipped."
