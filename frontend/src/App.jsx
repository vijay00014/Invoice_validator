import React, { useState, useEffect } from 'react';
import axios from 'axios';

const App = () => {
    const [token, setToken] = useState(localStorage.getItem('token'));
    const [invoices, setInvoices] = useState([]);
    const [view, setView] = useState('home');
    const [selectedInvoice, setSelectedInvoice] = useState(null);
    const [formData, setFormData] = useState({ email: '', password: '' });
    const [loading, setLoading] = useState(false);
    const [isUploading, setIsUploading] = useState(false);

    useEffect(() => {
        if (token) {
            fetchInvoices();
        }
    }, [token]);

    const fetchInvoices = async () => {
        if (!token) return;
        try {
            const res = await axios.get('/api/invoices/', {
                headers: { Authorization: `Bearer ${token}` }
            });
            setInvoices(res.data);
        } catch (err) {
            if (err.response?.status === 401) logout();
        }
    };

    const login = async (e) => {
        e.preventDefault();
        setLoading(true);
        try {
            const formDataBody = new FormData();
            formDataBody.append('username', formData.email);
            formDataBody.append('password', formData.password);
            const res = await axios.post('/api/token', formDataBody);
            localStorage.setItem('token', res.data.access_token);
            setToken(res.data.access_token);
            setView('dashboard');
        } catch (err) {
            alert("Invalid credentials. Please try again.");
        } finally {
            setLoading(false);
        }
    };

    const register = async (e) => {
        e.preventDefault();
        setLoading(true);
        try {
            await axios.post('/api/register', formData);
            alert("Account created! You can now login.");
            setView('login');
        } catch (err) {
            alert("Registration failed. Email might already exist.");
        } finally {
            setLoading(false);
        }
    };

    const logout = () => {
        localStorage.removeItem('token');
        setToken(null);
        setInvoices([]);
        setView('home');
    };

    const handleUpload = async (e) => {
        const file = e.target.files[0];
        if (!file) return;
        setIsUploading(true);
        const uploadFormData = new FormData();
        uploadFormData.append('file', file);

        const headers = {};
        if (token) {
            headers['Authorization'] = `Bearer ${token}`;
        }
        headers['Content-Type'] = 'multipart/form-data';

        try {
            const res = await axios.post('/api/upload-invoice/', uploadFormData, { headers });
            if (token) {
                fetchInvoices();
                setView('dashboard');
            } else {
                setSelectedInvoice(res.data);
                setView('detail');
            }
        } catch (err) {
            alert("Upload failed.");
        } finally {
            setIsUploading(false);
        }
    };

    const handleValidate = async (invoiceId, updatedData) => {
        if (!token) {
            alert("Verification saved locally (Guest Mode). To save history, please create an account.");
            setView('home');
            setSelectedInvoice(null);
            return;
        }
        setLoading(true);
        try {
            await axios.put(`/api/validate-invoice/${invoiceId}`, updatedData, {
                headers: { Authorization: `Bearer ${token}` }
            });
            await fetchInvoices();
            setView('dashboard');
            setSelectedInvoice(null);
        } catch (err) {
            alert("Validation failed.");
        } finally {
            setLoading(false);
        }
    };

    const renderHome = () => (
        <div className="fade-in">
            <nav className="nav-header">
                <div className="logo">YELLOW<span>INV</span></div>
                <div style={{ display: 'flex', gap: '20px' }}>
                    {token ? (
                        <button className="btn btn-primary" onClick={() => setView('dashboard')}>Go to Dashboard</button>
                    ) : (
                        <>
                            <button className="btn btn-outline" onClick={() => setView('login')}>Sign In</button>
                            <button className="btn btn-primary" onClick={() => setView('register')}>Create Account</button>
                        </>
                    )}
                </div>
            </nav>

            <main style={{ padding: '80px 40px', textAlign: 'center' }}>
                <h1 style={{ fontSize: '4rem', marginBottom: '24px', fontWeight: '800' }}>
                    Validate Invoices with <span style={{ color: 'var(--primary)' }}>ML Precision</span>
                </h1>
                <p style={{ fontSize: '1.25rem', color: 'var(--text-secondary)', maxWidth: '800px', margin: '0 auto 48px' }}>
                    The ultimate tool for ensuring financial data accuracy. Upload your invoice images and let our trained Machine Learning models detect errors, verify totals, and classify validity instantly.
                </p>

                <div style={{
                    background: 'var(--surface)',
                    padding: '60px',
                    borderRadius: 'var(--radius-lg)',
                    border: '1px solid var(--border)',
                    maxWidth: '700px',
                    margin: '0 auto',
                    boxShadow: '0 20px 40px rgba(0,0,0,0.4)'
                }}>
                    <h2 style={{ marginBottom: '16px' }}>Try the Public Validator</h2>
                    <p style={{ color: 'var(--text-muted)', marginBottom: '32px' }}>No account needed. Upload an invoice to see the OCR results and accuracy score right now.</p>

                    <input type="file" id="public-upload" hidden onChange={handleUpload} accept="image/*,.pdf,.csv" />
                    <label htmlFor="public-upload" className="btn btn-primary" style={{ padding: '16px 40px', fontSize: '1.1rem', cursor: 'pointer', display: 'inline-flex', gap: '12px' }}>
                        {isUploading ? 'Analyzing...' : '⚡ Upload & Direct Validate'}
                    </label>
                    <p style={{ marginTop: '20px', fontSize: '0.85rem', color: 'var(--text-muted)' }}>Supported formats: JPG, PNG, PDF, CSV</p>
                </div>

                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: '30px', marginTop: '100px', textAlign: 'left' }}>
                    <div className="card-feature">
                        <div style={{ fontSize: '2rem', marginBottom: '16px' }}>🔍</div>
                        <h3>Advanced OCR</h3>
                        <p style={{ color: 'var(--text-secondary)' }}>Extracts Invoice Numbers, Totals, and Line Items with high fidelity using computer vision.</p>
                    </div>
                    <div className="card-feature">
                        <div style={{ fontSize: '2rem', marginBottom: '16px' }}>🤖</div>
                        <h3>ML Validation</h3>
                        <p style={{ color: 'var(--text-secondary)' }}>Our Random Forest model detects calculation errors and missing fields automatically.</p>
                    </div>
                    <div className="card-feature">
                        <div style={{ fontSize: '2rem', marginBottom: '16px' }}>📊</div>
                        <h3>Visual Reports</h3>
                        <p style={{ color: 'var(--text-secondary)' }}>Get a detailed accuracy percentage and highlighted corrections in a clean premium dashboard.</p>
                    </div>
                </div>
            </main>
        </div>
    );

    const renderAuth = () => (
        <div className="auth-container">
            <div className="card-auth fade-in">
                <div style={{ textAlign: 'center', marginBottom: '32px' }}>
                    <div className="logo" style={{ marginBottom: '12px', fontSize: '2rem', cursor: 'pointer' }} onClick={() => setView('home')}>YELLOW<span>INV</span></div>
                    <p style={{ color: 'var(--text-secondary)' }}>
                        {view === 'login' ? 'Welcome back. Secure access to your data.' : 'Create your professional account.'}
                    </p>
                </div>
                <form onSubmit={view === 'login' ? login : register}>
                    <div className="input-group">
                        <label>Email Address</label>
                        <input
                            type="email"
                            placeholder="name@company.com"
                            onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                            required
                        />
                    </div>
                    <div className="input-group">
                        <label>Password</label>
                        <input
                            type="password"
                            placeholder="••••••••"
                            onChange={(e) => setFormData({ ...formData, password: e.target.value })}
                            required
                        />
                    </div>
                    <button className="btn btn-primary" style={{ width: '100%', marginTop: '8px' }} disabled={loading}>
                        {loading ? 'Processing...' : (view === 'login' ? 'Sign In' : 'Create Account')}
                    </button>
                </form>
                <p style={{ textAlign: 'center', marginTop: '24px', fontSize: '0.9rem', color: 'var(--text-muted)' }}>
                    {view === 'login' ? "Don't have an account?" : "Already have an account?"}{' '}
                    <span
                        style={{ color: 'var(--primary)', cursor: 'pointer', fontWeight: '600' }}
                        onClick={() => setView(view === 'login' ? 'register' : 'login')}
                    >
                        {view === 'login' ? 'Register now' : 'Sign in'}
                    </span>
                </p>
                <div style={{ textAlign: 'center', marginTop: '16px' }}>
                    <span style={{ fontSize: '0.85rem', color: 'var(--primary)', cursor: 'pointer' }} onClick={() => setView('home')}>← Back to Home</span>
                </div>
            </div>
        </div>
    );

    const renderDashboard = () => (
        <div className="fade-in">
            <nav className="nav-header">
                <div className="logo" onClick={() => setView('home')} style={{ cursor: 'pointer' }}>YELLOW<span>INV</span></div>
                <div style={{ display: 'flex', gap: '16px', alignItems: 'center' }}>
                    <span style={{ color: 'var(--text-secondary)', fontSize: '0.9rem' }}>{token ? 'Logged In' : 'Guest'}</span>
                    <button className="btn btn-outline" onClick={logout} style={{ padding: '8px 16px', fontSize: '0.85rem' }}>Logout</button>
                </div>
            </nav>

            <main style={{ padding: '40px' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-end', marginBottom: '40px' }}>
                    <div>
                        <h1 style={{ fontSize: '2.5rem', marginBottom: '8px' }}>Dashboard</h1>
                        <p style={{ color: 'var(--text-secondary)' }}>Manage and validate your extracted invoice data.</p>
                    </div>
                    <div>
                        <input type="file" id="upload" hidden onChange={handleUpload} accept="image/*,.pdf,.csv" />
                        <label htmlFor="upload" className="btn btn-primary" style={{ gap: '8px', cursor: 'pointer' }}>
                            {isUploading ? 'Uploading...' : '+ Upload Invoice'}
                        </label>
                    </div>
                </div>

                {invoices.length === 0 ? (
                    <div style={{ textAlign: 'center', padding: '100px 0', background: 'var(--surface)', borderRadius: 'var(--radius-lg)', border: '1px dashed var(--border)' }}>
                        <p style={{ color: 'var(--text-muted)', fontSize: '1.1rem' }}>No history found. Start by uploading an invoice.</p>
                    </div>
                ) : (
                    <div className="invoice-grid">
                        {invoices.map(inv => (
                            <div key={inv.id} className="invoice-card" style={{ cursor: 'pointer' }} onClick={() => { setSelectedInvoice(inv); setView('detail'); }}>
                                <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '20px' }}>
                                    <span className={`status-badge ${inv.is_valid ? 'status-validated' : 'status-pending'}`} style={{ backgroundColor: inv.is_valid ? 'rgba(0, 230, 118, 0.1)' : 'rgba(255, 75, 75, 0.1)', color: inv.is_valid ? 'var(--success)' : 'var(--error)' }}>
                                        {inv.is_valid ? '✓ Valid' : '⚠ Invalid'}
                                    </span>
                                    <span style={{ color: 'var(--text-muted)', fontSize: '0.8rem' }}>
                                        {inv.accuracy_score?.toFixed(0)}% Accuracy
                                    </span>
                                </div>
                                <h3 style={{ marginBottom: '4px', color: 'white' }}>{inv.vendor_name || 'Unknown Vendor'}</h3>
                                <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem', marginBottom: '16px' }}>#{inv.invoice_number || 'N/A'}</p>
                                <div style={{ borderTop: '1px solid rgba(255,255,255,0.05)', paddingTop: '16px', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                                    <span style={{ fontSize: '1.25rem', fontWeight: '700', color: 'var(--primary)' }}>
                                        ${inv.total_amount?.toFixed(2) || '0.00'}
                                    </span>
                                    <span style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>{inv.is_validated ? 'Verified' : 'Review →'}</span>
                                </div>
                            </div>
                        ))}
                    </div>
                )}
            </main>
        </div>
    );

    const renderDetail = () => (
        <div className="fade-in">
            <nav className="nav-header">
                <div style={{ display: 'flex', alignItems: 'center', gap: '24px' }}>
                    <div className="logo" onClick={() => setView('home')} style={{ cursor: 'pointer' }}>YELLOW<span>INV</span></div>
                    <button onClick={() => setView(token ? 'dashboard' : 'home')} style={{ background: 'none', color: 'var(--text-secondary)', border: 'none', cursor: 'pointer' }}>
                        ← Back to {token ? 'Dashboard' : 'Home'}
                    </button>
                </div>
            </nav>

            <main style={{ padding: '40px' }}>
                <div className="detail-layout">
                    <div className="preview-container">
                        {selectedInvoice.file_path.toLowerCase().endsWith('.pdf') ? (
                            <iframe
                                src={`/api/uploads/${selectedInvoice.file_path.split(/[\\/]/).pop()}`}
                                style={{ width: '100%', height: '100%', border: 'none' }}
                                title="Invoice PDF"
                            />
                        ) : selectedInvoice.file_path.toLowerCase().endsWith('.csv') ? (
                            <div style={{ textAlign: 'center', color: 'var(--text-secondary)' }}>
                                <div style={{ fontSize: '4rem', marginBottom: '16px' }}>📄</div>
                                <p>CSV Data Analyzed</p>
                                <p style={{ fontSize: '0.8rem' }}>{selectedInvoice.filename}</p>
                            </div>
                        ) : (
                            <img
                                src={`/api/uploads/${selectedInvoice.file_path.split(/[\\/]/).pop()}`}
                                alt="Invoice Preview"
                                style={{ maxWidth: '90%', maxHeight: '90%', objectFit: 'contain', borderRadius: '4px' }}
                                onError={(e) => { e.target.src = 'https://via.placeholder.com/600x800?text=Analysis+Complete'; }}
                            />
                        )}
                    </div>

                    <div className="data-form">
                        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '8px' }}>
                            <h2>Accuracy Validation</h2>
                            <div style={{
                                padding: '8px 16px',
                                borderRadius: 'var(--radius-sm)',
                                background: selectedInvoice.is_valid ? 'rgba(0, 230, 118, 0.1)' : 'rgba(255, 75, 75, 0.1)',
                                color: selectedInvoice.is_valid ? 'var(--success)' : 'var(--error)',
                                fontWeight: 'bold'
                            }}>
                                ML Status: {selectedInvoice.is_valid ? 'VALID' : 'INVALID'} ({selectedInvoice.accuracy_score?.toFixed(0)}%)
                            </div>
                        </div>
                        {!token && (
                            <div style={{ padding: '10px', background: 'rgba(255,215,0,0.1)', border: '1px solid var(--primary)', borderRadius: '4px', marginBottom: '20px', color: 'var(--primary)', fontSize: '0.9rem' }}>
                                Guest Mode: Your result is shown below. Create an account to save a persistent history.
                            </div>
                        )}
                        <p style={{ color: 'var(--text-secondary)', marginBottom: '24px' }}>{selectedInvoice.validation_notes}</p>

                        <div className="input-group">
                            <label>Vendor Name</label>
                            <input id="edit-vendor" defaultValue={selectedInvoice.vendor_name} />
                        </div>

                        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '20px' }}>
                            <div className="input-group">
                                <label>Invoice Number</label>
                                <input id="edit-inv-no" defaultValue={selectedInvoice.invoice_number} />
                            </div>
                            <div className="input-group">
                                <label>Date</label>
                                <input id="edit-date" defaultValue={selectedInvoice.date} />
                            </div>
                        </div>

                        <h3 style={{ margin: '24px 0 16px', color: 'white' }}>Line Items</h3>
                        <div style={{ background: 'rgba(255,255,255,0.03)', borderRadius: 'var(--radius-md)', padding: '12px' }}>
                            <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.9rem' }}>
                                <thead>
                                    <tr style={{ color: 'var(--text-muted)', borderBottom: '1px solid rgba(255,255,255,0.05)' }}>
                                        <th style={{ textAlign: 'left', padding: '12px' }}>Description</th>
                                        <th style={{ textAlign: 'center', padding: '12px' }}>Qty</th>
                                        <th style={{ textAlign: 'right', padding: '12px' }}>Price</th>
                                        <th style={{ textAlign: 'right', padding: '12px' }}>Total</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {selectedInvoice.line_items?.map((item, idx) => (
                                        <tr key={idx} style={{ borderBottom: '1px solid rgba(255,255,255,0.02)' }}>
                                            <td style={{ padding: '12px' }}>{item.description}</td>
                                            <td style={{ textAlign: 'center', padding: '12px' }}>{item.quantity}</td>
                                            <td style={{ textAlign: 'right', padding: '12px' }}>${item.unit_price.toFixed(2)}</td>
                                            <td style={{ textAlign: 'right', padding: '12px', fontWeight: 'bold' }}>${item.total.toFixed(2)}</td>
                                        </tr>
                                    ))}
                                </tbody>
                            </table>
                        </div>

                        <div className="input-group" style={{ marginTop: '24px' }}>
                            <label>Grand Total Amount ($)</label>
                            <input type="number" step="0.01" id="edit-amount" defaultValue={selectedInvoice.total_amount} />
                        </div>

                        <div style={{ marginTop: '32px', padding: '20px', background: 'rgba(255,215,0,0.05)', borderRadius: 'var(--radius-md)', border: '1px solid var(--border)' }}>
                            <button
                                className="btn btn-primary"
                                style={{ width: '100%' }}
                                onClick={() => handleValidate(selectedInvoice.id, {
                                    invoice_number: document.getElementById('edit-inv-no').value,
                                    vendor_name: document.getElementById('edit-vendor').value,
                                    date: document.getElementById('edit-date').value,
                                    total_amount: parseFloat(document.getElementById('edit-amount').value)
                                })}
                            >
                                {loading ? 'Processing...' : (token ? 'Confirm & Save' : 'Verify Result')}
                            </button>
                        </div>
                    </div>
                </div>
            </main>
        </div>
    );

    return (
        <div className="app-root">
            {view === 'home' ? renderHome() :
                (view === 'login' || view === 'register' ? renderAuth() :
                    (view === 'dashboard' ? renderDashboard() : renderDetail()))}
        </div>
    );
};

export default App;
