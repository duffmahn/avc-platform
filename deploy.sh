#!/bin/bash

# AVC Platform Deployment Script
# Deploys to Render.com using the render.yaml blueprint

set -e

echo "=========================================="
echo "AVC Platform - Deployment to Render.com"
echo "=========================================="
echo ""

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Check if render CLI is installed
if ! command -v render &> /dev/null; then
    echo -e "${YELLOW}Render CLI not found. Installing...${NC}"
    
    # Install render CLI
    if [[ "$OSTYPE" == "darwin"* ]]; then
        # macOS
        brew install render
    else
        # Linux
        curl -fsSL https://raw.githubusercontent.com/render-oss/cli/main/install.sh | bash
    fi
fi

# Check if logged in
echo -e "${BLUE}Checking Render authentication...${NC}"
if ! render whoami &> /dev/null; then
    echo -e "${YELLOW}Please log in to Render:${NC}"
    render login
fi

echo -e "${GREEN}✓ Authenticated with Render${NC}"
echo ""

# Deploy using blueprint
echo -e "${BLUE}Deploying AVC Platform blueprint...${NC}"
echo "This will create:"
echo "  • avc-frontend (Static site)"
echo "  • avc-backend (Web service)"
echo "  • avc-valuation (Web service)"
echo "  • avc-monitoring (Web service)"
echo "  • avc-db (PostgreSQL database)"
echo ""

read -p "Continue with deployment? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    render blueprint apply
    
    echo ""
    echo -e "${GREEN}=========================================="
    echo "Deployment initiated!"
    echo "==========================================${NC}"
    echo ""
    echo "Your app will be available at:"
    echo "  • Frontend: https://avc-frontend.onrender.com"
    echo "  • Backend API: https://avc-backend.onrender.com"
    echo "  • API Docs: https://avc-backend.onrender.com/docs"
    echo ""
    echo "Monitor deployment status:"
    echo "  render services list"
    echo ""
    echo "View logs:"
    echo "  render logs --service avc-backend"
else
    echo "Deployment cancelled."
fi
