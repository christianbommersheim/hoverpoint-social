# ab.sh NR BEFEHL-Argumente AUFGABEN MINUTEN SP RAUSCH [leeren]
cd /home/claude/hoverpoint-social; python3 - "$@" <<'P'
import json,sys,glob
nr,bef,auf,mi,sp,ra=sys.argv[1:7];p=[x for x in glob.glob('render-auftraege/*-kitz-1-start.json')][0];j=json.load(open(p));j.update(aufgaben=int(auf),minuten=int(mi),befehl='python3 film.py '+bef);j['umgebung'].update(SP=int(sp),RAUSCH=float(ra))
if len(sys.argv)>7:j['leeren']=True
json.dump(j,open(f'render-auftraege/2026-12-31-kitz-{nr}-start.json','w'),indent=1)
P
rm -rf werkstatt/kino3d/reel-kitz/__pycache__; git add -A render-auftraege werkstatt/kino3d/reel-kitz; git commit -qm "kitz: Auftrag $1"; git pull -q --rebase --autostash; git push -q; git rev-parse --short HEAD
