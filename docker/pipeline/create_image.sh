#!/bin/bash
set -e

# Variables for local build
export CI_REGISTRY="registry.gitlab.com"
export CI_REGISTRY_USER="glpat--EMJ0KBDhTUqw-sU8wk3LW86MQp1OmI0ZGExCw.01.120kbp43n"
export CI_REGISTRY_PASSWORD="glpat--EMJ0KBDhTUqw-sU8wk3LW86MQp1OmI0ZGExCw.01.120kbp43n"
export CI_REGISTRY_IMAGE="$CI_REGISTRY/kdg-ti/inf-curriculum/domain-integration/integration-5/2025-2026/team15/tictactoe-backend"
export FRONT_IMAGE="$CI_REGISTRY_IMAGE/frontend:latest"
export API_IMAGE="$CI_REGISTRY_IMAGE/api:latest"

# Login to GitLab container registry
echo $CI_REGISTRY_PASSWORD | docker login -u $CI_REGISTRY_USER $CI_REGISTRY --password-stdin

echo $FRONT_IMAGE

# Build and push frontend
docker build -t $FRONT_IMAGE ../../frontend/frontend-vite
docker push $FRONT_IMAGE

# Build and push API
docker build -t $API_IMAGE ../..
docker push $API_IMAGE