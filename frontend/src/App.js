import React, { useState, useEffect, useCallback, useMemo } from 'react';
import { BrowserRouter as Router, Routes, Route, NavLink, useParams } from 'react-router-dom';
import axios from 'axios';
import {
  PieChart,
  Pie,
  Cell,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from 'recharts';
import About from './About';
import './App.css';

const API_URL = process.env.REACT_APP_API_URL || '';

const TIER_LTV_LIMITS = {
  S: 0.6,
  A: 0.6,
  B: 0.5,
  C: 0.4,
};

const STATUS_CLASS = {
  submitted: 'pill pill-submitted',
  under_review: 'pill pill-review',
  approved: 'pill pill-approved',
  funded: 'pill pill-funded',
  active: 'pill pill-active',
  margin_call: 'pill pill-margin',
  cancelled: 'pill pill-cancelled',
  cured: 'pill pill-cured',
};

function formatCurrency(value) {
  return Number(value || 0).toLocaleString(undefined, {
    style: 'currency',
    currency: 'USD',
    maximumFractionDigits: 0,
  });
}

function formatPercent(value, digits = 1) {
  if (value === null || value === undefined) return 'N/A';
  return `${(Number(value) * 100).toFixed(digits)}%`;
}

function formatDate(value) {
  if (!value) return 'N/A';
  return new Date(value).toLocaleDateString();
}

function statusLabel(value) {
  return (value || 'unknown').replace(/_/g, ' ');
}

function getStatusClass(value) {
  return STATUS_CLASS[value] || 'pill';
}

function getApiError(error, fallback = 'Request failed.') {
  return error?.response?.data?.detail || error?.message || fallback;
}

function PageHeader({ title, subtitle, actions = null }) {
  return (
    <div className="page-header">
      <div>
        <h1>{title}</h1>
        {subtitle && <p>{subtitle}</p>}
      </div>
      {actions && <div className="page-actions">{actions}</div>}
    </div>
  );
}

function StateBlock({ kind = 'info', message }) {
  return <div className={`state-block state-${kind}`}>{message}</div>;
}

function Dashboard() {
  const [summary, setSummary] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const fetchSummary = useCallback(async () => {
    try {
      setError('');
      const response = await axios.get(`${API_URL}/api/v1/dashboard/portfolio-summary`);
      setSummary(response.data);
    } catch (err) {
      setError(getApiError(err, 'Unable to load portfolio summary.'));
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchSummary();
  }, [fetchSummary]);

  const tierData = useMemo(
    () =>
      Object.entries(summary?.loans_by_tier || {}).map(([tier, count]) => ({
        name: `Tier ${tier}`,
        value: count,
      })),
    [summary]
  );

  const statusData = useMemo(
    () =>
      Object.entries(summary?.loans_by_status || {}).map(([status, count]) => ({
        name: statusLabel(status),
        count,
      })),
    [summary]
  );

  if (loading) return <StateBlock message="Loading dashboard..." />;
  if (error) return <StateBlock kind="error" message={error} />;

  const colors = ['#0f6bd8', '#0c8b73', '#d97706', '#7c3aed', '#dc2626'];

  return (
    <div className="page-shell">
      <PageHeader
        title="Portfolio Dashboard"
        subtitle="Exposure, utilization, and collateral risk metrics across the current book."
      />

      <section className="kpi-grid">
        <article className="kpi-card">
          <span>Total Exposure</span>
          <strong>{formatCurrency(summary.total_exposure)}</strong>
        </article>
        <article className="kpi-card">
          <span>Active Loans</span>
          <strong>{summary.active_loans}</strong>
        </article>
        <article className="kpi-card">
          <span>Average LTV</span>
          <strong>{formatPercent(summary.average_ltv)}</strong>
        </article>
        <article className="kpi-card kpi-danger">
          <span>Active Margin Calls</span>
          <strong>{summary.margin_calls_active}</strong>
        </article>
      </section>

      <section className="panel-grid">
        <article className="panel">
          <h3>Loans by Tier</h3>
          <div className="chart-wrap">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie data={tierData} dataKey="value" outerRadius={95} label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}>
                  {tierData.map((_, index) => (
                    <Cell key={index} fill={colors[index % colors.length]} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </article>

        <article className="panel">
          <h3>Loans by Status</h3>
          <div className="chart-wrap">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={statusData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="name" tick={{ fontSize: 11 }} />
                <YAxis />
                <Tooltip />
                <Bar dataKey="count" fill="#0f6bd8" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </article>
      </section>
    </div>
  );
}

function LoansList() {
  const [loans, setLoans] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [statusFilter, setStatusFilter] = useState('');

  const fetchLoans = useCallback(async () => {
    try {
      setError('');
      const params = statusFilter ? { status: statusFilter } : {};
      const response = await axios.get(`${API_URL}/api/v1/loans`, { params });
      setLoans(response.data);
    } catch (err) {
      setError(getApiError(err, 'Unable to load loans.'));
    } finally {
      setLoading(false);
    }
  }, [statusFilter]);

  useEffect(() => {
    fetchLoans();
  }, [fetchLoans]);

  return (
    <div className="page-shell">
      <PageHeader
        title="Loans"
        subtitle="Track underwriting, approval, and funding status across applications."
        actions={
          <select className="field-control" value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)}>
            <option value="">All statuses</option>
            <option value="submitted">Submitted</option>
            <option value="under_review">Under Review</option>
            <option value="approved">Approved</option>
            <option value="funded">Funded</option>
            <option value="active">Active</option>
            <option value="margin_call">Margin Call</option>
          </select>
        }
      />

      {loading && <StateBlock message="Loading loans..." />}
      {error && <StateBlock kind="error" message={error} />}

      {!loading && !error && (
        <div className="panel table-panel">
          <div className="table-scroll">
            <table className="data-table">
              <thead>
                <tr>
                  <th>Reference</th>
                  <th>Borrower</th>
                  <th>Amount</th>
                  <th>Status</th>
                  <th>LTV</th>
                  <th>Created</th>
                  <th />
                </tr>
              </thead>
              <tbody>
                {loans.map((loan) => (
                  <tr key={loan.loan_id}>
                    <td>{loan.application_reference || loan.loan_id.slice(0, 8)}</td>
                    <td>{loan.borrower_id.slice(0, 8)}...</td>
                    <td>{formatCurrency(loan.amount_requested)}</td>
                    <td>
                      <span className={getStatusClass(loan.status)}>{statusLabel(loan.status)}</span>
                    </td>
                    <td>{formatPercent(loan.current_ltv)}</td>
                    <td>{formatDate(loan.created_at)}</td>
                    <td>
                      <NavLink className="table-link" to={`/loans/${loan.loan_id}`}>
                        View
                      </NavLink>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          {loans.length === 0 && <StateBlock message="No loans found for this filter." />}
        </div>
      )}
    </div>
  );
}

function LoanDetail() {
  const { loanId } = useParams();
  const [loan, setLoan] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [busyAction, setBusyAction] = useState('');
  const [flash, setFlash] = useState('');

  const fetchLoan = useCallback(async () => {
    try {
      setError('');
      const response = await axios.get(`${API_URL}/api/v1/loans/${loanId}`);
      setLoan(response.data);
    } catch (err) {
      setError(getApiError(err, 'Unable to load loan details.'));
    } finally {
      setLoading(false);
    }
  }, [loanId]);

  useEffect(() => {
    fetchLoan();
  }, [fetchLoan]);

  const runAction = async (action) => {
    try {
      setBusyAction(action);
      setFlash('');
      await axios.post(`${API_URL}/api/v1/loans/${loanId}/${action}`);
      setFlash(`${statusLabel(action)} completed successfully.`);
      await fetchLoan();
    } catch (err) {
      setError(getApiError(err, `${statusLabel(action)} failed.`));
    } finally {
      setBusyAction('');
    }
  };

  if (loading) return <StateBlock message="Loading loan details..." />;
  if (error && !loan) return <StateBlock kind="error" message={error} />;

  return (
    <div className="page-shell">
      <PageHeader
        title={`Loan ${loan?.application_reference || loanId.slice(0, 8)}`}
        subtitle="Application profile, borrower data, collateral, and operations actions."
        actions={
          <div className="button-row">
            {loan?.status === 'submitted' && (
              <button className="btn" disabled={busyAction === 'underwrite'} onClick={() => runAction('underwrite')}>
                {busyAction === 'underwrite' ? 'Processing...' : 'Run Underwriting'}
              </button>
            )}
            {loan?.status === 'approved' && (
              <button className="btn btn-success" disabled={busyAction === 'fund'} onClick={() => runAction('fund')}>
                {busyAction === 'fund' ? 'Funding...' : 'Fund Loan'}
              </button>
            )}
          </div>
        }
      />

      {error && <StateBlock kind="error" message={error} />}
      {flash && <StateBlock kind="success" message={flash} />}

      <section className="detail-grid">
        <article className="panel">
          <h3>Loan</h3>
          <dl className="details-list">
            <div><dt>Status</dt><dd><span className={getStatusClass(loan.status)}>{statusLabel(loan.status)}</span></dd></div>
            <div><dt>Amount Requested</dt><dd>{formatCurrency(loan.amount_requested)}</dd></div>
            <div><dt>Amount Approved</dt><dd>{formatCurrency(loan.amount_approved)}</dd></div>
            <div><dt>Interest Rate</dt><dd>{formatPercent(loan.interest_rate, 2)}</dd></div>
            <div><dt>Current LTV</dt><dd>{formatPercent(loan.current_ltv)}</dd></div>
            <div><dt>Created</dt><dd>{formatDate(loan.created_at)}</dd></div>
          </dl>
        </article>

        <article className="panel">
          <h3>Borrower</h3>
          {loan.borrower ? (
            <dl className="details-list">
              <div><dt>Name</dt><dd>{loan.borrower.legal_name}</dd></div>
              <div><dt>Email</dt><dd>{loan.borrower.email}</dd></div>
              <div><dt>Credit Score</dt><dd>{loan.borrower.credit_score || 'N/A'}</dd></div>
              <div><dt>Annual Income</dt><dd>{formatCurrency(loan.borrower.annual_income)}</dd></div>
              <div><dt>DTI</dt><dd>{formatPercent(loan.borrower.debt_to_income_ratio, 2)}</dd></div>
            </dl>
          ) : (
            <StateBlock message="No borrower data available." />
          )}
        </article>

        <article className="panel">
          <h3>Collateral</h3>
          {loan.vehicle ? (
            <dl className="details-list">
              <div><dt>Vehicle</dt><dd>{loan.vehicle.year} {loan.vehicle.make} {loan.vehicle.model}</dd></div>
              <div><dt>VIN</dt><dd>{loan.vehicle.vin}</dd></div>
              <div><dt>Tier</dt><dd>Tier {loan.vehicle.tier}</dd></div>
              <div><dt>Appraised Value</dt><dd>{formatCurrency(loan.vehicle.current_appraised_value)}</dd></div>
            </dl>
          ) : (
            <StateBlock message="No collateral linked." />
          )}
        </article>
      </section>

      {loan.compliance_checklist && (
        <section className="panel">
          <h3>Compliance Checklist</h3>
          <div className="check-grid">
            {Object.entries(loan.compliance_checklist)
              .filter(([key]) => !['checklist_id', 'loan_id', 'created_at', 'updated_at', 'notes'].includes(key))
              .map(([key, value]) => (
                <div key={key} className="check-item">
                  <span className={value ? 'dot dot-on' : 'dot'} />
                  <span>{statusLabel(key)}</span>
                </div>
              ))}
          </div>
        </section>
      )}
    </div>
  );
}

function NewApplication() {
  const [form, setForm] = useState({
    borrower_id: '',
    vin: '',
    amount_requested: '',
    term_months: '60',
    type: 'term_loan',
  });
  const [borrowers, setBorrowers] = useState([]);
  const [vehicles, setVehicles] = useState([]);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [formError, setFormError] = useState('');
  const [submitMessage, setSubmitMessage] = useState('');

  const fetchBorrowersAndVehicles = useCallback(async () => {
    try {
      setFormError('');
      const [borrowersRes, vehiclesRes] = await Promise.all([
        axios.get(`${API_URL}/api/v1/borrowers`),
        axios.get(`${API_URL}/api/v1/vehicles`),
      ]);
      setBorrowers(borrowersRes.data);
      setVehicles(vehiclesRes.data);
    } catch (err) {
      setFormError(getApiError(err, 'Unable to load borrowers and vehicles.'));
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchBorrowersAndVehicles();
  }, [fetchBorrowersAndVehicles]);

  const selectedBorrower = borrowers.find((b) => b.borrower_id === form.borrower_id);
  const filteredVehicles = form.borrower_id ? vehicles.filter((v) => v.owner_borrower_id === form.borrower_id) : [];
  const selectedVehicle = filteredVehicles.find((v) => v.vin === form.vin);

  const appraisal = Number(selectedVehicle?.current_appraised_value || 0);
  const tierLimit = selectedVehicle ? (TIER_LTV_LIMITS[selectedVehicle.tier] || 0.5) : 0;
  const maxEligible = appraisal * tierLimit;
  const requestedAmount = Number(form.amount_requested || 0);
  const estimatedLtv = appraisal > 0 && requestedAmount > 0 ? requestedAmount / appraisal : 0;

  const validateForm = () => {
    if (!form.borrower_id) return 'Select a borrower.';
    if (!form.vin) return 'Select a vehicle.';
    if (!selectedVehicle) return 'Selected vehicle is invalid.';
    if (selectedVehicle.owner_borrower_id !== form.borrower_id) return 'Borrower does not own selected vehicle.';

    const amount = Number(form.amount_requested);
    if (!Number.isFinite(amount) || amount < 1000) return 'Requested amount must be at least $1,000.';
    if (![36, 48, 60, 72, 84].includes(Number(form.term_months))) return 'Select a valid term.';

    return '';
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    setFormError('');
    setSubmitMessage('');

    const validation = validateForm();
    if (validation) {
      setFormError(validation);
      return;
    }

    setSubmitting(true);
    try {
      const response = await axios.post(`${API_URL}/api/v1/applications`, {
        ...form,
        amount_requested: Number(form.amount_requested),
        term_months: Number(form.term_months),
      });

      setSubmitMessage(`Application created. Loan ID: ${response.data.loan_id.slice(0, 8)}...`);
      setForm({ borrower_id: '', vin: '', amount_requested: '', term_months: '60', type: 'term_loan' });
    } catch (err) {
      setFormError(getApiError(err, 'Failed to submit application.'));
    } finally {
      setSubmitting(false);
    }
  };

  if (loading) return <StateBlock message="Loading application form..." />;

  return (
    <div className="page-shell">
      <PageHeader
        title="New Application"
        subtitle="Prepare a borrower-backed vehicle credit request with eligibility guidance."
      />

      {formError && <StateBlock kind="error" message={formError} />}
      {submitMessage && <StateBlock kind="success" message={submitMessage} />}

      <section className="application-layout">
        <form className="panel app-form" onSubmit={handleSubmit}>
          <h3>Application Inputs</h3>

          <div className="form-grid">
            <label>
              Borrower
              <select
                className="field-control"
                value={form.borrower_id}
                onChange={(e) => setForm({ ...form, borrower_id: e.target.value, vin: '' })}
                required
              >
                <option value="">Select borrower</option>
                {borrowers.map((b) => (
                  <option key={b.borrower_id} value={b.borrower_id}>{b.legal_name}</option>
                ))}
              </select>
            </label>

            <label>
              Vehicle
              <select
                className="field-control"
                value={form.vin}
                onChange={(e) => setForm({ ...form, vin: e.target.value })}
                disabled={!form.borrower_id}
                required
              >
                <option value="">{form.borrower_id ? 'Select owned vehicle' : 'Select borrower first'}</option>
                {filteredVehicles.map((v) => (
                  <option key={v.vin} value={v.vin}>
                    {v.year} {v.make} {v.model} ({v.vin})
                  </option>
                ))}
              </select>
            </label>

            <label>
              Loan Type
              <select
                className="field-control"
                value={form.type}
                onChange={(e) => setForm({ ...form, type: e.target.value })}
              >
                <option value="term_loan">Term Loan</option>
                <option value="line_of_credit">Line of Credit</option>
              </select>
            </label>

            <label>
              Term (months)
              <select
                className="field-control"
                value={form.term_months}
                onChange={(e) => setForm({ ...form, term_months: e.target.value })}
              >
                <option value="36">36</option>
                <option value="48">48</option>
                <option value="60">60</option>
                <option value="72">72</option>
                <option value="84">84</option>
              </select>
            </label>

            <label className="span-2">
              Amount Requested (USD)
              <input
                className="field-control"
                type="number"
                value={form.amount_requested}
                onChange={(e) => setForm({ ...form, amount_requested: e.target.value })}
                min="1000"
                step="1000"
                placeholder="50000"
                required
              />
            </label>
          </div>

          <button className="btn btn-primary" type="submit" disabled={submitting}>
            {submitting ? 'Submitting...' : 'Submit Application'}
          </button>
        </form>

        <aside className="panel app-summary">
          <h3>Eligibility Snapshot</h3>
          <dl className="details-list compact">
            <div><dt>Borrower</dt><dd>{selectedBorrower?.legal_name || 'Not selected'}</dd></div>
            <div><dt>Vehicle</dt><dd>{selectedVehicle ? `${selectedVehicle.year} ${selectedVehicle.make} ${selectedVehicle.model}` : 'Not selected'}</dd></div>
            <div><dt>Collateral Value</dt><dd>{formatCurrency(appraisal)}</dd></div>
            <div><dt>Tier / Max LTV</dt><dd>{selectedVehicle ? `Tier ${selectedVehicle.tier} / ${formatPercent(tierLimit, 0)}` : 'N/A'}</dd></div>
            <div><dt>Estimated LTV</dt><dd>{formatPercent(estimatedLtv)}</dd></div>
            <div><dt>Estimated Max Eligible</dt><dd>{formatCurrency(maxEligible)}</dd></div>
          </dl>
          {requestedAmount > 0 && maxEligible > 0 && requestedAmount > maxEligible && (
            <div className="warning-box">Requested amount exceeds tier-based estimate and may be declined by underwriting.</div>
          )}
        </aside>
      </section>
    </div>
  );
}

function MarginCalls() {
  const [calls, setCalls] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const fetchMarginCalls = useCallback(async () => {
    try {
      setError('');
      const response = await axios.get(`${API_URL}/api/v1/margin-calls`);
      setCalls(response.data);
    } catch (err) {
      setError(getApiError(err, 'Unable to load margin calls.'));
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchMarginCalls();
  }, [fetchMarginCalls]);

  return (
    <div className="page-shell">
      <PageHeader
        title="Margin Calls"
        subtitle="Track active collateral breaches, cure amounts, and deadlines."
      />

      {loading && <StateBlock message="Loading margin calls..." />}
      {error && <StateBlock kind="error" message={error} />}

      {!loading && !error && (
        <div className="panel table-panel">
          <div className="table-scroll">
            <table className="data-table">
              <thead>
                <tr>
                  <th>Loan</th>
                  <th>Triggered LTV</th>
                  <th>Cure Amount</th>
                  <th>Deadline</th>
                  <th>Days Remaining</th>
                  <th>Status</th>
                </tr>
              </thead>
              <tbody>
                {calls.map((call) => (
                  <tr key={call.margin_call_id}>
                    <td>{call.loan_id.slice(0, 8)}...</td>
                    <td>{formatPercent(call.triggered_ltv)}</td>
                    <td>{formatCurrency(call.cure_amount)}</td>
                    <td>{formatDate(call.cure_deadline)}</td>
                    <td>{call.days_remaining}</td>
                    <td><span className={getStatusClass(call.status)}>{statusLabel(call.status)}</span></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          {calls.length === 0 && <StateBlock message="No active margin calls." />}
        </div>
      )}
    </div>
  );
}

function App() {
  return (
    <Router>
      <div className="app-root">
        <header className="topbar">
          <div className="topbar-inner">
            <div className="brand">AVC Platform</div>
            <nav className="nav-links">
              <NavLink to="/" end className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}>Dashboard</NavLink>
              <NavLink to="/loans" className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}>Loans</NavLink>
              <NavLink to="/margin-calls" className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}>Margin Calls</NavLink>
              <NavLink to="/new-application" className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}>New Application</NavLink>
              <NavLink to="/about" className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}>About</NavLink>
            </nav>
          </div>
        </header>

        <main className="main-content">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/loans" element={<LoansList />} />
            <Route path="/loans/:loanId" element={<LoanDetail />} />
            <Route path="/margin-calls" element={<MarginCalls />} />
            <Route path="/new-application" element={<NewApplication />} />
            <Route path="/about" element={<About />} />
          </Routes>
        </main>
      </div>
    </Router>
  );
}

export default App;
