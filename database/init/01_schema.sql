-- AVC Database Schema
-- PostgreSQL 15

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- ============================================
-- 1. BORROWER TABLE
-- ============================================
CREATE TABLE borrower (
    borrower_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    type VARCHAR(20) NOT NULL CHECK (type IN ('individual', 'business', 'dealer')),
    legal_name VARCHAR(255) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    phone VARCHAR(20),
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    date_of_birth DATE,
    ssn_last_four CHAR(4),
    ein VARCHAR(20),
    business_type VARCHAR(50),
    years_in_business INTEGER,
    credit_score INTEGER CHECK (credit_score >= 300 AND credit_score <= 850),
    credit_score_date TIMESTAMP,
    annual_income DECIMAL(15, 2),
    income_verification_status VARCHAR(20) DEFAULT 'pending' 
        CHECK (income_verification_status IN ('pending', 'verified', 'failed')),
    debt_to_income_ratio DECIMAL(5, 4),
    address_line1 VARCHAR(255),
    address_line2 VARCHAR(255),
    city VARCHAR(100),
    state CHAR(2),
    zip_code VARCHAR(10),
    country VARCHAR(2) DEFAULT 'US',
    kyc_status VARCHAR(20) DEFAULT 'pending' 
        CHECK (kyc_status IN ('pending', 'verified', 'failed', 'review_required')),
    kyc_verified_at TIMESTAMP,
    sanctions_check_passed BOOLEAN DEFAULT FALSE,
    bank_account_number_encrypted VARCHAR(255),
    bank_routing_number VARCHAR(9),
    bank_name VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(20) DEFAULT 'active' 
        CHECK (status IN ('active', 'inactive', 'suspended', 'blacklisted'))
);

CREATE INDEX idx_borrower_email ON borrower(email);
CREATE INDEX idx_borrower_credit_score ON borrower(credit_score);
CREATE INDEX idx_borrower_status ON borrower(status);

-- ============================================
-- 2. VEHICLE/COLLATERAL TABLE
-- ============================================
CREATE TABLE vehicle (
    vin VARCHAR(17) PRIMARY KEY,
    owner_borrower_id UUID NOT NULL REFERENCES borrower(borrower_id),
    make VARCHAR(100) NOT NULL,
    model VARCHAR(100) NOT NULL,
    year INTEGER NOT NULL CHECK (year >= 1900 AND year <= EXTRACT(YEAR FROM CURRENT_DATE) + 1),
    trim VARCHAR(100),
    body_style VARCHAR(50),
    transmission VARCHAR(50),
    engine VARCHAR(100),
    drivetrain VARCHAR(20),
    exterior_color VARCHAR(50),
    interior_color VARCHAR(50),
    condition_grade VARCHAR(10) CHECK (condition_grade IN ('excellent', 'very_good', 'good', 'fair', 'poor')),
    mileage INTEGER,
    has_modifications BOOLEAN DEFAULT FALSE,
    modification_notes TEXT,
    service_history_verified BOOLEAN DEFAULT FALSE,
    tier CHAR(1) NOT NULL CHECK (tier IN ('S', 'A', 'B', 'C')),
    current_appraised_value DECIMAL(12, 2),
    appraisal_date TIMESTAMP,
    appraisal_confidence DECIMAL(3, 2) CHECK (appraisal_confidence >= 0 AND appraisal_confidence <= 1),
    title_status VARCHAR(20) DEFAULT 'pending_verification' 
        CHECK (title_status IN ('pending_verification', 'clear', 'has_lien', 'salvage', 'rebuilt')),
    registration_state CHAR(2),
    registration_expiry DATE,
    insurance_carrier VARCHAR(100),
    insurance_policy_number VARCHAR(100),
    insurance_expiry DATE,
    insurance_verified BOOLEAN DEFAULT FALSE,
    gps_device_id VARCHAR(50),
    gps_installed_at TIMESTAMP,
    last_gps_ping TIMESTAMP,
    last_reported_mileage INTEGER,
    last_mileage_update TIMESTAMP,
    status VARCHAR(20) DEFAULT 'pending_inspection' 
        CHECK (status IN ('pending_inspection', 'approved', 'rejected', 'collateral_active', 'released', 'repossessed')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    inspected_by UUID,
    inspection_notes TEXT
);

CREATE INDEX idx_vehicle_owner ON vehicle(owner_borrower_id);
CREATE INDEX idx_vehicle_tier ON vehicle(tier);
CREATE INDEX idx_vehicle_status ON vehicle(status);
CREATE INDEX idx_vehicle_make_model ON vehicle(make, model);
CREATE INDEX idx_vehicle_gps ON vehicle(gps_device_id);

-- ============================================
-- 3. LOAN TABLE
-- ============================================
CREATE TYPE loan_type AS ENUM ('term_loan', 'line_of_credit');
CREATE TYPE loan_status AS ENUM (
    'draft',
    'submitted',
    'under_review',
    'pending_collateral',
    'pending_documents',
    'approved',
    'funded',
    'active',
    'margin_call',
    'collections',
    'paid_off',
    'defaulted',
    'cancelled'
);

CREATE TABLE loan (
    loan_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    borrower_id UUID NOT NULL REFERENCES borrower(borrower_id),
    type loan_type NOT NULL,
    amount_requested DECIMAL(12, 2) NOT NULL,
    amount_approved DECIMAL(12, 2),
    amount_funded DECIMAL(12, 2),
    term_months INTEGER CHECK (term_months BETWEEN 12 AND 120),
    interest_rate DECIMAL(5, 4) NOT NULL,
    apr DECIMAL(5, 4),
    credit_limit DECIMAL(12, 2),
    available_credit DECIMAL(12, 2),
    ltv_at_origination DECIMAL(5, 4),
    current_ltv DECIMAL(5, 4),
    max_allowed_ltv DECIMAL(5, 4) DEFAULT 0.60,
    margin_call_threshold_ltv DECIMAL(5, 4) DEFAULT 0.75,
    status loan_status DEFAULT 'draft',
    status_reason TEXT,
    underwriting_decision VARCHAR(20) CHECK (underwriting_decision IN ('approved', 'declined', 'manual_review')),
    underwriter_notes TEXT,
    reviewed_by UUID,
    reviewed_at TIMESTAMP,
    funded_at TIMESTAMP,
    first_payment_date DATE,
    maturity_date DATE,
    payment_frequency VARCHAR(20) DEFAULT 'monthly' 
        CHECK (payment_frequency IN ('monthly', 'quarterly', 'semi_annual')),
    monthly_payment DECIMAL(10, 2),
    principal_balance DECIMAL(12, 2) DEFAULT 0,
    accrued_interest DECIMAL(12, 2) DEFAULT 0,
    total_paid_principal DECIMAL(12, 2) DEFAULT 0,
    total_paid_interest DECIMAL(12, 2) DEFAULT 0,
    margin_call_triggered_at TIMESTAMP,
    margin_call_resolved_at TIMESTAMP,
    margin_call_cure_amount DECIMAL(12, 2),
    nft_token_id VARCHAR(100),
    nft_contract_address VARCHAR(42),
    nft_minted_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    application_reference VARCHAR(50) UNIQUE
);

CREATE INDEX idx_loan_borrower ON loan(borrower_id);
CREATE INDEX idx_loan_status ON loan(status);
CREATE INDEX idx_loan_current_ltv ON loan(current_ltv);
CREATE INDEX idx_loan_margin_call ON loan(margin_call_triggered_at) WHERE margin_call_triggered_at IS NOT NULL;

-- ============================================
-- 4. LOAN_VEHICLE JUNCTION
-- ============================================
CREATE TABLE loan_vehicle (
    loan_id UUID REFERENCES loan(loan_id) ON DELETE CASCADE,
    vin VARCHAR(17) REFERENCES vehicle(vin) ON DELETE CASCADE,
    pledged_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    released_at TIMESTAMP,
    release_reason VARCHAR(100),
    PRIMARY KEY (loan_id, vin)
);

CREATE INDEX idx_loan_vehicle_vin ON loan_vehicle(vin);

-- ============================================
-- 5. VALUATION TABLE
-- ============================================
CREATE TYPE valuation_source AS ENUM ('hagerty', 'bring_a_trailer', 'auction', 'manual', 'composite');

CREATE TABLE valuation (
    valuation_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    vin VARCHAR(17) NOT NULL REFERENCES vehicle(vin),
    source valuation_source NOT NULL,
    source_reference VARCHAR(255),
    value DECIMAL(12, 2) NOT NULL,
    currency CHAR(3) DEFAULT 'USD',
    confidence_score DECIMAL(3, 2) CHECK (confidence_score >= 0 AND confidence_score <= 1),
    sample_size INTEGER,
    valuation_date DATE NOT NULL,
    auction_house VARCHAR(100),
    auction_date DATE,
    hammer_price DECIMAL(12, 2),
    fees DECIMAL(10, 2),
    condition_adjustment DECIMAL(10, 2) DEFAULT 0,
    mileage_adjustment DECIMAL(10, 2) DEFAULT 0,
    notes TEXT,
    created_by VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    raw_data JSONB
);

CREATE INDEX idx_valuation_vin ON valuation(vin);
CREATE INDEX idx_valuation_date ON valuation(valuation_date);
CREATE INDEX idx_valuation_source ON valuation(source);

-- ============================================
-- 6. TITLE_RECORD TABLE
-- ============================================
CREATE TABLE title_record (
    record_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    vin VARCHAR(17) NOT NULL REFERENCES vehicle(vin),
    state CHAR(2) NOT NULL,
    title_number VARCHAR(100),
    issue_date DATE,
    has_lien BOOLEAN DEFAULT FALSE,
    lienholder_name VARCHAR(255),
    lienholder_address TEXT,
    lien_date DATE,
    lien_amount DECIMAL(12, 2),
    avc_lien_recorded BOOLEAN DEFAULT FALSE,
    avc_lien_date DATE,
    avc_etl_reference VARCHAR(100),
    previous_liens_cleared BOOLEAN DEFAULT TRUE,
    verified_with_dmv BOOLEAN DEFAULT FALSE,
    dmv_verification_date TIMESTAMP,
    dmv_response_code VARCHAR(50),
    title_image_url VARCHAR(500),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_by VARCHAR(100)
);

CREATE INDEX idx_title_vin ON title_record(vin);
CREATE INDEX idx_title_state ON title_record(state);
CREATE INDEX idx_title_avc_lien ON title_record(avc_lien_recorded);

-- ============================================
-- 7. INSPECTION TABLE
-- ============================================
CREATE TABLE inspection (
    inspection_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    loan_id UUID REFERENCES loan(loan_id),
    vin VARCHAR(17) REFERENCES vehicle(vin),
    inspector_name VARCHAR(100),
    inspector_license VARCHAR(50),
    inspection_type VARCHAR(20) DEFAULT 'pre_funding' 
        CHECK (inspection_type IN ('pre_funding', 'annual', 'margin_call', 'default')),
    overall_score INTEGER CHECK (overall_score BETWEEN 1 AND 100),
    body_condition INTEGER CHECK (body_condition BETWEEN 1 AND 5),
    mechanical_condition INTEGER CHECK (mechanical_condition BETWEEN 1 AND 5),
    interior_condition INTEGER CHECK (interior_condition BETWEEN 1 AND 5),
    odometer_reading INTEGER,
    odometer_verified BOOLEAN DEFAULT FALSE,
    inspector_notes TEXT,
    recommendations TEXT,
    photo_urls TEXT[],
    inspection_location VARCHAR(255),
    latitude DECIMAL(10, 8),
    longitude DECIMAL(11, 8),
    status VARCHAR(20) DEFAULT 'scheduled' 
        CHECK (status IN ('scheduled', 'in_progress', 'completed', 'failed')),
    scheduled_at TIMESTAMP,
    completed_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_inspection_loan ON inspection(loan_id);
CREATE INDEX idx_inspection_vin ON inspection(vin);
CREATE INDEX idx_inspection_status ON inspection(status);

-- ============================================
-- 8. COMPLIANCE_CHECKLIST TABLE
-- ============================================
CREATE TABLE compliance_checklist (
    checklist_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    loan_id UUID NOT NULL REFERENCES loan(loan_id),
    title_processed BOOLEAN DEFAULT FALSE,
    title_processed_at TIMESTAMP,
    title_processed_by VARCHAR(100),
    insurance_verified BOOLEAN DEFAULT FALSE,
    insurance_verified_at TIMESTAMP,
    insurance_verified_by VARCHAR(100),
    inspection_photos_received BOOLEAN DEFAULT FALSE,
    inspection_photos_verified_by VARCHAR(100),
    insurance_certificate_obtained BOOLEAN DEFAULT FALSE,
    insurance_certificate_url VARCHAR(500),
    borrower_covenants_signed BOOLEAN DEFAULT FALSE,
    covenants_signed_at TIMESTAMP,
    promissory_note_generated BOOLEAN DEFAULT FALSE,
    promissory_note_signed BOOLEAN DEFAULT FALSE,
    security_agreement_generated BOOLEAN DEFAULT FALSE,
    security_agreement_signed BOOLEAN DEFAULT FALSE,
    ucc_filing_completed BOOLEAN DEFAULT FALSE,
    ucc_filing_number VARCHAR(100),
    gps_installed BOOLEAN DEFAULT FALSE,
    gps_installation_proof_url VARCHAR(500),
    all_requirements_met BOOLEAN DEFAULT FALSE,
    funding_approved BOOLEAN DEFAULT FALSE,
    funding_approved_by VARCHAR(100),
    funding_approved_at TIMESTAMP,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_checklist_loan ON compliance_checklist(loan_id);
CREATE INDEX idx_checklist_all_met ON compliance_checklist(all_requirements_met);

-- ============================================
-- 9. PAYMENT TABLE
-- ============================================
CREATE TYPE payment_type AS ENUM ('principal_interest', 'principal_only', 'interest_only', 'fee', 'margin_call_cure');
CREATE TYPE payment_method AS ENUM ('ach_debit', 'ach_credit', 'wire', 'check', 'crypto');
CREATE TYPE payment_status AS ENUM ('scheduled', 'processing', 'completed', 'failed', 'returned');

CREATE TABLE payment (
    payment_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    loan_id UUID NOT NULL REFERENCES loan(loan_id),
    type payment_type NOT NULL,
    method payment_method NOT NULL,
    amount DECIMAL(10, 2) NOT NULL,
    principal_portion DECIMAL(10, 2),
    interest_portion DECIMAL(10, 2),
    fee_portion DECIMAL(10, 2),
    scheduled_date DATE NOT NULL,
    due_date DATE NOT NULL,
    paid_date TIMESTAMP,
    status payment_status DEFAULT 'scheduled',
    failure_reason TEXT,
    transaction_reference VARCHAR(100),
    bank_trace_number VARCHAR(100),
    is_margin_call_cure BOOLEAN DEFAULT FALSE,
    margin_call_reference UUID,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    processed_at TIMESTAMP,
    processed_by VARCHAR(100)
);

CREATE INDEX idx_payment_loan ON payment(loan_id);
CREATE INDEX idx_payment_scheduled ON payment(scheduled_date);
CREATE INDEX idx_payment_status ON payment(status);

-- ============================================
-- 10. MARGIN_CALL TABLE
-- ============================================
CREATE TYPE margin_call_status AS ENUM ('active', 'cured', 'escalated', 'defaulted');

CREATE TABLE margin_call (
    margin_call_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    loan_id UUID NOT NULL REFERENCES loan(loan_id),
    trigger_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    triggered_ltv DECIMAL(5, 4) NOT NULL,
    threshold_ltv DECIMAL(5, 4) NOT NULL,
    current_collateral_value DECIMAL(12, 2) NOT NULL,
    required_collateral_value DECIMAL(12, 2) NOT NULL,
    cure_amount DECIMAL(12, 2) NOT NULL,
    cure_deadline DATE NOT NULL,
    days_to_cure INTEGER DEFAULT 10,
    status margin_call_status DEFAULT 'active',
    cured_at TIMESTAMP,
    cure_method VARCHAR(20) CHECK (cure_method IN ('payment', 'additional_collateral', 'vehicle_sale')),
    cure_amount_actual DECIMAL(12, 2),
    escalated_at TIMESTAMP,
    escalation_reason TEXT,
    escalated_to VARCHAR(100),
    borrower_notified_at TIMESTAMP,
    risk_team_notified_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_margin_call_loan ON margin_call(loan_id);
CREATE INDEX idx_margin_call_status ON margin_call(status);
CREATE INDEX idx_margin_call_deadline ON margin_call(cure_deadline);

-- ============================================
-- 11. CONCENTRATION_LIMIT TABLE
-- ============================================
CREATE TABLE concentration_limit (
    limit_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    limit_type VARCHAR(20) NOT NULL CHECK (limit_type IN ('make_model', 'make', 'decade', 'tier', 'borrower')),
    make VARCHAR(100),
    model VARCHAR(100),
    decade_start INTEGER,
    tier CHAR(1),
    borrower_id UUID REFERENCES borrower(borrower_id),
    max_exposure_amount DECIMAL(15, 2),
    max_exposure_percentage DECIMAL(5, 4),
    effective_date DATE NOT NULL,
    expiry_date DATE,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================
-- 12. AUDIT_LOG TABLE
-- ============================================
CREATE TABLE audit_log (
    log_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    table_name VARCHAR(50) NOT NULL,
    record_id UUID NOT NULL,
    action VARCHAR(20) NOT NULL CHECK (action IN ('INSERT', 'UPDATE', 'DELETE')),
    old_values JSONB,
    new_values JSONB,
    changed_by VARCHAR(100),
    changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    ip_address INET,
    user_agent TEXT
);

CREATE INDEX idx_audit_table_record ON audit_log(table_name, record_id);
CREATE INDEX idx_audit_changed_at ON audit_log(changed_at);

-- ============================================
-- TRIGGERS FOR UPDATED_AT
-- ============================================
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_borrower_updated_at BEFORE UPDATE ON borrower
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_vehicle_updated_at BEFORE UPDATE ON vehicle
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_loan_updated_at BEFORE UPDATE ON loan
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_title_record_updated_at BEFORE UPDATE ON title_record
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_compliance_checklist_updated_at BEFORE UPDATE ON compliance_checklist
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_margin_call_updated_at BEFORE UPDATE ON margin_call
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
