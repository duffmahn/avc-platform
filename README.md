# AVC - Appreciating Vehicle Credit Platform

A full-stack secured lending platform for high-value appreciating vehicles, featuring automated underwriting, real-time collateral valuation, and margin-call monitoring.

## Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           AVC PLATFORM                                        │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                              │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐   │
│  │   React     │    │  FastAPI    │    │  Valuation  │    │  Monitoring │   │
│  │  Frontend   │◄──►│   Backend   │◄──►│   Engine    │    │   Service   │   │
│  │   :3000     │    │   :8000     │    │   :8001     │    │   :8002     │   │
│  └─────────────┘    └──────┬──────┘    └─────────────┘    └─────────────┘   │
│                            │                                                │
│                            ▼                                                │
│                   ┌─────────────────┐                                       │
│                   │   PostgreSQL    │                                       │
│                   │      :5432      │                                       │
│                   └─────────────────┘                                       │
│                            │                                                │
│                   ┌─────────────────┐                                       │
│                   │     Redis       │                                       │
│                   │      :6379      │                                       │
│                   └─────────────────┘                                       │
│                                                                              │
└─────────────────────────────────────────────────────────────────────────────┘
```

## 🚀 Quick Start

### Option 1: Deploy to Cloud (Recommended for Sharing)

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/YOURUSERNAME/avc-platform)

**One-click deploy** - Free hosting, no credit card required.

### Option 2: Run Locally

#### Prerequisites
- Python 3.11+, Node.js 18+, npm
- No Docker required (uses SQLite)

#### Start Everything
```bash
cd avc-platform
./start.sh
```

#### Or Run Individual Services
```bash
# Terminal 1 - Backend
cd backend
../backend/venv/bin/uvicorn main:app --host 0.0.0.0 --port 8000

# Terminal 2 - Valuation Service  
cd valuation-service
../valuation-service/venv/bin/uvicorn main:app --host 0.0.0.0 --port 8001

# Terminal 3 - Monitoring Service
cd monitoring-service
../monitoring-service/venv/bin/uvicorn main:app --host 0.0.0.0 --port 8002

# Terminal 4 - Frontend
cd frontend
npm start
```

### 2. Access the Application

| Service | URL | Description |
|---------|-----|-------------|
| Frontend | http://localhost:3000 | React web application |
| Backend API | http://localhost:8000 | Main API with docs at `/docs` |
| Valuation Service | http://localhost:8001 | Valuation engine |
| Monitoring Service | http://localhost:8002 | Margin call monitoring |
| PostgreSQL | localhost:5432 | Database (avc/avc_secret_password) |
| Redis | localhost:6379 | Cache |

### 3. API Documentation

Once running, access interactive API docs:
- Backend API: http://localhost:8000/docs
- Valuation Service: http://localhost:8001/docs
- Monitoring Service: http://localhost:8002/docs

## 📖 Documentation

New to AVC? Start here:
- **About Page** (included in app): Complete documentation of what was built
- **API Docs** (`/docs` on backend): Interactive Swagger documentation
- **System Design Doc**: See `AVC_SYSTEM_DESIGN.md` for full architecture

## Features

### Core Functionality

- **Loan Applications**: Submit and track loan applications
- **Underwriting Engine**: Automated credit decisions with LTV calculations
- **Valuation Engine**: Multi-source vehicle valuations (Hagerty, Bring-a-Trailer, Auctions)
- **Compliance Checklist**: Pre-funding requirements tracking
- **Margin Call Monitoring**: Automated LTV monitoring with cure workflows
- **Portfolio Analytics**: Dashboard with concentration risk reporting

### Vehicle Tiers

| Tier | Description | Max LTV |
|------|-------------|---------|
| S | Supercar/Hypercar (Ferrari, etc.) | 60% |
| A | Blue-chip classics (Porsche 911, etc.) | 60% |
| B | Strong appreciation potential | 50% |
| C | Stable/value-holding | 40% |

### Underwriting Rules

- Minimum credit score: 680
- Maximum DTI: 43%
- Minimum annual income: $75,000
- LTV adjusted for condition, mileage, modifications, market trend

### Margin Call Workflow

1. **Trigger**: LTV exceeds 75%
2. **Notification**: Immediate alert to borrower and risk team
3. **Cure Period**: 10 days to cure
4. **Escalation**: Day 30 to collections if unresolved

## Sample Data

The platform comes pre-loaded with sample data:

### Borrowers
- John Smith (Credit: 750, Income: $150k)
- Sarah Johnson (Credit: 720, Income: $200k)
- Classic Car Collectors LLC (Business)

### Vehicles
- 1989 Porsche 911 Carrera 4 (Tier A, $100k value)
- 1995 Acura NSX (Tier B, $85k value)
- 1987 Ferrari Testarossa (Tier S, $175k value)
- 2005 Aston Martin DB9 (Tier B, $45k value)
- 2000 Chevrolet Corvette Z06 (Tier C, $35k value)

### Loans
- APP-2024-0001: $60k on Porsche 911 at 60% LTV (Active)
- APP-2024-0002: $50k on NSX at ~59% LTV (Margin Call - Active)
- APP-2024-0003: $100k on Ferrari (Approved, pending funding)
- APP-2024-0004: $75k on Aston Martin (Under Review)

## API Examples

### Submit Loan Application

```bash
curl -X POST http://localhost:8000/api/v1/applications \
  -H "Content-Type: application/json" \
  -d '{
    "borrower_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "vin": "WP0AB2A9XKS123456",
    "amount_requested": 60000,
    "term_months": 60
  }'
```

### Get Vehicle Valuation

```bash
curl http://localhost:8000/api/v1/valuations/WP0AB2A9XKS123456
```

Response:
```json
{
  "vin": "WP0AB2A9XKS123456",
  "composite_value": 100000,
  "confidence_score": 0.88,
  "sources": [
    {"source": "hagerty", "value": 98000, "weight": 0.30},
    {"source": "bring_a_trailer", "value": 105000, "weight": 0.40},
    {"source": "auction", "value": 99000, "weight": 0.25}
  ],
  "market_trend": "appreciating"
}
```

### Run Underwriting

```bash
curl -X POST http://localhost:8000/api/v1/loans/{loan_id}/underwrite
```

### Trigger Margin Call Monitoring

```bash
curl -X POST http://localhost:8002/api/v1/monitoring/run
```

## Development

### Project Structure

```
avc-platform/
├── docker-compose.yml          # Orchestrates all services
├── README.md
├── backend/                    # Main FastAPI application
│   ├── Dockerfile
│   ├── main.py                # API endpoints
│   ├── models.py              # SQLAlchemy models
│   ├── schemas.py             # Pydantic schemas
│   ├── database.py            # DB connection
│   └── requirements.txt
├── valuation-service/          # Valuation engine microservice
│   ├── Dockerfile
│   ├── main.py
│   └── requirements.txt
├── monitoring-service/         # Margin call monitoring
│   ├── Dockerfile
│   ├── main.py
│   └── requirements.txt
├── frontend/                   # React application
│   ├── Dockerfile
│   ├── package.json
│   ├── public/
│   └── src/
│       └── App.js
└── database/
    └── init/
        ├── 01_schema.sql      # Database schema
        └── 02_seed_data.sql   # Sample data
```

### Running Tests

```bash
# Backend tests
cd backend
pip install -r requirements.txt
pytest

# Frontend tests
cd frontend
npm test
```

### Adding New Features

1. **Database Changes**: Add migrations to `database/init/`
2. **API Endpoints**: Add to `backend/main.py`
3. **Valuation Sources**: Extend `valuation-service/main.py`
4. **Monitoring Jobs**: Add to `monitoring-service/main.py`
5. **UI Components**: Add to `frontend/src/App.js`

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection string | postgresql://avc:avc_secret_password@postgres:5432/avc_db |
| `REDIS_URL` | Redis connection string | redis://redis:6379/0 |
| `VALUATION_SERVICE_URL` | Valuation service endpoint | http://valuation-service:8001 |
| `MONITORING_SERVICE_URL` | Monitoring service endpoint | http://monitoring-service:8002 |
| `SECRET_KEY` | JWT signing key | your-secret-key |
| `DEBUG` | Debug mode | true |

## Troubleshooting

### Services not starting

```bash
# Check logs
docker-compose logs -f backend
docker-compose logs -f postgres

# Rebuild everything
docker-compose down -v
docker-compose up --build
```

### Database connection issues

```bash
# Reset database (WARNING: loses all data)
docker-compose down -v
docker-compose up -d postgres
sleep 5
docker-compose up -d
```

### Port conflicts

If ports 3000, 8000-8002, 5432, or 6379 are in use, modify `docker-compose.yml` to use different host ports.

## Production Considerations

Before deploying to production:

1. **Security**
   - Change default passwords in `docker-compose.yml`
   - Use strong `SECRET_KEY` for JWT
   - Enable HTTPS/TLS
   - Set up proper CORS origins

2. **Database**
   - Use managed PostgreSQL (AWS RDS, Google Cloud SQL)
   - Set up automated backups
   - Configure connection pooling

3. **External APIs**
   - Obtain real API keys for Hagerty, Carfax, DMV
   - Set up proper API rate limiting

4. **Monitoring**
   - Configure logging aggregation
   - Set up alerting for margin calls
   - Monitor service health

5. **Scaling**
   - Use container orchestration (Kubernetes)
   - Scale backend services horizontally
   - Consider read replicas for database

## License

MIT License - See LICENSE file for details

## Support

For issues and feature requests, please open a GitHub issue.
