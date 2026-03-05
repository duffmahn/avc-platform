import React from 'react';

const styles = {
  container: {
    maxWidth: '1000px',
    margin: '0 auto',
    padding: '2rem',
  },
  header: {
    borderBottom: '2px solid #3182ce',
    paddingBottom: '1rem',
    marginBottom: '2rem',
  },
  title: {
    fontSize: '2.5rem',
    color: '#1a365d',
    marginBottom: '0.5rem',
  },
  subtitle: {
    fontSize: '1.2rem',
    color: '#666',
  },
  section: {
    marginBottom: '3rem',
  },
  sectionTitle: {
    fontSize: '1.5rem',
    color: '#2c5282',
    marginBottom: '1rem',
    borderLeft: '4px solid #3182ce',
    paddingLeft: '1rem',
  },
  paragraph: {
    lineHeight: '1.8',
    color: '#333',
    marginBottom: '1rem',
  },
  featureGrid: {
    display: 'grid',
    gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))',
    gap: '1.5rem',
    marginTop: '1.5rem',
  },
  featureCard: {
    backgroundColor: '#f7fafc',
    border: '1px solid #e2e8f0',
    borderRadius: '8px',
    padding: '1.5rem',
  },
  featureTitle: {
    fontSize: '1.1rem',
    fontWeight: 'bold',
    color: '#2d3748',
    marginBottom: '0.5rem',
  },
  featureDesc: {
    color: '#666',
    fontSize: '0.95rem',
  },
  codeBlock: {
    backgroundColor: '#2d3748',
    color: '#e2e8f0',
    padding: '1rem',
    borderRadius: '6px',
    fontFamily: 'monospace',
    fontSize: '0.9rem',
    overflow: 'auto',
    margin: '1rem 0',
  },
  tierTable: {
    width: '100%',
    borderCollapse: 'collapse',
    marginTop: '1rem',
  },
  tableHeader: {
    backgroundColor: '#3182ce',
    color: 'white',
    padding: '0.75rem',
    textAlign: 'left',
  },
  tableCell: {
    padding: '0.75rem',
    borderBottom: '1px solid #e2e8f0',
  },
  architecture: {
    backgroundColor: '#f7fafc',
    border: '1px solid #e2e8f0',
    borderRadius: '8px',
    padding: '1.5rem',
    fontFamily: 'monospace',
    fontSize: '0.85rem',
    lineHeight: '1.6',
    overflow: 'auto',
  },
  statusBadge: {
    display: 'inline-block',
    padding: '0.25rem 0.75rem',
    borderRadius: '9999px',
    fontSize: '0.75rem',
    fontWeight: 'bold',
    marginRight: '0.5rem',
  },
  statusComplete: {
    backgroundColor: '#c6f6d5',
    color: '#22543d',
  },
  statusPartial: {
    backgroundColor: '#fefcbf',
    color: '#744210',
  },
  statusPlanned: {
    backgroundColor: '#e2e8f0',
    color: '#4a5568',
  },
  link: {
    color: '#3182ce',
    textDecoration: 'none',
  },
};

const About = () => {
  return (
    <div style={styles.container}>
      <header style={styles.header}>
        <h1 style={styles.title}>AVC Platform</h1>
        <p style={styles.subtitle}>
          Appreciating Vehicle Credit - A secured lending platform for high-value classic cars
        </p>
      </header>

      {/* Overview */}
      <section style={styles.section}>
        <h2 style={styles.sectionTitle}>What is AVC?</h2>
        <p style={styles.paragraph}>
          AVC (Appreciating Vehicle Credit) is a fintech platform that enables secured term loans and 
          lines of credit backed by high-value, appreciating vehicles. Unlike traditional auto loans 
          for depreciating assets, AVC specializes in classic cars, supercars, and collectible vehicles 
          that tend to appreciate in value over time.
        </p>
        <p style={styles.paragraph}>
          This platform demonstrates a complete microservices architecture with automated underwriting, 
          real-time collateral valuation, and margin-call monitoring - similar to how securities-based 
          lending works, but for vehicles.
        </p>
      </section>

      {/* Architecture */}
      <section style={styles.section}>
        <h2 style={styles.sectionTitle}>System Architecture</h2>
        <p style={styles.paragraph}>
          The platform is built as a distributed system with separate services for different concerns:
        </p>
        <div style={styles.architecture}>
{`┌─────────────────────────────────────────────────────────────────┐
│                        CLIENT LAYER                              │
│  React Frontend (Port 3000)                                      │
│  - Dashboard, Loan Management, Applications                      │
└──────────────────────────┬──────────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────────┐
│                      API LAYER                                   │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │   Backend    │  │  Valuation   │  │  Monitoring  │          │
│  │   :8000      │  │   :8001      │  │   :8002      │          │
│  │              │  │              │  │              │          │
│  │ • Loans      │  │ • Multi-src  │  │ • Margin     │          │
│  │ • Borrowers  │  │   valuation  │  │   calls      │          │
│  │ • Underwrite │  │ • Market     │  │ • Alerts     │          │
│  │ • Compliance │  │   trends     │  │ • Portfolio  │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
└──────────────────────────┬──────────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────────┐
│                      DATA LAYER                                  │
│  SQLite Database (Port 8000)                                     │
│  - Borrowers, Vehicles, Loans, Valuations                        │
│  - Compliance checklists, Margin calls                           │
└─────────────────────────────────────────────────────────────────┘`}
        </div>
      </section>

      {/* Key Features */}
      <section style={styles.section}>
        <h2 style={styles.sectionTitle}>Key Features Implemented</h2>
        <div style={styles.featureGrid}>
          <div style={styles.featureCard}>
            <div style={styles.featureTitle}>🔍 Multi-Source Valuation</div>
            <div style={styles.featureDesc}>
              Aggregates vehicle values from Hagerty Price Guide, Bring-a-Trailer auction results, 
              and major auction houses. Calculates weighted composite with confidence scores.
            </div>
          </div>
          
          <div style={styles.featureCard}>
            <div style={styles.featureTitle}>📊 Tier-Based Underwriting</div>
            <div style={styles.featureDesc}>
              Vehicle classification system (S, A, B, C tiers) with corresponding LTV limits. 
              Automated credit decisions based on credit score, DTI, and collateral value.
            </div>
          </div>
          
          <div style={styles.featureCard}>
            <div style={styles.featureTitle}>⚠️ Margin Call Monitoring</div>
            <div style={styles.featureDesc}>
              Automated monthly portfolio monitoring. Triggers margin calls when LTV exceeds 75%. 
              10-day cure period with escalation to collections.
            </div>
          </div>
          
          <div style={styles.featureCard}>
            <div style={styles.featureTitle}>✅ Compliance Checklist</div>
            <div style={styles.featureDesc}>
              Pre-funding requirements tracking: title verification, insurance, inspection photos, 
              UCC filings. Prevents funding until all requirements met.
            </div>
          </div>
          
          <div style={styles.featureCard}>
            <div style={styles.featureTitle}>📈 Portfolio Analytics</div>
            <div style={styles.featureDesc}>
              Dashboard with portfolio exposure, average LTV, concentration risk by make/model, 
              and margin call tracking. Visual charts and KPIs.
            </div>
          </div>
          
          <div style={styles.featureCard}>
            <div style={styles.featureTitle}>🔒 Risk Controls</div>
            <div style={styles.featureDesc}>
              Concentration limits (max 15% per model), fraud detection framework, VIN validation, 
              and automated underwriting rules engine.
            </div>
          </div>
        </div>
      </section>

      {/* Vehicle Tiers */}
      <section style={styles.section}>
        <h2 style={styles.sectionTitle}>Vehicle Classification System</h2>
        <table style={styles.tierTable}>
          <thead>
            <tr>
              <th style={styles.tableHeader}>Tier</th>
              <th style={styles.tableHeader}>Description</th>
              <th style={styles.tableHeader}>Examples</th>
              <th style={styles.tableHeader}>Max LTV</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td style={styles.tableCell}><strong>S</strong></td>
              <td style={styles.tableCell}>Supercar/Hypercar</td>
              <td style={styles.tableCell}>Ferrari Testarossa, McLaren F1</td>
              <td style={styles.tableCell}>60%</td>
            </tr>
            <tr>
              <td style={styles.tableCell}><strong>A</strong></td>
              <td style={styles.tableCell}>Blue-chip classics</td>
              <td style={styles.tableCell}>Porsche 911, Jaguar E-Type</td>
              <td style={styles.tableCell}>60%</td>
            </tr>
            <tr>
              <td style={styles.tableCell}><strong>B</strong></td>
              <td style={styles.tableCell}>Strong appreciation potential</td>
              <td style={styles.tableCell}>Acura NSX, Aston Martin DB9</td>
              <td style={styles.tableCell}>50%</td>
            </tr>
            <tr>
              <td style={styles.tableCell}><strong>C</strong></td>
              <td style={styles.tableCell}>Stable/value-holding</td>
              <td style={styles.tableCell}>Chevrolet Corvette, Ford Mustang</td>
              <td style={styles.tableCell}>40%</td>
            </tr>
          </tbody>
        </table>
      </section>

      {/* Underwriting Rules */}
      <section style={styles.section}>
        <h2 style={styles.sectionTitle}>Underwriting Rules Engine</h2>
        <p style={styles.paragraph}>
          The automated underwriting system evaluates applications using multiple factors:
        </p>
        <ul style={{ lineHeight: '1.8', color: '#333' }}>
          <li><strong>Credit Score:</strong> Minimum 680 required</li>
          <li><strong>DTI Ratio:</strong> Maximum 43% debt-to-income</li>
          <li><strong>Income:</strong> Minimum $75,000 annual income</li>
          <li><strong>LTV Limits:</strong> Tier-based (40-60% depending on vehicle class)</li>
          <li><strong>Adjustments:</strong> Condition, mileage, modifications, market trend</li>
          <li><strong>Concentration:</strong> Max 15% portfolio exposure per model</li>
        </ul>
        <p style={styles.paragraph}>
          Loans exceeding $1M require manual committee approval. Manual review triggered for 
          LTV above 90% of tier limit.
        </p>
      </section>

      {/* Sample Data */}
      <section style={styles.section}>
        <h2 style={styles.sectionTitle}>Sample Data Included</h2>
        <p style={styles.paragraph}>
          The platform comes pre-loaded with realistic sample data for testing:
        </p>
        <div style={styles.codeBlock}>
{`Borrowers:
  • John Smith - Credit: 750, Income: $150k (Individual)
  • Sarah Johnson - Credit: 720, Income: $200k (Individual)
  • Classic Car Collectors LLC - Business account
  • Michael Chen - Credit: 680, Income: $95k (Individual)

Vehicles:
  • 1989 Porsche 911 Carrera 4 - Tier A - $100k value
  • 1995 Acura NSX - Tier B - $85k value
  • 1987 Ferrari Testarossa - Tier S - $175k value
  • 2005 Aston Martin DB9 - Tier B - $45k value
  • 2000 Chevrolet Corvette Z06 - Tier C - $35k value

Loans:
  • APP-2024-0001: $60k on Porsche 911 at 60% LTV (ACTIVE)
  • APP-2024-0002: $50k on NSX at ~59% LTV (MARGIN CALL - Active)
  • APP-2024-0003: $100k on Ferrari (APPROVED)
  • APP-2024-0004: $75k on Aston Martin (UNDER REVIEW)`}
        </div>
      </section>

      {/* API Endpoints */}
      <section style={styles.section}>
        <h2 style={styles.sectionTitle}>API Documentation</h2>
        <p style={styles.paragraph}>
          Interactive API documentation is available via Swagger UI:
        </p>
        <ul style={{ lineHeight: '1.8', color: '#333' }}>
          <li><a href="http://localhost:8000/docs" style={styles.link}>Backend API Docs</a> - Main business logic</li>
          <li><a href="http://localhost:8001/docs" style={styles.link}>Valuation API Docs</a> - Vehicle valuations</li>
          <li><a href="http://localhost:8002/docs" style={styles.link}>Monitoring API Docs</a> - Margin call monitoring</li>
        </ul>
        <p style={styles.paragraph}>
          Key endpoints:
        </p>
        <div style={styles.codeBlock}>
{`POST   /api/v1/applications          Submit loan application
POST   /api/v1/loans/{id}/underwrite Run underwriting
POST   /api/v1/loans/{id}/fund        Fund approved loan
GET    /api/v1/valuations/{vin}      Get vehicle valuation
GET    /api/v1/margin-calls          List margin calls
GET    /api/v1/dashboard/portfolio-summary  Portfolio analytics`}
        </div>
      </section>

      {/* Tech Stack */}
      <section style={styles.section}>
        <h2 style={styles.sectionTitle}>Technology Stack</h2>
        <div style={styles.featureGrid}>
          <div style={styles.featureCard}>
            <div style={styles.featureTitle}>Backend</div>
            <div style={styles.featureDesc}>
              Python 3.12, FastAPI, SQLAlchemy, SQLite
            </div>
          </div>
          <div style={styles.featureCard}>
            <div style={styles.featureTitle}>Frontend</div>
            <div style={styles.featureDesc}>
              React 18, Recharts, React Router
            </div>
          </div>
          <div style={styles.featureCard}>
            <div style={styles.featureTitle}>Database</div>
            <div style={styles.featureDesc}>
              SQLite (dev), PostgreSQL schema ready
            </div>
          </div>
          <div style={styles.featureCard}>
            <div style={styles.featureTitle}>DevOps</div>
            <div style={styles.featureDesc}>
              Docker, Docker Compose, Render deployment ready
            </div>
          </div>
        </div>
      </section>

      {/* Roadmap */}
      <section style={styles.section}>
        <h2 style={styles.sectionTitle}>Implementation Status</h2>
        <table style={styles.tierTable}>
          <thead>
            <tr>
              <th style={styles.tableHeader}>Feature</th>
              <th style={styles.tableHeader}>Status</th>
              <th style={styles.tableHeader}>Notes</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td style={styles.tableCell}>Multi-service Architecture</td>
              <td style={styles.tableCell}><span style={{...styles.statusBadge, ...styles.statusComplete}}>✓ Complete</span></td>
              <td style={styles.tableCell}>4 services running independently</td>
            </tr>
            <tr>
              <td style={styles.tableCell}>Database Schema</td>
              <td style={styles.tableCell}><span style={{...styles.statusBadge, ...styles.statusComplete}}>✓ Complete</span></td>
              <td style={styles.tableCell}>12 tables with relationships</td>
            </tr>
            <tr>
              <td style={styles.tableCell}>Valuation Engine</td>
              <td style={styles.tableCell}><span style={{...styles.statusBadge, ...styles.statusPartial}}>⚠ Mock Data</span></td>
              <td style={styles.tableCell}>Framework ready, needs real APIs</td>
            </tr>
            <tr>
              <td style={styles.tableCell}>Underwriting Rules</td>
              <td style={styles.tableCell}><span style={{...styles.statusBadge, ...styles.statusComplete}}>✓ Complete</span></td>
              <td style={styles.tableCell}>Tier-based LTV, credit checks</td>
            </tr>
            <tr>
              <td style={styles.tableCell}>Margin Call Monitoring</td>
              <td style={styles.tableCell}><span style={{...styles.statusBadge, ...styles.statusComplete}}>✓ Complete</span></td>
              <td style={styles.tableCell}>Automated with escalation workflow</td>
            </tr>
            <tr>
              <td style={styles.tableCell}>Compliance Checklist</td>
              <td style={styles.tableCell}><span style={{...styles.statusBadge, ...styles.statusComplete}}>✓ Complete</span></td>
              <td style={styles.tableCell}>Pre-funding requirements tracking</td>
            </tr>
            <tr>
              <td style={styles.tableCell}>Authentication</td>
              <td style={styles.tableCell}><span style={{...styles.statusBadge, ...styles.statusPlanned}}>✗ Not Started</span></td>
              <td style={styles.tableCell}>JWT, login/logout needed</td>
            </tr>
            <tr>
              <td style={styles.tableCell}>Payment Processing</td>
              <td style={styles.tableCell}><span style={{...styles.statusBadge, ...styles.statusPlanned}}>✗ Not Started</span></td>
              <td style={styles.tableCell}>ACH integration (Plaid/Stripe)</td>
            </tr>
            <tr>
              <td style={styles.tableCell}>Document Generation</td>
              <td style={styles.tableCell}><span style={{...styles.statusBadge, ...styles.statusPlanned}}>✗ Not Started</span></td>
              <td style={styles.tableCell}>PDF generation, e-signatures</td>
            </tr>
            <tr>
              <td style={styles.tableCell}>Blockchain/NFT</td>
              <td style={styles.tableCell}><span style={{...styles.statusBadge, ...styles.statusPlanned}}>✗ Spec Only</span></td>
              <td style={styles.tableCell}>Smart contract designed, not implemented</td>
            </tr>
          </tbody>
        </table>
      </section>

      {/* Footer */}
      <section style={{...styles.section, textAlign: 'center', marginTop: '4rem', paddingTop: '2rem', borderTop: '1px solid #e2e8f0'}}>
        <p style={{ color: '#666' }}>
          Built as a fintech system design demonstration. 
          Not intended for production use without additional security and compliance work.
        </p>
        <p style={{ color: '#999', fontSize: '0.9rem', marginTop: '1rem' }}>
          Created March 2026 | FastAPI + React + SQLite
        </p>
      </section>
    </div>
  );
};

export default About;
