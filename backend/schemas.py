"""
Pydantic schemas for request/response validation
"""
from pydantic import BaseModel, Field, EmailStr
from typing import Optional, List
from datetime import datetime, date
from decimal import Decimal

# Borrower Schemas
class BorrowerBase(BaseModel):
    type: str
    legal_name: str
    email: EmailStr
    phone: Optional[str] = None
    credit_score: Optional[int] = Field(None, ge=300, le=850)
    annual_income: Optional[Decimal] = None
    debt_to_income_ratio: Optional[Decimal] = None
    address_line1: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip_code: Optional[str] = None

class BorrowerCreate(BorrowerBase):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    date_of_birth: Optional[date] = None

class BorrowerResponse(BorrowerBase):
    borrower_id: str
    kyc_status: str
    status: str
    created_at: datetime
    
    class Config:
        from_attributes = True

# Vehicle Schemas
class VehicleBase(BaseModel):
    vin: str = Field(..., min_length=17, max_length=17)
    make: str
    model: str
    year: int = Field(..., ge=1900, le=2030)
    trim: Optional[str] = None
    body_style: Optional[str] = None
    transmission: Optional[str] = None
    exterior_color: Optional[str] = None
    condition_grade: Optional[str] = None
    mileage: Optional[int] = None
    has_modifications: bool = False
    tier: str = Field(..., pattern='^[SABC]$')

class VehicleCreate(VehicleBase):
    owner_borrower_id: str

class VehicleResponse(VehicleBase):
    current_appraised_value: Optional[Decimal] = None
    title_status: str
    status: str
    created_at: datetime
    
    class Config:
        from_attributes = True

# Valuation Schemas
class ValuationResponse(BaseModel):
    vin: str
    composite_value: Decimal
    confidence_score: float
    valuation_date: datetime
    sources: List[dict]
    market_trend: str
    
    class Config:
        from_attributes = True

# Loan Application Schemas
class LoanApplicationBase(BaseModel):
    borrower_id: str
    vin: str
    amount_requested: Decimal = Field(..., gt=0)
    term_months: int = Field(..., ge=12, le=120)
    type: str = "term_loan"

class LoanApplicationCreate(LoanApplicationBase):
    pass

class UnderwritingDecision(BaseModel):
    decision: str
    ltv_calculated: float
    ltv_allowed: float
    ltv_adjusted: float
    interest_rate: float
    max_loan_amount: Decimal
    conditions: List[str]
    reasons: List[str]

class LoanResponse(BaseModel):
    loan_id: str
    borrower_id: str
    application_reference: Optional[str] = None
    status: str
    amount_requested: Decimal
    amount_approved: Optional[Decimal] = None
    term_months: Optional[int] = None
    interest_rate: Optional[Decimal] = None
    ltv_at_origination: Optional[Decimal] = None
    current_ltv: Optional[Decimal] = None
    underwriting_decision: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True

class LoanDetailResponse(LoanResponse):
    borrower: BorrowerResponse
    vehicle: Optional[VehicleResponse] = None
    compliance_checklist: Optional[dict] = None
    margin_calls: List[dict] = []

# Compliance Checklist Schemas
class ComplianceChecklistResponse(BaseModel):
    checklist_id: str
    loan_id: str
    title_processed: bool
    insurance_verified: bool
    inspection_photos_received: bool
    promissory_note_signed: bool
    security_agreement_signed: bool
    ucc_filing_completed: bool
    gps_installed: bool
    all_requirements_met: bool
    funding_approved: bool
    completion_percentage: float
    
    class Config:
        from_attributes = True

class ChecklistItemUpdate(BaseModel):
    item_name: Optional[str] = None
    completed: bool
    notes: Optional[str] = None

# Margin Call Schemas
class MarginCallResponse(BaseModel):
    margin_call_id: str
    loan_id: str
    trigger_date: datetime
    triggered_ltv: Decimal
    cure_amount: Decimal
    cure_deadline: date
    status: str
    days_remaining: int
    
    class Config:
        from_attributes = True

class MarginCallCureRequest(BaseModel):
    cure_method: str
    cure_amount: Decimal
    notes: Optional[str] = None

# Dashboard/Analytics Schemas
class PortfolioSummary(BaseModel):
    total_exposure: Decimal
    total_loans: int
    active_loans: int
    margin_calls_active: int
    average_ltv: float
    loans_by_tier: dict
    loans_by_status: dict

class ConcentrationReport(BaseModel):
    by_make: List[dict]
    by_model: List[dict]
    by_decade: List[dict]
    violations: List[dict]

# Inspection Schemas
class InspectionCreate(BaseModel):
    inspector_name: str
    overall_score: int = Field(..., ge=1, le=100)
    odometer_reading: int
    inspector_notes: Optional[str] = None
    photo_urls: List[str] = []

class InspectionResponse(InspectionCreate):
    inspection_id: str
    status: str
    completed_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True
