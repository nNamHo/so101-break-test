#!/usr/bin/env bash
# Export the two files the physics check reads from each run's code tag:
# urdf/so101.urdf and gravity_comp.py, into physics_check/<tag>/.
set -euo pipefail
cd "$(dirname "$0")"
REPO=${REPO:-so101-alloy-eval}
[ -d "$REPO" ] || git clone --quiet https://github.com/nNamHo/so101-alloy-eval.git "$REPO"
git -C "$REPO" fetch --quiet --tags
for tag in alloy-run0 alloy-run2 alloy-run3; do
  mkdir -p "$tag"
  gc=$(git -C "$REPO" ls-tree -r --name-only "$tag" | grep -E '(^|/)gravity_comp\.py$' | head -1)
  git -C "$REPO" show "$tag:urdf/so101.urdf" > "$tag/so101.urdf"
  git -C "$REPO" show "$tag:$gc" > "$tag/gravity_comp.py"
  echo "exported $tag ($gc)"
done
