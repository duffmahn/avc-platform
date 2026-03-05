"""
AVC Monitoring Service - Simplified version (no Redis required)
Portfolio monitoring and margin call automation
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime, date, timedelta
from decimal import Decimal
import httpx

app = FastAPI(
    title="AVC Monitoring Service",
    description="Portfolio monitoring and margin call automation",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Service URLs
VALUATION_SERVICE_URL = "http://localhost:8001"
BACKEND_SERVICE_URL = "http://localhost:8000"

class MarginCallResult(BaseModel):
    loan_id: str
    triggered: bool
    current_ltv: float
    threshold_ltv: float
    cure_amount: float
    cure_deadline: date
    actions_taken: List[str]

class MonitoringReport(BaseModel):
    run_date: datetime
    loans_checked: int
    margin_calls_triggered: int
    margin_calls_cured: int
    escalations: int
    errors: List[str]

# Mock loan data
MOCK_LOANS = [
    {
        "loan_id": "11111111-2222-3333-4444-555555555555",
        "vin": "WP0AB2A9XKS123456",
        "borrower_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
        "principal_balance": 55000,
        "ltv_threshold": 0.75,
        "status": "active",
        "margin_call_active": False
    },
    {
        "loan_id": "22222222-3333-4444-5555-666666666666",
        "vin": "JH4KA3240HC123456",
        "borrower_id": "b2c3d4e5-f6a7-8901-bcde-f23456789012",
        "principal_balance": 48000,
        "ltv_threshold": 0.75,
        "status": "margin_call",
        "margin_call_active": True,
        "margin_call_date": "2024-02-05"
    }
]

async def fetch_valuation(vin: str) -> dict:
    """Fetch latest valuation from valuation service"""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{VALUATION_SERVICE_URL}/api/v1/valuations/{vin}")
            return response.json()
    except:
        return {"composite_value": 80000, "market_trend": "stable"}

def calculate_ltv(balance: float, value: float) -> float:
    """Calculate LTV ratio"""
    if value <= 0:
        return 1.0
    return round(balance / value, 4)

def calculate_cure_amount(balance: float, current_value: float, threshold: float) -> float:
    """Calculate amount needed to cure margin call"""
    required_value = balance / threshold
    return max(0, round(required_value - current_value, 2))

async def evaluate_loan(loan: dict) -> MarginCallResult:
    """Evaluate a single loan for margin call conditions"""
    actions_taken = []
    
    # Get latest valuation
    valuation = await fetch_valuation(loan["vin"])
    current_value = valuation["composite_value"]
    
    # Calculate current LTV
    current_ltv = calculate_ltv(loan["principal_balance"], current_value)
    threshold = loan.get("ltv_threshold", 0.75)
    
    # Check if already in margin call
    if loan.get("margin_call_active"):
        if current_ltv <= threshold:
            actions_taken.append("cured")
            return MarginCallResult(
                loan_id=loan["loan_id"],
                triggered=False,
                current_ltv=current_ltv,
                threshold_ltv=threshold,
                cure_amount=0,
                cure_deadline=date.today(),
                actions_taken=actions_taken
            )
        else:
            actions_taken.append("monitored")
            return MarginCallResult(
                loan_id=loan["loan_id"],
                triggered=True,
                current_ltv=current_ltv,
                threshold_ltv=threshold,
                cure_amount=calculate_cure_amount(loan["principal_balance"], current_value, threshold),
                cure_deadline=date.today() + timedelta(days=10),
                actions_taken=actions_taken
            )
    
    # Check if new margin call needed
    if current_ltv > threshold:
        cure_amount = calculate_cure_amount(loan["principal_balance"], current_value, threshold)
        actions_taken.append("created")
        print(f"MARGIN CALL TRIGGERED: Loan {loan['loan_id']}, LTV: {current_ltv:.2%}")
        
        return MarginCallResult(
            loan_id=loan["loan_id"],
            triggered=True,
            current_ltv=current_ltv,
            threshold_ltv=threshold,
            cure_amount=cure_amount,
            cure_deadline=date.today() + timedelta(days=10),
            actions_taken=actions_taken
        )
    
    return MarginCallResult(
        loan_id=loan["loan_id"],
        triggered=False,
        current_ltv=current_ltv,
        threshold_ltv=threshold,
        cure_amount=0,
        cure_deadline=date.today(),
        actions_taken=[]
    )

@app.post("/api/v1/monitoring/run", response_model=MonitoringReport)
async def trigger_monitoring():
    """Manually trigger portfolio monitoring"""
    print(f"Starting monitoring at {datetime.utcnow()}")
    
    report = MonitoringReport(
        run_date=datetime.utcnow(),
        loans_checked=0,
        margin_calls_triggered=0,
        margin_calls_cured=0,
        escalations=0,
        errors=[]
    )
    
    active_loans = [loan for loan in MOCK_LOANS if loan["status"] in ["active", "margin_call"]]
    report.loans_checked = len(active_loans)
    
    for loan in active_loans:
        try:
            result = await evaluate_loan(loan)
            
            if result.triggered and "created" in result.actions_taken:
                report.margin_calls_triggered += 1
            elif "cured" in result.actions_taken:
                report.margin_calls_cured += 1
                
        except Exception as e:
            report.errors.append(f"Loan {loan['loan_id']}: {str(e)}")
    
    # Check for escalations
    for loan in MOCK_LOANS:
        if loan.get("margin_call_active") and loan.get("margin_call_date"):
            mc_date = datetime.strptime(loan["margin_call_date"], "%Y-%m-%d").date()
            days_elapsed = (date.today() - mc_date).days
            
            if days_elapsed >= 30:
                report.escalations += 1
                print(f"ESCALATING: Loan {loan['loan_id']} to collections")
    
    print(f"Monitoring complete: {report.dict()}")
    return report

@app.get("/api/v1/monitoring/status")
async def get_monitoring_status():
    """Get monitoring service status"""
    return {
        "status": "active",
        "scheduler_running": False,
        "jobs": []
    }

@app.get("/api/v1/monitoring/loans-to-check")
async def get_loans_to_check():
    """Get list of loans scheduled for monitoring"""
    return {
        "count": len(MOCK_LOANS),
        "loans": [
            {
                "loan_id": loan["loan_id"],
                "vin": loan["vin"],
                "status": loan["status"],
                "principal_balance": loan["principal_balance"]
            }
            for loan in MOCK_LOANS
        ]
    }

@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "monitoring-service", "version": "1.0.0"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)
