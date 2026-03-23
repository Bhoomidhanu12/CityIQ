#!/bin/bash
# =============================================================
# CityIQ - Complete Deployment Script
# Run: chmod +x deploy.sh && ./deploy.sh
# =============================================================

set -e  # Exit on error

echo ""
echo "🌆 CityIQ - ADK + MCP Deployment Script"
echo "========================================"
echo ""

# ---- CONFIG: Edit these ----
PROJECT_ID="${GOOGLE_CLOUD_PROJECT:-your-project-id}"
REGION="us-central1"
MCP_SERVICE_NAME="cityiq-mcp-server"
AGENT_SERVICE_NAME="cityiq-agent"
# ----------------------------

# Check gcloud is installed
if ! command -v gcloud &> /dev/null; then
    echo "❌ gcloud CLI not installed. Install from: https://cloud.google.com/sdk/docs/install"
    exit 1
fi

echo "📋 Project: $PROJECT_ID"
echo "📍 Region:  $REGION"
echo ""

# Set project
gcloud config set project $PROJECT_ID

# Enable required APIs
echo "🔧 Enabling GCP APIs..."
gcloud services enable \
    run.googleapis.com \
    artifactregistry.googleapis.com \
    cloudbuild.googleapis.com \
    iam.googleapis.com \
    --quiet

echo ""
echo "🚀 Step 1/3: Deploying MCP Server..."
echo "--------------------------------------"

gcloud run deploy $MCP_SERVICE_NAME \
    --source . \
    --dockerfile Dockerfile.mcp \
    --region $REGION \
    --allow-unauthenticated \
    --port 8000 \
    --memory 512Mi \
    --cpu 1 \
    --min-instances 0 \
    --max-instances 5 \
    --quiet

# Get MCP server URL
MCP_URL=$(gcloud run services describe $MCP_SERVICE_NAME \
    --region $REGION \
    --format 'value(status.url)')

echo ""
echo "✅ MCP Server deployed: $MCP_URL"

echo ""
echo "🚀 Step 2/3: Deploying ADK Agent..."
echo "--------------------------------------"

gcloud run deploy $AGENT_SERVICE_NAME \
    --source . \
    --region $REGION \
    --allow-unauthenticated \
    --port 8080 \
    --memory 1Gi \
    --cpu 1 \
    --min-instances 0 \
    --max-instances 10 \
    --set-env-vars "MCP_SERVER_URL=${MCP_URL}/sse,GOOGLE_CLOUD_PROJECT=${PROJECT_ID}" \
    --quiet

# Get Agent URL
AGENT_URL=$(gcloud run services describe $AGENT_SERVICE_NAME \
    --region $REGION \
    --format 'value(status.url)')

echo ""
echo "========================================"
echo "🎉 DEPLOYMENT COMPLETE!"
echo "========================================"
echo ""
echo "🌆 Agent URL (submit this): $AGENT_URL"
echo "🔧 MCP Server URL:          $MCP_URL"
echo ""
echo "📋 Step 3/3: Quick test..."
echo ""

# Test the deployment
curl -s -X POST "$AGENT_URL/query" \
    -H "Content-Type: application/json" \
    -d '{"message": "Tell me about Hyderabad"}' | python3 -m json.tool 2>/dev/null || echo "Test sent! Check the URL above."

echo ""
echo "========================================"
echo "📌 SUBMISSION DETAILS:"
echo "  Cloud Run URL: $AGENT_URL"
echo "  GitHub Repo:   https://github.com/YOUR_USERNAME/mcp-city-agent"
echo "========================================"
