#!/bin/zsh
# Live progress bar for the channel download. Ctrl+C to close (download keeps running).
total=617
dir="$HOME/Downloads/YouTube Channels"
archive="$dir/.downloaded.txt"
width=40
start=$(date +%s)
start_done=$( [[ -f "$archive" ]] && wc -l < "$archive" | tr -d ' ' || echo 0 )

while true; do
  done_n=$( [[ -f "$archive" ]] && wc -l < "$archive" | tr -d ' ' || echo 0 )
  size=$(du -sh "$dir" 2>/dev/null | cut -f1)
  pct=$(( done_n * 100 / total ))
  filled=$(( done_n * width / total ))
  bar=$(printf '%*s' $filled '' | tr ' ' '#')$(printf '%*s' $(( width - filled )) '' | tr ' ' '-')
  elapsed=$(( $(date +%s) - start ))
  got=$(( done_n - start_done ))
  if (( got > 0 )); then
    eta=$(( elapsed * (total - done_n) / got ))
    eta_s=$(printf '%dh %02dm' $((eta/3600)) $((eta%3600/60)))
  else
    eta_s="calculating..."
  fi
  printf '\r[%s] %3d%%  %d/%d videos  %s  ETA %s\033[K' "$bar" $pct $done_n $total "$size" "$eta_s"
  (( done_n >= total )) && { echo "\nAll done!"; break; }
  sleep 2
done
