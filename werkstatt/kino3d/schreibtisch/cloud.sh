#!/bin/bash
# In der Google Cloud Shell:  bash teaser.sh vorschau   oder   bash teaser.sh voll
# Bricht etwas ab: denselben Befehl noch einmal starten, fertige Bilder werden uebersprungen.
set -e
ART=${1:-vorschau}; PAKET=teaser-1.zip; P=hoverpoint-backend; R=europe-west4; B=gs://hoverpoint-backend-render; JOB=teaser-render
if [ "$ART" = voll ]; then W="FPS=24@BREITE=1920@STRAHLEN=160@HOEHE=1080@WALD=700"; N=24; else ART=vorschau; W="FPS=12@BREITE=1280@STRAHLEN=64@HOEHE=720@VORSCHAU=1"; N=9; fi
[ -f "$PAKET" ] || { echo "Datei $PAKET fehlt. Bitte zuerst hochladen (Drei-Punkte-Menue, Hochladen)."; exit 1; }
IMG=$(gcloud run jobs list --project $P --region $R --format=json | grep -o '"image": *"[^"]*render-gpu[^"]*"' | sed 's/.*"\([^"]*\)"$/\1/' | sort -u | tail -1)
[ -n "$IMG" ] || { echo "Image render-gpu nicht gefunden. Bitte diese Zeile an Claude schicken."; exit 1; }
echo "Image: $IMG"; gcloud storage cp "$PAKET" $B/pakete/$PAKET
Z=/daten/film-teaser-$ART
gcloud run jobs deploy $JOB --project $P --region $R --image "$IMG" --gpu 1 --gpu-type nvidia-l4 --no-gpu-zonal-redundancy --cpu 8 --memory 32Gi \
  --tasks $N --parallelism 3 --max-retries 1 --task-timeout 60m \
  --add-volume name=daten,type=cloud-storage,bucket=hoverpoint-backend-render --add-volume-mount volume=daten,mount-path=/daten \
  --set-env-vars "^@^PAKET=pakete/$PAKET@ORDNER=/home/claude/geo@BEFEHL=bash vorbereiten.sh && python3 gpu.py rechnen@ZIEL=$Z@GPU=1@$W"
zeiten(){ gcloud logging read "resource.type=\"cloud_run_job\" AND resource.labels.job_name=\"$JOB\" AND (textPayload:\"##\" OR textPayload:\"KEINE\" OR textPayload:\"rror\" OR textPayload:\"fehlende\")" --project $P --freshness=1d --limit 60 --format 'value(textPayload)' > teaser-zeiten.txt || true; }
date; gcloud run jobs execute $JOB --project $P --region $R --wait || { zeiten; cat teaser-zeiten.txt; echo "Nicht alles fertig. Bitte diese Ausgabe an Claude schicken oder den Befehl noch einmal starten."; exit 1; }
date; gcloud run jobs execute $JOB --project $P --region $R --tasks 1 --wait --update-env-vars "^@^BEFEHL=bash vorbereiten.sh && python3 gpu.py schnitt"
zeiten; gcloud storage cp $B/film-teaser-$ART/teaser.mp4 Teaser_$ART.mp4; cat teaser-zeiten.txt; echo "FERTIG: Teaser_$ART.mp4"; command -v cloudshell >/dev/null && cloudshell download Teaser_$ART.mp4 || true
