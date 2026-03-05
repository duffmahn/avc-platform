#!/bin/bash

# AVC Platform Startup Script
# Runs all services locally without Docker

echo "=========================================="
echo "AVC Platform - Starting Services"
echo "=========================================="

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Create virtual environments if they don't exist
echo -e "${BLUE}Setting up Python virtual environments...${NC}"

# Backend venv
if [ ! -d "backend/venv" ]; then
    python3 -m venv backend/venv
fi
source backend/venv/bin/activate
pip install -q -r backend/requirements.txt
deactivate

# Valuation service venv
if [ ! -d "valuation-service/venv" ]; then
    python3 -m venv valuation-service/venv
fi
source valuation-service/venv/bin/activate
pip install -q -r valuation-service/requirements.txt
deactivate

# Monitoring service venv
if [ ! -d "monitoring-service/venv" ]; then
    python3 -m venv monitoring-service/venv
fi
source monitoring-service/venv/bin/activate
pip install -q -r monitoring-service/requirements.txt
deactivate

echo -e "${GREEN}Dependencies installed!${NC}"
echo ""

# Function to start a service
start_service() {
    local name=$1
    local dir=$2
    local port=$3
    local delay=$4
    
    echo -e "${BLUE}Starting $name on port $port...${NC}"
    cd $dir
    
    # Run in background with venv
    ../$dir/venv/bin/python main.py > /dev/null 2>&1 &
    local pid=$!
    
    # Wait for service to start
    sleep $delay
    
    # Check if running
    if kill -0 $pid 2>/dev/null; then
        echo -e "${GREEN}✓ $name started (PID: $pid)${NC}"
        echo $pid >> /tmp/avc-pids
    else
        echo -e "${YELLOW}✗ $name failed to start${NC}"
    fi
    
    cd ..
}

# Clear previous PIDs
rm -f /tmp/avc-pids

# Start backend API
echo ""
echo -e "${YELLOW}Starting Backend Services...${NC}"

echo -e "${BLUE}Starting Backend API on port 8000...${NC}"
cd backend
../backend/venv/bin/uvicorn main:app --host 0.0.0.0 --port 8000 --reload > /tmp/avc-backend.log 2>&1 &
BACKEND_PID=$!
echo $BACKEND_PID >> /tmp/avc-pids
cd ..
sleep 3
if kill -0 $BACKEND_PID 2>/dev/null; then
    echo -e "${GREEN}✓ Backend API started (PID: $BACKEND_PID)${NC}"
else
    echo -e "${YELLOW}✗ Backend API failed to start (check /tmp/avc-backend.log)${NC}"
fi

# Start valuation service
echo -e "${BLUE}Starting Valuation Engine on port 8001...${NC}"
cd valuation-service
../valuation-service/venv/bin/uvicorn main:app --host 0.0.0.0 --port 8001 > /tmp/avc-valuation.log 2>&1 &
VALUATION_PID=$!
echo $VALUATION_PID >> /tmp/avc-pids
cd ..
sleep 2
if kill -0 $VALUATION_PID 2>/dev/null; then
    echo -e "${GREEN}✓ Valuation Engine started (PID: $VALUATION_PID)${NC}"
else
    echo -e "${YELLOW}✗ Valuation Engine failed to start (check /tmp/avc-valuation.log)${NC}"
fi

# Start monitoring service
echo -e "${BLUE}Starting Monitoring Service on port 8002...${NC}"
cd monitoring-service
../monitoring-service/venv/bin/uvicorn main:app --host 0.0.0.0 --port 8002 > /tmp/avc-monitoring.log 2>&1 &
MONITORING_PID=$!
echo $MONITORING_PID >> /tmp/avc-pids
cd ..
sleep 2
if kill -0 $MONITORING_PID 2>/dev/null; then
    echo -e "${GREEN}✓ Monitoring Service started (PID: $MONITORING_PID)${NC}"
else
    echo -e "${YELLOW}✗ Monitoring Service failed to start (check /tmp/avc-monitoring.log)${NC}"
fi

echo ""
echo -e "${YELLOW}Starting Frontend...${NC}"
cd frontend
npm install --silent 2>&1 | tail -5
npm start &
FRONTEND_PID=$!
echo $FRONTEND_PID >> /tmp/avc-pids
cd ..

sleep 8

# Check if frontend started
if kill -0 $FRONTEND_PID 2>/dev/null; then
    echo -e "${GREEN}✓ Frontend started (PID: $FRONTEND_PID)${NC}"
else
    echo -e "${YELLOW}✗ Frontend failed to start${NC}"
fi

echo ""
echo "=========================================="
echo -e "${GREEN}AVC Platform is running!${NC}"
echo "=========================================="
echo ""
echo "Access the application:"
echo "  • Frontend:     http://localhost:3000"
echo "  • Backend API:  http://localhost:8000"
echo "  • API Docs:     http://localhost:8000/docs"
echo "  • Valuation:    http://localhost:8001"
echo "  • Monitoring:   http://localhost:8002"
echo ""
echo "Sample Data:"
echo "  • Borrower: John Smith (john.smith@example.com)"
echo "  • Vehicle: 1989 Porsche 911 (WP0AB2A9XKS123456)"
echo "  • Loan: APP-2024-0001 - $60k at 60% LTV"
echo ""
echo "Logs:"
echo "  • Backend:    /tmp/avc-backend.log"
echo "  • Valuation:  /tmp/avc-valuation.log"
echo "  • Monitoring: /tmp/avc-monitoring.log"
echo ""
echo "Press Ctrl+C to stop all services"
echo ""

# Wait for user to press Ctrl+C
trap "echo ''; echo 'Stopping services...'; kill $(cat /tmp/avc-pids 2>/dev/null) 2>/dev/null; rm -f /tmp/avc-pids; exit" INT

wait
