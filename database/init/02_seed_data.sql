-- Seed data for AVC platform

-- Insert sample borrowers
INSERT INTO borrower (borrower_id, type, legal_name, email, first_name, last_name, credit_score, annual_income, debt_to_income_ratio, address_line1, city, state, zip_code, kyc_status, status) VALUES
('a1b2c3d4-e5f6-7890-abcd-ef1234567890', 'individual', 'John Smith', 'john.smith@example.com', 'John', 'Smith', 750, 150000, 0.25, '123 Main St', 'New York', 'NY', '10001', 'verified', 'active'),
('b2c3d4e5-f6a7-8901-bcde-f23456789012', 'individual', 'Sarah Johnson', 'sarah.j@example.com', 'Sarah', 'Johnson', 720, 200000, 0.30, '456 Oak Ave', 'Los Angeles', 'CA', '90001', 'verified', 'active'),
('c3d4e5f6-a7b8-9012-cdef-345678901234', 'business', 'Classic Car Collectors LLC', 'admin@ccc-llc.com', NULL, NULL, NULL, 500000, 0.20, '789 Business Blvd', 'Miami', 'FL', '33101', 'verified', 'active'),
('d4e5f6a7-b8c9-0123-defa-456789012345', 'individual', 'Michael Chen', 'm.chen@example.com', 'Michael', 'Chen', 680, 95000, 0.40, '321 Pine St', 'Seattle', 'WA', '98101', 'pending', 'active');

-- Insert sample vehicles
INSERT INTO vehicle (vin, owner_borrower_id, make, model, year, trim, body_style, transmission, exterior_color, condition_grade, mileage, has_modifications, tier, current_appraised_value, title_status, status) VALUES
('WP0AB2A9XKS123456', 'a1b2c3d4-e5f6-7890-abcd-ef1234567890', 'Porsche', '911', 1989, 'Carrera 4', 'Coupe', 'Manual', 'Guards Red', 'excellent', 45000, FALSE, 'A', 100000.00, 'clear', 'approved'),
('JH4KA3240HC123456', 'b2c3d4e5-f6a7-8901-bcde-f23456789012', 'Acura', 'NSX', 1995, NULL, 'Coupe', 'Manual', 'Berlina Black', 'very_good', 62000, FALSE, 'B', 85000.00, 'clear', 'approved'),
('ZFFSG17A4J0123456', 'c3d4e5f6-a7b8-9012-cdef-345678901234', 'Ferrari', 'Testarossa', 1987, NULL, 'Coupe', 'Manual', 'Rosso Corsa', 'excellent', 18000, FALSE, 'S', 175000.00, 'clear', 'approved'),
('SCFHDDAJ6BG123456', 'a1b2c3d4-e5f6-7890-abcd-ef1234567890', 'Aston Martin', 'DB9', 2005, NULL, 'Coupe', 'Automatic', 'Silver Birch', 'good', 78000, FALSE, 'B', 45000.00, 'clear', 'approved'),
('1G1YY22GXY5123456', 'b2c3d4e5-f6a7-8901-bcde-f23456789012', 'Chevrolet', 'Corvette', 2000, 'Z06', 'Coupe', 'Manual', 'Torch Red', 'very_good', 34000, TRUE, 'C', 35000.00, 'clear', 'pending_inspection');

-- Insert sample loans
INSERT INTO loan (loan_id, borrower_id, type, amount_requested, amount_approved, amount_funded, term_months, interest_rate, apr, ltv_at_origination, current_ltv, status, underwriting_decision, principal_balance, monthly_payment, first_payment_date, maturity_date, application_reference) VALUES
('11111111-2222-3333-4444-555555555555', 'a1b2c3d4-e5f6-7890-abcd-ef1234567890', 'term_loan', 60000.00, 60000.00, 60000.00, 60, 0.0675, 0.0689, 0.60, 0.60, 'active', 'approved', 55000.00, 1175.50, '2024-02-01', '2029-01-01', 'APP-2024-0001'),
('22222222-3333-4444-5555-666666666666', 'b2c3d4e5-f6a7-8901-bcde-f23456789012', 'term_loan', 50000.00, 50000.00, 50000.00, 48, 0.0650, 0.0662, 0.5882, 0.5882, 'active', 'approved', 48000.00, 1186.25, '2024-01-15', '2028-01-15', 'APP-2024-0002'),
('33333333-4444-5555-6666-777777777777', 'c3d4e5f6-a7b8-9012-cdef-345678901234', 'term_loan', 100000.00, 100000.00, NULL, 72, 0.0550, 0.0558, 0.5714, 0.5714, 'approved', 'approved', 0, 1632.75, NULL, NULL, 'APP-2024-0003'),
('44444444-5555-6666-7777-888888888888', 'a1b2c3d4-e5f6-7890-abcd-ef1234567890', 'term_loan', 75000.00, NULL, NULL, 60, 0.0700, NULL, NULL, NULL, 'under_review', NULL, 0, NULL, NULL, NULL, 'APP-2024-0004');

-- Link loans to vehicles
INSERT INTO loan_vehicle (loan_id, vin) VALUES
('11111111-2222-3333-4444-555555555555', 'WP0AB2A9XKS123456'),
('22222222-3333-4444-5555-666666666666', 'JH4KA3240HC123456'),
('33333333-4444-5555-6666-777777777777', 'ZFFSG17A4J0123456'),
('44444444-5555-6666-7777-888888888888', 'SCFHDDAJ6BG123456');

-- Insert sample valuations
INSERT INTO valuation (vin, source, value, confidence_score, sample_size, valuation_date, notes) VALUES
('WP0AB2A9XKS123456', 'hagerty', 98000.00, 0.90, 15, '2024-01-01', 'Excellent condition, documented service history'),
('WP0AB2A9XKS123456', 'bring_a_trailer', 105000.00, 0.85, 8, '2024-01-01', 'Recent comparable sales averaged $105k'),
('WP0AB2A9XKS123456', 'composite', 100000.00, 0.88, 23, '2024-01-01', 'Weighted composite of all sources'),
('JH4KA3240HC123456', 'hagerty', 82000.00, 0.88, 12, '2024-01-01', 'First generation NSX'),
('JH4KA3240HC123456', 'composite', 85000.00, 0.86, 12, '2024-01-01', 'Composite valuation'),
('ZFFSG17A4J0123456', 'auction', 180000.00, 0.85, 3, '2024-01-01', 'Recent RM Sotheby''s result'),
('ZFFSG17A4J0123456', 'composite', 175000.00, 0.87, 5, '2024-01-01', 'Conservative estimate');

-- Insert compliance checklists
INSERT INTO compliance_checklist (loan_id, title_processed, insurance_verified, inspection_photos_received, insurance_certificate_obtained, borrower_covenants_signed, promissory_note_generated, promissory_note_signed, security_agreement_generated, security_agreement_signed, ucc_filing_completed, gps_installed, all_requirements_met, funding_approved, funding_approved_by) VALUES
('11111111-2222-3333-4444-555555555555', TRUE, TRUE, TRUE, TRUE, TRUE, TRUE, TRUE, TRUE, TRUE, TRUE, TRUE, TRUE, TRUE, 'admin@avc.com'),
('22222222-3333-4444-5555-666666666666', TRUE, TRUE, TRUE, TRUE, TRUE, TRUE, TRUE, TRUE, TRUE, TRUE, FALSE, TRUE, TRUE, 'admin@avc.com'),
('33333333-4444-5555-6666-777777777777', TRUE, TRUE, TRUE, TRUE, TRUE, TRUE, TRUE, TRUE, TRUE, TRUE, TRUE, TRUE, TRUE, 'admin@avc.com');

-- Insert a sample active margin call
INSERT INTO margin_call (loan_id, triggered_ltv, threshold_ltv, current_collateral_value, required_collateral_value, cure_amount, cure_deadline, days_to_cure, status, borrower_notified_at, risk_team_notified_at) VALUES
('22222222-3333-4444-5555-666666666666', 0.80, 0.75, 60000.00, 64000.00, 4000.00, '2024-02-15', 10, 'active', '2024-02-05 09:00:00', '2024-02-05 09:00:00');

-- Update loan with margin call
UPDATE loan SET 
    status = 'margin_call', 
    margin_call_triggered_at = '2024-02-05 09:00:00',
    margin_call_cure_amount = 4000.00,
    current_ltv = 0.80
WHERE loan_id = '22222222-3333-4444-5555-666666666666';
