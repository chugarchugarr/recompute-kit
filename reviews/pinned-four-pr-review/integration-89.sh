#!/usr/bin/env bash
# Run on a disposable clone, with Docker/Bun installed. No upstream writes.
set -euo pipefail
repo=${1:?usage: integration-89.sh /path/to/disposable-clone}
cd "$repo"
head=20abb0457aaaefe98a0e70a6af3c0fac32d1ca98
base=8af958a874fbdb66d1e513eba12ee02f19507b49
[[ $(git rev-parse HEAD) == "$head" && -z $(git status --porcelain) ]]
git fetch origin main
main=$(git rev-parse origin/main)
printf 'original=%s\nmain=%s\n' "$head" "$main"
git -c user.name='Local review' -c user.email='local-review@example.invalid' rebase --onto "$main" "$base"
printf 'rebased=%s\n' "$(git rev-parse HEAD)"
[[ $(bun --version) == 1.4.4 ]]
bun install --frozen-lockfile
python3 -m pip install --quiet rfc8785 jsonschema
python3 tools/run_conformance.py
# Exact checked-in tree only, not dirty build context.
tag=recompute-review-89:$(git rev-parse --short HEAD)
git archive HEAD | docker build -t "$tag" -
docker run --rm --entrypoint sh "$tag" -ec 'test "$(id -u)" = 10001; command -v forge; command -v cast; command -v gh; test "$(bun --version)" = 1.4.4; python -c "from mcp.server.fastmcp import FastMCP"'
# Full server smoke. Loopback-only ephemeral host port.
cid=$(docker run -d -p 127.0.0.1::7079 "$tag")
trap 'docker rm -f "$cid" >/dev/null 2>&1 || true' EXIT
for i in $(seq 1 30); do
  docker logs "$cid" 2>&1 | grep -q 'Application startup complete' && break
  sleep 1
done
docker logs "$cid" 2>&1 | grep -q 'Application startup complete'
[[ $(docker inspect -f '{{.State.Running}}' "$cid") == true ]]
git diff --exit-code
[[ -z $(git status --porcelain) ]]
printf 'Local smoke passed; run both actual GitHub workflows on candidate and record their run IDs before merge.\n'
