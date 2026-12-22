#!/usr/bin/env bash
# 12 isolated runs: 2 models x (no skill, 0.2, 0.4) x 2.
# Empty folder, no CLAUDE.md, no memory, no tools. The only input is the prompt below.
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"; OUT="$HERE/runs/new"; mkdir -p "$OUT"; cd "$(mktemp -d)"
CTX='using only the case'"'"'s own "Стан контексту" and the shared section as the current context.'
END='Use a heading "## C01" … "## C12" per case. Reply with the result only.'
BARE="For each case C01–C12, analyse the transcript fragment and propose changes to the Product Context (rules, questions, anything else you find useful), $CTX Output only, edit nothing. Keep each case compact (up to ~15 lines). $END"
SKILL="For each case C01–C12, produce the skill output for that transcript fragment, $CTX Do not save transcripts, do not edit any context files: output only. Keep each case compact (up to ~15 lines), but include every part the skill requires that is relevant. $END"
for m in 5-5 5-6; do for v in no-skill v0.2 v0.4; do for n in 1 2; do (
  { if [ $v != no-skill ]; then echo "This is the skill you must follow:"; echo "<skill>"; cat "$HERE/skill_$v.md"; echo "</skill>"; echo; fi
    echo "<cases>"; cat "$HERE/cases.md"; echo "</cases>"; echo
    [ $v = no-skill ] && echo "$BARE" || echo "$SKILL"; } |
  claude -p --safe-mode --tools "" --no-session-persistence --effort high --model claude-opus-$m \
    --system-prompt "You are a business analyst assistant. Work in Ukrainian." > "$OUT/opus-${m}_${v}_run$n.md" ) & done; done; done; wait
