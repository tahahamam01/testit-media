#!/bin/bash
# Put ONE video online for Instagram and print its URL. Usage: ./host.sh path/to/reel.mp4
# main is over jsDelivr's 50 MB limit, so each video gets its own small commit on its own branch.
set -euo pipefail
f=$1; n=$(basename "$f")
blob=$(git hash-object -w "$f")
dir=$(printf '100644 blob %s\t%s\n' "$blob" "$n" | git mktree)
tree=$(printf '040000 tree %s\treels\n' "$dir" | git mktree)
c=$(git commit-tree "$tree" -m "Host $n")
# some sessions may only push claude/ branches, so fall back to one
git push -q origin "$c:refs/heads/host/${n%.*}" || git push -q origin "$c:refs/heads/claude/host-${n%.*}"
url="https://cdn.jsdelivr.net/gh/tahahamam01/testit-media@$c/reels/$n"
for _ in 1 2 3 4 5; do curl -sfI "$url" | grep -qi '^content-type: video/mp4' && { echo "$url"; exit 0; }; sleep 5; done
echo "not ready: $url" >&2; exit 1
