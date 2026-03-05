"""
SQLAlchemy models for AVC platform - SQLite compatible
"""
from sqlalchemy import Column, String, Integer, Numeric, DateTime, Date, Boolean, ForeignKey, Text, ARRAY, Enum, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker
from sqlalchemy import JSON
import uuid
from datetime import datetime
from enum import Enum as PyEnum

Base = declarative_base()

# Enums
class BorrowerType(PyEnum):
    INDIVIDUAL = "individual"
    BUSINESS = "business"
    DEALER = "dealer"

class LoanType(PyEnum):
    TERM_LOAN = "term_loan"
    LINE_OF_CREDIT = "line_of_credit"

class LoanStatus(PyEnum):
    DRAFT = "draft"
    SUBMITTED = "submitted"
    UNDER_REVIEW = "under_review"
    PENDING_COLLATERAL = "pending_collateral"
    PENDING_DOCUMENTS = "pending_documents"
    APPROVED = "approved"
    FUNDED = "funded"
    ACTIVE = "active"
    MARGIN_CALL = "margin_call"
    COLLECTIONS = "collections"
    PAID_OFF = "paid_off"
    DEFAULTED = "defaulted"
    CANCELLED = "cancelled"

class VehicleTier(PyEnum):
    S = "S"
    A = "A"
    B = "B"
    C = "C"

class ValuationSource(PyEnum):
    HAGERTY = "hagerty"
    BRING_A_TRAILER = "bring_a_trailer"
    AUCTION = "auction"
    MANUAL = "manual"
    COMPOSITE = "composite"

class MarginCallStatus(PyEnum):
    ACTIVE = "active"
    CURED = "cured"
    ESCALATED = "escalated"
    DEFAULTED = "defaulted"

# Models
class Borrower(Base):
    __tablename__ = "borrower"
    
    borrower_id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    type = Column(String(20), nullable=False)
    legal_name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    phone = Column(String(20))
    first_name = Column(String(100))
    last_name = Column(String(100))
    date_of_birth = Column(Date)
    ssn_last_four = Column(String(4))
    ein = Column(String(20))
    business_type = Column(String(50))
    years_in_business = Column(Integer)
    credit_score = Column(Integer)
    annual_income = Column(Numeric(15, 2))
    debt_to_income_ratio = Column(Numeric(5, 4))
    address_line1 = Column(String(255))
    address_line2 = Column(String(255))
    city = Column(String(100))
    state = Column(String(2))
    zip_code = Column(String(10))
    country = Column(String(2), default='US')
    kyc_status = Column(String(20), default='pending')
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    status = Column(String(20), default='active')
    
    # Relationships
    loans = relationship("Loan", back_populates="borrower")
    vehicles = relationship("Vehicle", back_populates="owner")

class Vehicle(Base):
    __tablename__ = "vehicle"
    
    vin = Column(String(17), primary_key=True)
    owner_borrower_id = Column(String(36), ForeignKey("borrower.borrower_id"), nullable=False)
    make = Column(String(100), nullable=False)
    model = Column(String(100), nullable=False)
    year = Column(Integer, nullable=False)
    trim = Column(String(100))
    body_style = Column(String(50))
    transmission = Column(String(50))
    engine = Column(String(100))
    exterior_color = Column(String(50))
    interior_color = Column(String(50))
    condition_grade = Column(String(10))
    mileage = Column(Integer)
    has_modifications = Column(Boolean, default=False)
    modification_notes = Column(Text)
    service_history_verified = Column(Boolean, default=False)
    tier = Column(String(1), nullable=False)
    current_appraised_value = Column(Numeric(12, 2))
    appraisal_date = Column(DateTime)
    title_status = Column(String(20), default='pending_verification')
    registration_state = Column(String(2))
    insurance_carrier = Column(String(100))
    insurance_policy_number = Column(String(100))
    insurance_expiry = Column(Date)
    insurance_verified = Column(Boolean, default=False)
    gps_device_id = Column(String(50))
    status = Column(String(20), default='pending_inspection')
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    owner = relationship("Borrower", back_populates="vehicles")
    valuations = relationship("Valuation", back_populates="vehicle")

class Loan(Base):
    __tablename__ = "loan"
    
    loan_id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    borrower_id = Column(String(36), ForeignKey("borrower.borrower_id"), nullable=False)
    type = Column(String(20), nullable=False)
    amount_requested = Column(Numeric(12, 2), nullable=False)
    amount_approved = Column(Numeric(12, 2))
    amount_funded = Column(Numeric(12, 2))
    term_months = Column(Integer)
    interest_rate = Column(Numeric(5, 4), nullable=False)
    apr = Column(Numeric(5, 4))
    ltv_at_origination = Column(Numeric(5, 4))
    current_ltv = Column(Numeric(5, 4))
    max_allowed_ltv = Column(Numeric(5, 4), default=0.60)
    margin_call_threshold_ltv = Column(Numeric(5, 4), default=0.75)
    status = Column(String(20), default='draft')
    status_reason = Column(Text)
    underwriting_decision = Column(String(20))
    underwriter_notes = Column(Text)
    reviewed_at = Column(DateTime)
    funded_at = Column(DateTime)
    first_payment_date = Column(Date)
    maturity_date = Column(Date)
    monthly_payment = Column(Numeric(10, 2))
    principal_balance = Column(Numeric(12, 2), default=0)
    margin_call_triggered_at = Column(DateTime)
    margin_call_resolved_at = Column(DateTime)
    margin_call_cure_amount = Column(Numeric(12, 2))
    nft_token_id = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    application_reference = Column(String(50), unique=True)
    
    # Relationships
    borrower = relationship("Borrower", back_populates="loans")
    margin_calls = relationship("MarginCall", back_populates="loan")
    compliance_checklist = relationship("ComplianceChecklist", back_populates="loan", uselist=False)

class Valuation(Base):
    __tablename__ = "valuation"
    
    valuation_id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    vin = Column(String(17), ForeignKey("vehicle.vin"), nullable=False)
    source = Column(String(20), nullable=False)
    value = Column(Numeric(12, 2), nullable=False)
    currency = Column(String(3), default='USD')
    confidence_score = Column(Numeric(3, 2))
    sample_size = Column(Integer)
    valuation_date = Column(Date, nullable=False)
    notes = Column(Text)
    raw_data = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    vehicle = relationship("Vehicle", back_populates="valuations")

class MarginCall(Base):
    __tablename__ = "margin_call"
    
    margin_call_id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    loan_id = Column(String(36), ForeignKey("loan.loan_id"), nullable=False)
    trigger_date = Column(DateTime, default=datetime.utcnow)
    triggered_ltv = Column(Numeric(5, 4), nullable=False)
    threshold_ltv = Column(Numeric(5, 4), nullable=False)
    current_collateral_value = Column(Numeric(12, 2), nullable=False)
    required_collateral_value = Column(Numeric(12, 2), nullable=False)
    cure_amount = Column(Numeric(12, 2), nullable=False)
    cure_deadline = Column(Date, nullable=False)
    days_to_cure = Column(Integer, default=10)
    status = Column(String(20), default='active')
    cured_at = Column(DateTime)
    cure_method = Column(String(20))
    escalated_at = Column(DateTime)
    escalation_reason = Column(Text)
    borrower_notified_at = Column(DateTime)
    risk_team_notified_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    loan = relationship("Loan", back_populates="margin_calls")

class LoanVehicle(Base):
    __tablename__ = "loan_vehicle"
    
    loan_id = Column(String(36), ForeignKey("loan.loan_id"), primary_key=True)
    vin = Column(String(17), ForeignKey("vehicle.vin"), primary_key=True)
    pledged_at = Column(DateTime, default=datetime.utcnow)
    released_at = Column(DateTime)
    release_reason = Column(String(100))

class ComplianceChecklist(Base):
    __tablename__ = "compliance_checklist"
    
    checklist_id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    loan_id = Column(String(36), ForeignKey("loan.loan_id"), nullable=False)
    title_processed = Column(Boolean, default=False)
    title_processed_at = Column(DateTime)
    title_processed_by = Column(String(100))
    insurance_verified = Column(Boolean, default=False)
    insurance_verified_at = Column(DateTime)
    insurance_verified_by = Column(String(100))
    inspection_photos_received = Column(Boolean, default=False)
    inspection_photos_verified_by = Column(String(100))
    insurance_certificate_obtained = Column(Boolean, default=False)
    insurance_certificate_url = Column(String(500))
    borrower_covenants_signed = Column(Boolean, default=False)
    covenants_signed_at = Column(DateTime)
    promissory_note_generated = Column(Boolean, default=False)
    promissory_note_signed = Column(Boolean, default=False)
    security_agreement_generated = Column(Boolean, default=False)
    security_agreement_signed = Column(Boolean, default=False)
    ucc_filing_completed = Column(Boolean, default=False)
    ucc_filing_number = Column(String(100))
    gps_installed = Column(Boolean, default=False)
    gps_installation_proof_url = Column(String(500))
    all_requirements_met = Column(Boolean, default=False)
    funding_approved = Column(Boolean, default=False)
    funding_approved_by = Column(String(100))
    funding_approved_at = Column(DateTime)
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    loan = relationship("Loan", back_populates="compliance_checklist")

# Database setup
def get_engine(database_url: str):
    return create_engine(database_url)

def get_session_maker(engine):
    return sessionmaker(autocommit=False, autoflush=False, bind=engine)
