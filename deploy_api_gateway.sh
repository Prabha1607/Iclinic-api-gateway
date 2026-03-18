#!/bin/bash

PROJECT_ID="gwx-internship-01"
REGION="us-east1"
SERVICE_NAME="iclinic-api-gateway"
IMAGE="us-east1-docker.pkg.dev/$PROJECT_ID/gwx-gar-intern-01/iclinic-api-gateway:latest"

CONN_NAME="$PROJECT_ID:us-east1:gwx-csql-intern-01"

echo "Building API Gateway Docker image..."
docker build -t $IMAGE .

echo "Pushing Docker image..."
docker push $IMAGE

echo "Deploying $SERVICE_NAME to Cloud Run..."
gcloud run services update $SERVICE_NAME \
  --image=$IMAGE \
  --region=$REGION \
  --project=$PROJECT_ID \
  --service-account gwx-cloudrun-sa-01@$PROJECT_ID.iam.gserviceaccount.com \
  --add-cloudsql-instances $CONN_NAME \
  --env-vars-file .env \
  --min-instances 0 \
  --max-instances 2

gcloud run services add-iam-policy-binding $SERVICE_NAME \
  --region=$REGION \
  --project=$PROJECT_ID \
  --member="allUsers" \
  --role="roles/run.invoker"

echo "API Gateway deployed successfully!"