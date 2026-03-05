"""
AVC Backend API - FastAPI Application
"""
from fastapi import FastAPI, Depends, HTTPException, Query, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import func, desc
from typing import List, Optional
from datetime import datetime, date, timedelta
from decimal import Decimal
import httpx
import os
from pathlib import Path

from database import get_db
from models import Borrower, Vehicle, Loan, Valuation, MarginCall, ComplianceChecklist, VehicleTier, LoanVehicle
from schemas import (
    BorrowerCreate, BorrowerResponse, VehicleCreate, VehicleResponse,
    LoanApplicationCreate, LoanResponse, LoanDetailResponse, UnderwritingDecision,
    ComplianceChecklistResponse, ChecklistItemUpdate, MarginCallResponse,
    MarginCallCureRequest, PortfolioSummary, ConcentrationReport,
    InspectionCreate, InspectionResponse, ValuationResponse
)

app = FastAPI(
    title="AVC - Appreciating Vehicle Credit API",
    description="Secured lending platform for high-value appreciating vehicles",
    version="1.0.0"
)

# Initialize database on startup
from database import init_db
init_db()

# Seed with sample data
from seed_data import seed_database
seed_database()

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Service URLs
VALUATION_SERVICE_URL = os.getenv("VALUATION_SERVICE_URL", "http://localhost:8001")
MONITORING_SERVICE_URL = os.getenv("MONITORING_SERVICE_URL", "http://localhost:8002")


def get_linked_vehicle_vin(db: Session, loan_id: str) -> Optional[str]:
    """Return VIN linked to a loan, if present."""
    row = db.query(LoanVehicle.vin).filter(LoanVehicle.loan_id == loan_id).first()
    return row[0] if row else None

# ============================================
# BORROWER ENDPOINTS
# ============================================

@app.post("/api/v1/borrowers", response_model=BorrowerResponse, status_code=status.HTTP_201_CREATED)
def create_borrower(borrower: BorrowerCreate, db: Session = Depends(get_db)):
    """Create a new borrower"""
    db_borrower = Borrower(**borrower.dict())
    db.add(db_borrower)
    db.commit()
    db.refresh(db_borrower)
    return db_borrower

@app.get("/api/v1/borrowers", response_model=List[BorrowerResponse])
def list_borrowers(
    skip: int = 0,
    limit: int = 100,
    status: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """List all borrowers"""
    query = db.query(Borrower)
    if status:
        query = query.filter(Borrower.status == status)
    return query.offset(skip).limit(limit).all()

@app.get("/api/v1/borrowers/{borrower_id}", response_model=BorrowerResponse)
def get_borrower(borrower_id: str, db: Session = Depends(get_db)):
    """Get borrower details"""
    borrower = db.query(Borrower).filter(Borrower.borrower_id == borrower_id).first()
    if not borrower:
        raise HTTPException(status_code=404, detail="Borrower not found")
    return borrower

# ============================================
# VEHICLE ENDPOINTS
# ============================================

@app.post("/api/v1/vehicles", response_model=VehicleResponse, status_code=status.HTTP_201_CREATED)
def create_vehicle(vehicle: VehicleCreate, db: Session = Depends(get_db)):
    """Register a new vehicle"""
    # Check if VIN already exists
    existing = db.query(Vehicle).filter(Vehicle.vin == vehicle.vin).first()
    if existing:
        raise HTTPException(status_code=400, detail="Vehicle with this VIN already exists")
    
    db_vehicle = Vehicle(**vehicle.dict())
    db.add(db_vehicle)
    db.commit()
    db.refresh(db_vehicle)
    return db_vehicle

@app.get("/api/v1/vehicles", response_model=List[VehicleResponse])
def list_vehicles(
    skip: int = 0,
    limit: int = 100,
    tier: Optional[str] = None,
    status: Optional[str] = None,
    make: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """List all vehicles"""
    query = db.query(Vehicle)
    if tier:
        query = query.filter(Vehicle.tier == tier)
    if status:
        query = query.filter(Vehicle.status == status)
    if make:
        query = query.filter(Vehicle.make.ilike(f"%{make}%"))
    return query.offset(skip).limit(limit).all()

@app.get("/api/v1/vehicles/{vin}", response_model=VehicleResponse)
def get_vehicle(vin: str, db: Session = Depends(get_db)):
    """Get vehicle details"""
    vehicle = db.query(Vehicle).filter(Vehicle.vin == vin).first()
    if not vehicle:
        raise HTTPException(status_code=404, detail="Vehicle not found")
    return vehicle

# ============================================
# LOAN APPLICATION ENDPOINTS
# ============================================

@app.post("/api/v1/applications", response_model=LoanResponse, status_code=status.HTTP_201_CREATED)
async def submit_application(application: LoanApplicationCreate, db: Session = Depends(get_db)):
    """Submit a new loan application"""
    # Validate borrower exists
    borrower = db.query(Borrower).filter(Borrower.borrower_id == application.borrower_id).first()
    if not borrower:
        raise HTTPException(status_code=404, detail="Borrower not found")
    
    # Validate vehicle exists
    vehicle = db.query(Vehicle).filter(Vehicle.vin == application.vin).first()
    if not vehicle:
        raise HTTPException(status_code=404, detail="Vehicle not found")
    
    # Check vehicle ownership
    if str(vehicle.owner_borrower_id) != str(application.borrower_id):
        raise HTTPException(status_code=400, detail="Vehicle not owned by borrower")
    
    # Generate application reference
    app_ref = f"APP-{datetime.now().year}-{db.query(Loan).count() + 1:04d}"
    
    # Create loan
    db_loan = Loan(
        borrower_id=application.borrower_id,
        type=application.type,
        amount_requested=application.amount_requested,
        term_months=application.term_months,
        interest_rate=Decimal('0.0675'),  # Base rate
        status='submitted',
        application_reference=app_ref
    )
    db.add(db_loan)
    db.commit()
    db.refresh(db_loan)
    
    # Link vehicle to loan
    db.add(LoanVehicle(loan_id=str(db_loan.loan_id), vin=application.vin))
    db.commit()
    
    # Create compliance checklist
    checklist = ComplianceChecklist(loan_id=db_loan.loan_id)
    db.add(checklist)
    db.commit()
    
    return db_loan

@app.post("/api/v1/loans/{loan_id}/underwrite", response_model=UnderwritingDecision)
async def underwrite_loan(loan_id: str, db: Session = Depends(get_db)):
    """Run underwriting on a loan application"""
    loan = db.query(Loan).filter(Loan.loan_id == loan_id).first()
    if not loan:
        raise HTTPException(status_code=404, detail="Loan not found")
    
    # Get linked vehicle
    vin = get_linked_vehicle_vin(db, loan_id)
    if not vin:
        raise HTTPException(status_code=400, detail="No vehicle linked to loan")

    vehicle = db.query(Vehicle).filter(Vehicle.vin == vin).first()
    borrower = db.query(Borrower).filter(Borrower.borrower_id == loan.borrower_id).first()
    
    # Get valuation from valuation service
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(f"{VALUATION_SERVICE_URL}/api/v1/valuations/{vin}")
            valuation = response.json()
        except:
            # Fallback valuation
            valuation = {
                "composite_value": float(vehicle.current_appraised_value or 50000),
                "confidence_score": 0.85,
                "market_trend": "stable"
            }
    
    appraised_value = Decimal(str(valuation["composite_value"]))
    
    # Calculate LTV
    ltv = float(loan.amount_requested / appraised_value)
    
    # Determine max LTV based on tier
    tier_limits = {'S': 0.60, 'A': 0.60, 'B': 0.50, 'C': 0.40}
    max_ltv = tier_limits.get(vehicle.tier, 0.50)
    
    # Check borrower requirements
    conditions = []
    reasons = []
    
    if borrower.credit_score and borrower.credit_score < 680:
        reasons.append(f"Credit score {borrower.credit_score} below minimum 680")
    
    if borrower.debt_to_income_ratio and borrower.debt_to_income_ratio > Decimal('0.43'):
        reasons.append(f"DTI {borrower.debt_to_income_ratio} exceeds maximum 43%")
    
    # Determine decision
    if reasons:
        decision = "declined"
    elif ltv > max_ltv:
        reasons.append(f"LTV {ltv:.1%} exceeds maximum {max_ltv:.1%} for tier {vehicle.tier}")
        decision = "declined"
    elif ltv > max_ltv * 0.9:
        decision = "manual_review"
        conditions.append("Manual review required: LTV above 90% of limit")
    else:
        decision = "approved"
    
    # Calculate interest rate
    base_rate = 0.0675
    if borrower.credit_score and borrower.credit_score >= 750:
        base_rate -= 0.01
    elif borrower.credit_score and borrower.credit_score >= 700:
        base_rate += 0
    else:
        base_rate += 0.015
    
    if ltv > 0.55:
        base_rate += 0.005
    
    # Update loan
    loan.underwriting_decision = decision
    loan.ltv_at_origination = Decimal(str(ltv))
    loan.current_ltv = Decimal(str(ltv))
    
    if decision == "approved":
        loan.status = "approved"
        loan.amount_approved = loan.amount_requested
        loan.interest_rate = Decimal(str(base_rate))
    elif decision == "declined":
        loan.status = "cancelled"
    else:
        loan.status = "under_review"
    
    db.commit()
    
    return UnderwritingDecision(
        decision=decision,
        ltv_calculated=ltv,
        ltv_allowed=max_ltv,
        ltv_adjusted=ltv,
        interest_rate=base_rate,
        max_loan_amount=appraised_value * Decimal(str(max_ltv)),
        conditions=conditions,
        reasons=reasons
    )

@app.get("/api/v1/loans", response_model=List[LoanResponse])
def list_loans(
    skip: int = 0,
    limit: int = 100,
    status: Optional[str] = None,
    borrower_id: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """List all loans"""
    query = db.query(Loan)
    if status:
        query = query.filter(Loan.status == status)
    if borrower_id:
        query = query.filter(Loan.borrower_id == borrower_id)
    return query.order_by(desc(Loan.created_at)).offset(skip).limit(limit).all()

@app.get("/api/v1/loans/{loan_id}", response_model=LoanDetailResponse)
def get_loan(loan_id: str, db: Session = Depends(get_db)):
    """Get loan details with related data"""
    loan = db.query(Loan).filter(Loan.loan_id == loan_id).first()
    if not loan:
        raise HTTPException(status_code=404, detail="Loan not found")
    
    # Get linked vehicle
    vin = get_linked_vehicle_vin(db, loan_id)
    vehicle = None
    if vin:
        vehicle = db.query(Vehicle).filter(Vehicle.vin == vin).first()
    
    # Build response
    response = LoanDetailResponse(
        **loan.__dict__,
        borrower=loan.borrower,
        vehicle=vehicle,
        compliance_checklist=loan.compliance_checklist.__dict__ if loan.compliance_checklist else None,
        margin_calls=[mc.__dict__ for mc in loan.margin_calls]
    )
    
    return response

@app.post("/api/v1/loans/{loan_id}/fund", response_model=LoanResponse)
def fund_loan(loan_id: str, db: Session = Depends(get_db)):
    """Fund an approved loan"""
    loan = db.query(Loan).filter(Loan.loan_id == loan_id).first()
    if not loan:
        raise HTTPException(status_code=404, detail="Loan not found")
    
    if loan.status != "approved":
        raise HTTPException(status_code=400, detail="Loan must be approved before funding")
    
    # Check compliance checklist
    checklist = db.query(ComplianceChecklist).filter(ComplianceChecklist.loan_id == loan_id).first()
    if not checklist or not checklist.all_requirements_met:
        raise HTTPException(status_code=400, detail="Compliance checklist not complete")
    
    # Fund the loan
    loan.status = "funded"
    loan.amount_funded = loan.amount_approved
    loan.funded_at = datetime.utcnow()
    loan.principal_balance = loan.amount_approved
    
    # Update vehicle status
    vin = get_linked_vehicle_vin(db, loan_id)
    if vin:
        vehicle = db.query(Vehicle).filter(Vehicle.vin == vin).first()
        vehicle.status = "collateral_active"
    
    db.commit()
    return loan

# ============================================
# COMPLIANCE CHECKLIST ENDPOINTS
# ============================================

@app.get("/api/v1/loans/{loan_id}/compliance-checklist", response_model=ComplianceChecklistResponse)
def get_compliance_checklist(loan_id: str, db: Session = Depends(get_db)):
    """Get compliance checklist for a loan"""
    checklist = db.query(ComplianceChecklist).filter(ComplianceChecklist.loan_id == loan_id).first()
    if not checklist:
        raise HTTPException(status_code=404, detail="Checklist not found")
    
    # Calculate completion percentage
    required_fields = [
        'title_processed', 'insurance_verified', 'inspection_photos_received',
        'insurance_certificate_obtained', 'borrower_covenants_signed',
        'promissory_note_signed', 'security_agreement_signed', 'ucc_filing_completed'
    ]
    
    # Check if GPS is required (loan > $50k)
    loan = db.query(Loan).filter(Loan.loan_id == loan_id).first()
    if loan and loan.amount_requested > 50000:
        required_fields.append('gps_installed')
    
    completed = sum(1 for field in required_fields if getattr(checklist, field))
    completion_percentage = (completed / len(required_fields)) * 100
    
    response = ComplianceChecklistResponse(
        **checklist.__dict__,
        completion_percentage=completion_percentage
    )
    
    return response

@app.post("/api/v1/loans/{loan_id}/compliance-checklist/{item_name}")
def update_checklist_item(
    loan_id: str,
    item_name: str,
    update: ChecklistItemUpdate,
    db: Session = Depends(get_db)
):
    """Update a compliance checklist item"""
    checklist = db.query(ComplianceChecklist).filter(ComplianceChecklist.loan_id == loan_id).first()
    if not checklist:
        raise HTTPException(status_code=404, detail="Checklist not found")
    
    valid_items = [
        'title_processed', 'insurance_verified', 'inspection_photos_received',
        'insurance_certificate_obtained', 'borrower_covenants_signed',
        'promissory_note_signed', 'security_agreement_signed', 'ucc_filing_completed',
        'gps_installed'
    ]
    
    if item_name not in valid_items:
        raise HTTPException(status_code=400, detail="Invalid checklist item")

    if update.item_name and update.item_name != item_name:
        raise HTTPException(status_code=400, detail="Path and payload item_name do not match")
    
    setattr(checklist, item_name, update.completed)
    
    # Check if all requirements are met
    required = [
        'title_processed', 'insurance_verified', 'inspection_photos_received',
        'insurance_certificate_obtained', 'borrower_covenants_signed',
        'promissory_note_signed', 'security_agreement_signed', 'ucc_filing_completed'
    ]
    
    loan = db.query(Loan).filter(Loan.loan_id == loan_id).first()
    if loan and loan.amount_requested > 50000:
        required.append('gps_installed')
    
    checklist.all_requirements_met = all(getattr(checklist, item) for item in required)
    
    db.commit()
    return {"status": "updated", "item": item_name, "completed": update.completed}

# ============================================
# MARGIN CALL ENDPOINTS
# ============================================

@app.get("/api/v1/margin-calls", response_model=List[MarginCallResponse])
def list_margin_calls(
    status: Optional[str] = "active",
    db: Session = Depends(get_db)
):
    """List margin calls"""
    query = db.query(MarginCall)
    if status:
        query = query.filter(MarginCall.status == status)
    
    calls = query.order_by(desc(MarginCall.trigger_date)).all()
    
    # Add days remaining
    for call in calls:
        call.days_remaining = (call.cure_deadline - date.today()).days
    
    return calls

@app.get("/api/v1/margin-calls/{margin_call_id}", response_model=MarginCallResponse)
def get_margin_call(margin_call_id: str, db: Session = Depends(get_db)):
    """Get margin call details"""
    call = db.query(MarginCall).filter(MarginCall.margin_call_id == margin_call_id).first()
    if not call:
        raise HTTPException(status_code=404, detail="Margin call not found")
    
    call.days_remaining = (call.cure_deadline - date.today()).days
    return call

@app.post("/api/v1/margin-calls/{margin_call_id}/cure")
def cure_margin_call(
    margin_call_id: str,
    cure_request: MarginCallCureRequest,
    db: Session = Depends(get_db)
):
    """Record a margin call cure"""
    call = db.query(MarginCall).filter(MarginCall.margin_call_id == margin_call_id).first()
    if not call:
        raise HTTPException(status_code=404, detail="Margin call not found")
    
    call.status = "cured"
    call.cured_at = datetime.utcnow()
    call.cure_method = cure_request.cure_method
    call.cure_amount = cure_request.cure_amount
    
    # Update loan
    loan = db.query(Loan).filter(Loan.loan_id == call.loan_id).first()
    loan.status = "active"
    loan.margin_call_resolved_at = datetime.utcnow()
    
    # Recalculate LTV
    if cure_request.cure_method == "payment":
        loan.principal_balance -= cure_request.cure_amount
    
    db.commit()
    return {"status": "cured", "margin_call_id": margin_call_id}

# ============================================
# DASHBOARD / ANALYTICS ENDPOINTS
# ============================================

@app.get("/api/v1/dashboard/portfolio-summary", response_model=PortfolioSummary)
def get_portfolio_summary(db: Session = Depends(get_db)):
    """Get portfolio summary for dashboard"""
    
    # Total exposure
    total_exposure = db.query(func.sum(Loan.principal_balance)).scalar() or 0
    
    # Loan counts
    total_loans = db.query(Loan).count()
    active_loans = db.query(Loan).filter(Loan.status.in_(['active', 'margin_call'])).count()
    
    # Margin calls
    active_margin_calls = db.query(MarginCall).filter(MarginCall.status == 'active').count()
    
    # Average LTV
    avg_ltv = db.query(func.avg(Loan.current_ltv)).filter(Loan.status.in_(['active', 'margin_call'])).scalar() or 0
    
    # By tier
    tier_counts = (
        db.query(Vehicle.tier, func.count(Loan.loan_id))
        .join(LoanVehicle, LoanVehicle.vin == Vehicle.vin)
        .join(Loan, Loan.loan_id == LoanVehicle.loan_id)
        .group_by(Vehicle.tier)
        .all()
    )
    
    loans_by_tier = {tier: count for tier, count in tier_counts}
    
    # By status
    status_counts = db.query(Loan.status, func.count()).group_by(Loan.status).all()
    loans_by_status = {status: count for status, count in status_counts}
    
    return PortfolioSummary(
        total_exposure=total_exposure,
        total_loans=total_loans,
        active_loans=active_loans,
        margin_calls_active=active_margin_calls,
        average_ltv=float(avg_ltv) if avg_ltv else 0,
        loans_by_tier=loans_by_tier,
        loans_by_status=loans_by_status
    )

@app.get("/api/v1/dashboard/concentration-report", response_model=ConcentrationReport)
def get_concentration_report(db: Session = Depends(get_db)):
    """Get concentration risk report"""
    
    # By make
    make_data = (
        db.query(
            Vehicle.make,
            func.count(Loan.loan_id).label('count'),
            func.sum(Loan.principal_balance).label('exposure')
        )
        .join(LoanVehicle, LoanVehicle.vin == Vehicle.vin)
        .join(Loan, Loan.loan_id == LoanVehicle.loan_id)
        .group_by(Vehicle.make)
        .order_by(desc('exposure'))
        .limit(10)
        .all()
    )
    
    by_make = [
        {"make": make, "count": count, "exposure": float(exposure or 0)}
        for make, count, exposure in make_data
    ]
    
    # By model
    model_data = (
        db.query(
            Vehicle.make,
            Vehicle.model,
            func.count(Loan.loan_id).label('count'),
            func.sum(Loan.principal_balance).label('exposure')
        )
        .join(LoanVehicle, LoanVehicle.vin == Vehicle.vin)
        .join(Loan, Loan.loan_id == LoanVehicle.loan_id)
        .group_by(Vehicle.make, Vehicle.model)
        .order_by(desc('exposure'))
        .limit(10)
        .all()
    )
    
    by_model = [
        {"make": make, "model": model, "count": count, "exposure": float(exposure or 0)}
        for make, model, count, exposure in model_data
    ]
    
    return ConcentrationReport(
        by_make=by_make,
        by_model=by_model,
        by_decade=[],
        violations=[]
    )

# ============================================
# VALUATION ENDPOINTS (Proxy to valuation service)
# ============================================

@app.get("/api/v1/valuations/{vin}", response_model=ValuationResponse)
async def get_valuation(vin: str, refresh: bool = False):
    """Get vehicle valuation (proxies to valuation service)"""
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(
                f"{VALUATION_SERVICE_URL}/api/v1/valuations/{vin}",
                params={"refresh": refresh}
            )
            return response.json()
        except Exception as e:
            raise HTTPException(status_code=503, detail=f"Valuation service unavailable: {str(e)}")

# ============================================
# HEALTH CHECK
# ============================================

@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "avc-backend", "version": "1.0.0"}

# ============================================
# FRONTEND STATIC SERVING (single-origin mode)
# ============================================

frontend_build_dir = Path(__file__).resolve().parent.parent / "frontend" / "build"
frontend_static_dir = frontend_build_dir / "static"

if frontend_static_dir.exists():
    app.mount("/static", StaticFiles(directory=str(frontend_static_dir)), name="static")

@app.get("/")
def serve_frontend_root():
    index_file = frontend_build_dir / "index.html"
    if not index_file.exists():
        raise HTTPException(status_code=404, detail="Frontend build not found")
    return FileResponse(str(index_file))

@app.get("/{full_path:path}")
def serve_frontend_spa(full_path: str):
    # Keep API/docs/health routing on backend endpoints
    if full_path.startswith("api/") or full_path.startswith("docs") or full_path.startswith("openapi") or full_path.startswith("health"):
        raise HTTPException(status_code=404, detail="Not found")

    index_file = frontend_build_dir / "index.html"
    if not index_file.exists():
        raise HTTPException(status_code=404, detail="Frontend build not found")
    return FileResponse(str(index_file))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
