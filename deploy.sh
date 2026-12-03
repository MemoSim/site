#!/usr/bin/env bash
# Publish memosim.com: build the static site, then push it to the gh-pages branch,
# which is what GitHub Pages serves for https://memosim.com.
#
#   ./deploy.sh            build and deploy
#   ./deploy.sh --dry-run  build only
set -euo pipefail
cd "$(dirname "$0")"

REMOTE="${REMOTE:-origin}"
BRANCH="gh-pages"

echo "== building"
python3 build.py

if [[ "${1:-}" == "--dry-run" ]]; then
  echo "build only; nothing pushed"
  exit 0
fi

URL="$(git remote get-url "$REMOTE")"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

echo "== checking out $BRANCH"
if git ls-remote --exit-code --heads "$URL" "$BRANCH" >/dev/null 2>&1; then
  git clone -q --branch "$BRANCH" "$URL" "$TMP"
else
  git clone -q "$URL" "$TMP"
  ( cd "$TMP" && git checkout -q --orphan "$BRANCH" && git rm -rqf . >/dev/null 2>&1 || true )
fi

echo "== syncing build/ -> $BRANCH"
rsync -a --delete --exclude '.git' build/ "$TMP"/

cd "$TMP"
git add -A
if git diff --cached --quiet; then
  echo "nothing changed; Pages already up to date"
  exit 0
fi
git -c commit.gpgsign=false commit -qm "deploy $(date -u +%Y-%m-%dT%H:%M:%SZ)"
git push -q "$URL" "$BRANCH"
echo "== pushed to $BRANCH. GitHub Pages will serve it in a few seconds."
