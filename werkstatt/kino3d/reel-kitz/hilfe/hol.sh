# hol.sh NAME NR datei datei …
cd /home/claude/hoverpoint-social; N=$1; NR=$2; shift 2; D=$(python3 -c "import json,sys;print(json.dumps(sys.argv[1:]))" "$@")
echo "{\"art\":\"holen\",\"name\":\"$N\",\"dateien\":$D}" > render-auftraege/$(date +%Y-%m-%d)-$N-$NR-holen.json
git add render-auftraege; git commit -qm "$N: abholen $NR"; git pull -q --rebase --autostash; git push -q; H=$(git rev-parse HEAD)
for i in $(seq 1 30); do sleep 10; s=$(gh api "repos/christianbommersheim/hoverpoint-social/actions/runs?head_sha=$H" -q '.workflow_runs[0].status+" "+(.workflow_runs[0].conclusion//"")' 2>/dev/null); [ "${s%% *}" = completed ] && break; done; echo "$s"
git fetch -q origin "+refs/heads/render-ergebnis/$N:refs/remotes/origin/render-ergebnis/$N"; rm -rf /tmp/erg_$N; mkdir -p /tmp/erg_$N; git archive origin/render-ergebnis/$N | tar x -C /tmp/erg_$N; ls /tmp/erg_$N; python3 - <<P
import json;s=json.load(open('/tmp/erg_$N/stand.json'));print(s['bilder'],s['dateien'][:15]);[print(l) for l in s['laeufe'][:3]]
P
grep -h "BILD\|Karte\|Error\|ENDE\|Aufbau" /tmp/erg_$N/protokoll/* | tail -40
