"""
Seed data for AVC platform - SQLite version
"""
from sqlalchemy.orm import Session
from database import SessionLocal
from models import Borrower, Vehicle, Loan, ComplianceChecklist, MarginCall, Valuation
from decimal import Decimal
from datetime import datetime, date, timedelta

def seed_database():
    """Seed the database with sample data"""
    db = SessionLocal()
    
    try:
        # Check if data already exists
        if db.query(Borrower).first():
            print("Database already seeded, skipping...")
            return
        
        print("Seeding database...")
        
        # Create borrowers
        borrowers = [
            Borrower(
                borrower_id='a1b2c3d4-e5f6-7890-abcd-ef1234567890',
                type='individual',
                legal_name='John Smith',
                email='john.smith@example.com',
                first_name='John',
                last_name='Smith',
                credit_score=750,
                annual_income=Decimal('150000'),
                debt_to_income_ratio=Decimal('0.25'),
                address_line1='123 Main St',
                city='New York',
                state='NY',
                zip_code='10001',
                kyc_status='verified',
                status='active'
            ),
            Borrower(
                borrower_id='b2c3d4e5-f6a7-8901-bcde-f23456789012',
                type='individual',
                legal_name='Sarah Johnson',
                email='sarah.j@example.com',
                first_name='Sarah',
                last_name='Johnson',
                credit_score=720,
                annual_income=Decimal('200000'),
                debt_to_income_ratio=Decimal('0.30'),
                address_line1='456 Oak Ave',
                city='Los Angeles',
                state='CA',
                zip_code='90001',
                kyc_status='verified',
                status='active'
            ),
            Borrower(
                borrower_id='c3d4e5f6-a7b8-9012-cdef-345678901234',
                type='business',
                legal_name='Classic Car Collectors LLC',
                email='admin@ccc-llc.com',
                business_type='LLC',
                years_in_business=5,
                annual_income=Decimal('500000'),
                debt_to_income_ratio=Decimal('0.20'),
                address_line1='789 Business Blvd',
                city='Miami',
                state='FL',
                zip_code='33101',
                kyc_status='verified',
                status='active'
            ),
            Borrower(
                borrower_id='d4e5f6a7-b8c9-0123-defa-456789012345',
                type='individual',
                legal_name='Michael Chen',
                email='m.chen@example.com',
                first_name='Michael',
                last_name='Chen',
                credit_score=680,
                annual_income=Decimal('95000'),
                debt_to_income_ratio=Decimal('0.40'),
                address_line1='321 Pine St',
                city='Seattle',
                state='WA',
                zip_code='98101',
                kyc_status='pending',
                status='active'
            )
        ]
        
        for b in borrowers:
            db.add(b)
        db.commit()
        
        # Create vehicles
        vehicles = [
            Vehicle(
                vin='WP0AB2A9XKS123456',
                owner_borrower_id='a1b2c3d4-e5f6-7890-abcd-ef1234567890',
                make='Porsche',
                model='911',
                year=1989,
                trim='Carrera 4',
                body_style='Coupe',
                transmission='Manual',
                exterior_color='Guards Red',
                condition_grade='excellent',
                mileage=45000,
                has_modifications=False,
                tier='A',
                current_appraised_value=Decimal('100000'),
                title_status='clear',
                status='approved'
            ),
            Vehicle(
                vin='JH4KA3240HC123456',
                owner_borrower_id='b2c3d4e5-f6a7-8901-bcde-f23456789012',
                make='Acura',
                model='NSX',
                year=1995,
                body_style='Coupe',
                transmission='Manual',
                exterior_color='Berlina Black',
                condition_grade='very_good',
                mileage=62000,
                has_modifications=False,
                tier='B',
                current_appraised_value=Decimal('85000'),
                title_status='clear',
                status='approved'
            ),
            Vehicle(
                vin='ZFFSG17A4J0123456',
                owner_borrower_id='c3d4e5f6-a7b8-9012-cdef-345678901234',
                make='Ferrari',
                model='Testarossa',
                year=1987,
                body_style='Coupe',
                transmission='Manual',
                exterior_color='Rosso Corsa',
                condition_grade='excellent',
                mileage=18000,
                has_modifications=False,
                tier='S',
                current_appraised_value=Decimal('175000'),
                title_status='clear',
                status='approved'
            ),
            Vehicle(
                vin='SCFHDDAJ6BG123456',
                owner_borrower_id='a1b2c3d4-e5f6-7890-abcd-ef1234567890',
                make='Aston Martin',
                model='DB9',
                year=2005,
                body_style='Coupe',
                transmission='Automatic',
                exterior_color='Silver Birch',
                condition_grade='good',
                mileage=78000,
                has_modifications=False,
                tier='B',
                current_appraised_value=Decimal('45000'),
                title_status='clear',
                status='approved'
            ),
            Vehicle(
                vin='1G1YY22GXY5123456',
                owner_borrower_id='b2c3d4e5-f6a7-8901-bcde-f23456789012',
                make='Chevrolet',
                model='Corvette',
                year=2000,
                trim='Z06',
                body_style='Coupe',
                transmission='Manual',
                exterior_color='Torch Red',
                condition_grade='very_good',
                mileage=34000,
                has_modifications=True,
                tier='C',
                current_appraised_value=Decimal('35000'),
                title_status='clear',
                status='pending_inspection'
            )
        ]
        
        for v in vehicles:
            db.add(v)
        db.commit()
        
        # Create loans
        loans = [
            Loan(
                loan_id='11111111-2222-3333-4444-555555555555',
                borrower_id='a1b2c3d4-e5f6-7890-abcd-ef1234567890',
                type='term_loan',
                amount_requested=Decimal('60000'),
                amount_approved=Decimal('60000'),
                amount_funded=Decimal('60000'),
                term_months=60,
                interest_rate=Decimal('0.0675'),
                apr=Decimal('0.0689'),
                ltv_at_origination=Decimal('0.60'),
                current_ltv=Decimal('0.60'),
                status='active',
                underwriting_decision='approved',
                principal_balance=Decimal('55000'),
                monthly_payment=Decimal('1175.50'),
                first_payment_date=date(2024, 2, 1),
                maturity_date=date(2029, 1, 1),
                funded_at=datetime(2024, 1, 1),
                application_reference='APP-2024-0001'
            ),
            Loan(
                loan_id='22222222-3333-4444-5555-666666666666',
                borrower_id='b2c3d4e5-f6a7-8901-bcde-f23456789012',
                type='term_loan',
                amount_requested=Decimal('50000'),
                amount_approved=Decimal('50000'),
                amount_funded=Decimal('50000'),
                term_months=48,
                interest_rate=Decimal('0.0650'),
                apr=Decimal('0.0662'),
                ltv_at_origination=Decimal('0.5882'),
                current_ltv=Decimal('0.80'),
                status='margin_call',
                underwriting_decision='approved',
                principal_balance=Decimal('48000'),
                monthly_payment=Decimal('1186.25'),
                first_payment_date=date(2024, 1, 15),
                maturity_date=date(2028, 1, 15),
                funded_at=datetime(2024, 1, 2),
                margin_call_triggered_at=datetime(2024, 2, 5, 9, 0, 0),
                margin_call_cure_amount=Decimal('4000'),
                application_reference='APP-2024-0002'
            ),
            Loan(
                loan_id='33333333-4444-5555-6666-777777777777',
                borrower_id='c3d4e5f6-a7b8-9012-cdef-345678901234',
                type='term_loan',
                amount_requested=Decimal('100000'),
                amount_approved=Decimal('100000'),
                term_months=72,
                interest_rate=Decimal('0.0550'),
                apr=Decimal('0.0558'),
                ltv_at_origination=Decimal('0.5714'),
                current_ltv=Decimal('0.5714'),
                status='approved',
                underwriting_decision='approved',
                monthly_payment=Decimal('1632.75'),
                application_reference='APP-2024-0003'
            ),
            Loan(
                loan_id='44444444-5555-6666-7777-888888888888',
                borrower_id='a1b2c3d4-e5f6-7890-abcd-ef1234567890',
                type='term_loan',
                amount_requested=Decimal('75000'),
                term_months=60,
                interest_rate=Decimal('0.0700'),
                status='under_review',
                application_reference='APP-2024-0004'
            )
        ]
        
        for l in loans:
            db.add(l)
        db.commit()
        
        # Link loans to vehicles
        from sqlalchemy import text
        db.execute(text("INSERT INTO loan_vehicle (loan_id, vin) VALUES ('11111111-2222-3333-4444-555555555555', 'WP0AB2A9XKS123456')"))
        db.execute(text("INSERT INTO loan_vehicle (loan_id, vin) VALUES ('22222222-3333-4444-5555-666666666666', 'JH4KA3240HC123456')"))
        db.execute(text("INSERT INTO loan_vehicle (loan_id, vin) VALUES ('33333333-4444-5555-6666-777777777777', 'ZFFSG17A4J0123456')"))
        db.execute(text("INSERT INTO loan_vehicle (loan_id, vin) VALUES ('44444444-5555-6666-7777-888888888888', 'SCFHDDAJ6BG123456')"))
        db.commit()
        
        # Create compliance checklists
        checklists = [
            ComplianceChecklist(
                loan_id='11111111-2222-3333-4444-555555555555',
                title_processed=True,
                insurance_verified=True,
                inspection_photos_received=True,
                insurance_certificate_obtained=True,
                borrower_covenants_signed=True,
                promissory_note_generated=True,
                promissory_note_signed=True,
                security_agreement_generated=True,
                security_agreement_signed=True,
                ucc_filing_completed=True,
                gps_installed=True,
                all_requirements_met=True,
                funding_approved=True,
                funding_approved_by='admin@avc.com',
                funding_approved_at=datetime(2024, 1, 1, 10, 0, 0)
            ),
            ComplianceChecklist(
                loan_id='22222222-3333-4444-5555-666666666666',
                title_processed=True,
                insurance_verified=True,
                inspection_photos_received=True,
                insurance_certificate_obtained=True,
                borrower_covenants_signed=True,
                promissory_note_generated=True,
                promissory_note_signed=True,
                security_agreement_generated=True,
                security_agreement_signed=True,
                ucc_filing_completed=True,
                gps_installed=False,
                all_requirements_met=True,
                funding_approved=True,
                funding_approved_by='admin@avc.com',
                funding_approved_at=datetime(2024, 1, 2, 10, 0, 0)
            ),
            ComplianceChecklist(
                loan_id='33333333-4444-5555-6666-777777777777',
                title_processed=True,
                insurance_verified=True,
                inspection_photos_received=True,
                insurance_certificate_obtained=True,
                borrower_covenants_signed=True,
                promissory_note_generated=True,
                promissory_note_signed=True,
                security_agreement_generated=True,
                security_agreement_signed=True,
                ucc_filing_completed=True,
                gps_installed=True,
                all_requirements_met=True,
                funding_approved=True,
                funding_approved_by='admin@avc.com',
                funding_approved_at=datetime(2024, 1, 3, 10, 0, 0)
            )
        ]
        
        for c in checklists:
            db.add(c)
        db.commit()
        
        # Create margin call
        margin_call = MarginCall(
            loan_id='22222222-3333-4444-5555-666666666666',
            triggered_ltv=Decimal('0.80'),
            threshold_ltv=Decimal('0.75'),
            current_collateral_value=Decimal('60000'),
            required_collateral_value=Decimal('64000'),
            cure_amount=Decimal('4000'),
            cure_deadline=date(2024, 2, 15),
            days_to_cure=10,
            status='active',
            borrower_notified_at=datetime(2024, 2, 5, 9, 0, 0),
            risk_team_notified_at=datetime(2024, 2, 5, 9, 0, 0)
        )
        db.add(margin_call)
        db.commit()
        
        # Create valuations
        valuations = [
            Valuation(
                vin='WP0AB2A9XKS123456',
                source='hagerty',
                value=Decimal('98000'),
                confidence_score=Decimal('0.90'),
                sample_size=15,
                valuation_date=date(2024, 1, 1),
                notes='Excellent condition, documented service history'
            ),
            Valuation(
                vin='WP0AB2A9XKS123456',
                source='bring_a_trailer',
                value=Decimal('105000'),
                confidence_score=Decimal('0.85'),
                sample_size=8,
                valuation_date=date(2024, 1, 1),
                notes='Recent comparable sales averaged $105k'
            ),
            Valuation(
                vin='WP0AB2A9XKS123456',
                source='composite',
                value=Decimal('100000'),
                confidence_score=Decimal('0.88'),
                sample_size=23,
                valuation_date=date(2024, 1, 1),
                notes='Weighted composite of all sources'
            ),
            Valuation(
                vin='JH4KA3240HC123456',
                source='composite',
                value=Decimal('85000'),
                confidence_score=Decimal('0.86'),
                sample_size=12,
                valuation_date=date(2024, 1, 1),
                notes='First generation NSX'
            ),
            Valuation(
                vin='ZFFSG17A4J0123456',
                source='composite',
                value=Decimal('175000'),
                confidence_score=Decimal('0.87'),
                sample_size=5,
                valuation_date=date(2024, 1, 1),
                notes='Conservative estimate'
            )
        ]
        
        for v in valuations:
            db.add(v)
        db.commit()
        
        print("Database seeded successfully!")
        
    except Exception as e:
        db.rollback()
        print(f"Error seeding database: {e}")
        raise
    finally:
        db.close()

if __name__ == "__main__":
    seed_database()
