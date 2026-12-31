# Einmalige Einrichtung (Cloud Shell, von Christian ausgefuehrt). Darf mehrfach laufen.
P=hoverpoint-backend; N=633991788316; B=hoverpoint-backend-render; R=europe-west4; IMG=europe-west3-docker.pkg.dev/$P/hoverpoint/render-gpu:3
S=render-starter@$P.iam.gserviceaccount.com; W=render-worker@$P.iam.gserviceaccount.com; REPO=christianbommersheim/hoverpoint-social
cd "$(dirname "$0")"; gcloud config set project $P
gcloud services enable run.googleapis.com cloudbuild.googleapis.com artifactregistry.googleapis.com iamcredentials.googleapis.com sts.googleapis.com iam.googleapis.com
gcloud storage buckets describe gs://$B >/dev/null 2>&1 || gcloud storage buckets create gs://$B --location=$R --uniform-bucket-level-access
da() { gcloud iam service-accounts describe $1 >/dev/null 2>&1; }
da $S || gcloud iam service-accounts create render-starter --display-name="Render: startet Laeufe (GitHub)"
da $W || gcloud iam service-accounts create render-worker --display-name="Render: rechnet, nur Render-Bucket"
for i in 1 2 3 4 5 6; do da $S && da $W && break; sleep 5; done; sleep 10
set -e
# Rechner und Starter kommen nur an den Render-Bucket, nicht an die App-Daten
for K in $S $W; do gcloud storage buckets add-iam-policy-binding gs://$B --member=serviceAccount:$K --role=roles/storage.objectUser >/dev/null; done
gcloud builds submit . --region=europe-west3 --timeout=2400 --tag=$IMG
gcloud run jobs deploy render-gpu --region=$R --image=$IMG --service-account=$W --gpu=1 --gpu-type=nvidia-l4 --no-gpu-zonal-redundancy --cpu=4 --memory=16Gi --tasks=1 --parallelism=3 --max-retries=1 --task-timeout=3600 --add-volume=mount-path=/daten,type=cloud-storage,bucket=$B --clear-env-vars
gcloud run jobs add-iam-policy-binding render-gpu --region=$R --member=serviceAccount:$S --role=roles/run.jobsExecutorWithOverrides >/dev/null
gcloud projects add-iam-policy-binding $P --member=serviceAccount:$S --role=roles/run.viewer --condition=None >/dev/null
# GitHub darf sich nur aus diesem einen Repo und nur vom Zweig main anmelden, ohne gespeicherten Schluessel
gcloud iam workload-identity-pools describe github --location=global >/dev/null 2>&1 || gcloud iam workload-identity-pools create github --location=global --display-name="GitHub Actions"
gcloud iam workload-identity-pools providers describe hoverpoint-social --location=global --workload-identity-pool=github >/dev/null 2>&1 || gcloud iam workload-identity-pools providers create-oidc hoverpoint-social --location=global --workload-identity-pool=github --issuer-uri=https://token.actions.githubusercontent.com --attribute-mapping="google.subject=assertion.sub,attribute.repository=assertion.repository,attribute.ref=assertion.ref" --attribute-condition="assertion.repository=='$REPO' && assertion.ref=='refs/heads/main'"
gcloud iam service-accounts add-iam-policy-binding $S --role=roles/iam.workloadIdentityUser --member="principalSet://iam.googleapis.com/projects/$N/locations/global/workloadIdentityPools/github/attribute.repository/$REPO" >/dev/null
echo; echo "FERTIG: Automatik ist eingerichtet."
