import React, { useState, useEffect, useRef } from 'react';
import { 
  Search, Shield, Zap, Image as ImageIcon, Scale, Plus, 
  Trash2, LogOut, CheckCircle2, AlertCircle, HelpCircle, 
  ChevronDown, FileText, RefreshCw, Paperclip, Send, X,
  User as UserIcon, LogIn, History, Info, LayoutGrid, Globe, AlertTriangle, 
  Tag, Clock, ArrowRight, ExternalLink
} from 'lucide-react';
import { API } from './services/api';
import './App.css';

// --- Components ---

const Stepper = ({ currentStep, status }) => {
  const steps = [
    { id: 1, label: 'Claims' },
    { id: 2, label: 'Search' },
    { id: 3, label: 'Verify' },
    { id: 4, label: 'Final' }
  ];

  return (
    <div className="stepper" style={{ display: 'flex', gap: '32px', marginBottom: '48px', justifyContent: 'center', animation: 'fadeIn 0.5s' }}>
      {steps.map((s) => {
        const isDone = s.id < currentStep || (currentStep === 4 && s.id === 4);
        const isRunning = s.id === currentStep;
        return (
          <div key={s.id} style={{ display: 'flex', alignItems: 'center', gap: '12px', color: isDone ? 'var(--green)' : isRunning ? 'var(--accent)' : 'var(--text3)', transition: '0.4s ease' }}>
            <div style={{ 
              width: 32, height: 32, borderRadius: '10px', border: '2px solid', 
              display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 13, fontWeight: 800,
              borderColor: isDone ? 'var(--green)' : isRunning ? 'var(--accent)' : 'var(--border3)',
              background: isRunning ? 'var(--accent-glow)' : 'transparent',
              boxShadow: isRunning ? '0 0 15px var(--accent-glow)' : 'none',
              transform: isRunning ? 'scale(1.1)' : 'scale(1)'
            }}>
              {isDone ? '✓' : s.id}
            </div>
            <span style={{ fontSize: '0.9rem', fontWeight: 600, letterSpacing: '0.01em' }}>{s.label}</span>
          </div>
        );
      })}
    </div>
  );
};

const ClaimCard = ({ claim }) => {
  const [isOpen, setIsOpen] = useState(false);
  const verdict = (claim.verdict || 'unverifiable').toLowerCase();
  
  const getVerdictStyle = (v) => {
    switch(v) {
      case 'true': return { color: 'var(--green)', bg: 'rgba(16, 163, 127, 0.1)', icon: <CheckCircle2 size={14} /> };
      case 'false': return { color: 'var(--red)', bg: 'rgba(239, 68, 68, 0.1)', icon: <AlertCircle size={14} /> };
      case 'partially_true': return { color: 'var(--yellow)', bg: 'rgba(245, 158, 11, 0.1)', icon: <AlertTriangle size={14} /> };
      default: return { color: 'var(--text3)', bg: 'var(--surf2)', icon: <HelpCircle size={14} /> };
    }
  };

  const style = getVerdictStyle(verdict);

  return (
    <div className="claim-card" onClick={() => setIsOpen(!isOpen)} style={{ borderLeft: `4px solid ${style.color}`, cursor: 'pointer', transition: '0.2s' }}>
       <div style={{ display: 'flex', alignItems: 'flex-start', gap: 16 }}>
          <div style={{ flex: 1 }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 8 }}>
               <span style={{ fontSize: '0.65rem', fontWeight: 800, padding: '3px 8px', borderRadius: 4, background: 'var(--surf2)', color: 'var(--text3)', textTransform: 'uppercase', letterSpacing: '0.05em', display: 'flex', alignItems: 'center', gap: 4 }}>
                 <Tag size={10} /> {claim.category || 'general'}
               </span>
            </div>
            <div style={{ fontSize: '1.1rem', fontWeight: 600, marginBottom: 12, color: 'var(--text)', lineHeight: 1.4 }}>{claim.text}</div>
            <div style={{ display: 'flex', gap: 12, alignItems: 'center' }}>
              <span style={{ fontSize: '0.7rem', fontWeight: 800, padding: '2px 10px', borderRadius: 6, background: style.bg, color: style.color, textTransform: 'uppercase', letterSpacing: '0.08em', display: 'flex', alignItems: 'center', gap: 6 }}>
                {style.icon} {verdict.replace('_', ' ')}
              </span>
              <span style={{ fontSize: '0.8rem', color: 'var(--text3)', fontWeight: 500 }}>{claim.confidence ?? 0}% Confidence</span>
            </div>
          </div>
          <ChevronDown size={20} style={{ transform: isOpen ? 'rotate(180deg)' : 'none', transition: '0.3s', color: 'var(--text3)', marginTop: 4 }} />
       </div>
       
       {isOpen && (
         <div style={{ marginTop: 20, paddingTop: 20, borderTop: '1px solid var(--border)', animation: 'slideUp 0.3s ease' }}>
           <div style={{ color: 'var(--text2)', fontSize: '0.95rem', lineHeight: 1.7, marginBottom: 20 }}>{claim.reasoning || 'No detailed reasoning available.'}</div>
           
           {verdict !== 'true' && claim.correct_answer && (
             <div style={{ background: 'rgba(16, 163, 127, 0.05)', border: '1px solid rgba(16, 163, 127, 0.2)', padding: '16px', marginBottom: 24, borderRadius: '12px' }}>
               <div style={{ display: 'flex', alignItems: 'center', gap: 8, color: 'var(--green)', fontSize: '0.75rem', fontWeight: 800, textTransform: 'uppercase', marginBottom: 8, letterSpacing: '0.05em' }}>
                  <Shield size={14} /> Fact Check Correction
               </div>
               <div style={{ color: 'var(--text)', fontSize: '1rem', fontWeight: 600, lineHeight: 1.5 }}>{claim.correct_answer}</div>
             </div>
           )}

           <div style={{ fontSize: '0.7rem', fontWeight: 800, color: 'var(--text3)', textTransform: 'uppercase', marginBottom: 12, letterSpacing: '0.1em' }}>Supporting Evidence ({claim.sources?.length || 0})</div>
           <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
             {claim.sources?.length > 0 ? claim.sources.map((s, i) => (
               <a key={i} href={s.url} target="_blank" rel="noreferrer" style={{ textDecoration: 'none', color: 'var(--text2)', fontSize: '0.85rem', display: 'flex', alignItems: 'center', gap: 10, padding: '10px 14px', background: 'var(--surf2)', borderRadius: 10, border: '1px solid transparent', transition: '0.2s' }} onMouseEnter={e => { e.currentTarget.style.borderColor = 'var(--border2)'; e.currentTarget.style.color = 'var(--text)'; }} onMouseLeave={e => { e.currentTarget.style.borderColor = 'transparent'; e.currentTarget.style.color = 'var(--text2)'; }}>
                  <Globe size={14} style={{ color: 'var(--accent2)', flexShrink: 0 }} /> 
                  <span style={{ flex: 1, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>{s.title}</span>
                  <ExternalLink size={12} style={{ color: 'var(--text3)' }} />
               </a>
             )) : <div style={{ color: 'var(--text3)', fontSize: '0.85rem' }}>No direct evidence retrieved.</div>}
           </div>
         </div>
       )}
    </div>
  );
};

// --- Main App ---

export default function App() {
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [authMode, setAuthMode] = useState('login');
  const [user, setUser] = useState(null);
  const [mode, setMode] = useState('factcheck');
  const [input, setInput] = useState('');
  const [isProcessing, setIsProcessing] = useState(false);
  const [currentStep, setCurrentStep] = useState(0);
  const [statusMsg, setStatusMsg] = useState('');
  const [results, setResults] = useState(null);
  const [history, setHistory] = useState([]);
  const [attachedFile, setAttachedFile] = useState(null);
  const [filePreview, setFilePreview] = useState(null);

  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [fullName, setFullName] = useState('');
  const [error, setError] = useState('');

  const textAreaRef = useRef(null);

  useEffect(() => {
    const savedUser = localStorage.getItem('veritai_user');
    if (savedUser) {
      const u = JSON.parse(savedUser);
      setUser(u);
      setIsLoggedIn(true);
      fetchHistory(u.id);
    }
  }, []);

  const fetchHistory = async (userId) => {
    try {
      const h = await API.getHistory(userId);
      setHistory(h || []);
    } catch (e) { console.error("History fetch failed:", e); }
  };

  const handleAuth = async (e) => {
    e.preventDefault();
    setError('');
    try {
      let res;
      if (authMode === 'login') res = await API.login(email, password);
      else res = await API.register(email, password, fullName);
      setUser(res);
      setIsLoggedIn(true);
      localStorage.setItem('veritai_user', JSON.stringify(res));
      fetchHistory(res.id);
    } catch (err) { setError(err.message); }
  };

  const logout = () => {
    setIsLoggedIn(false);
    setUser(null);
    setHistory([]);
    localStorage.removeItem('veritai_user');
  };

  const handleSend = async (e) => {
    if (e) e.preventDefault();
    if (isProcessing) return;
    
    if (!input.trim() && !attachedFile) return;
    
    setIsProcessing(true);
    setResults(null);
    setCurrentStep(1);
    
    // Check if input is a URL
    const isUrlInput = /^https?:\/\//.test(input.trim());
    setStatusMsg(isUrlInput ? "🔍 Checking site safety..." : "Analyzing text...");
    setError('');
    
    try {
      const onResult = async (res) => {
        setResults(res);
        setIsProcessing(false);
        setCurrentStep(4);
        try {
          await API.saveHistory(user.id, { mode, query: input || attachedFile?.name || "Deepfake Analysis", results: res });
          fetchHistory(user.id);
        } catch (e) { console.error("History save failed:", e); }
      };

      if (mode === 'factcheck') {
        await API.verifyText(input, {
          onStep: (d) => { setCurrentStep(d.step); setStatusMsg(d.msg); },
          onProgress: (d) => setStatusMsg(d.msg),
          onResult,
          onError: (err) => { setError(err); setIsProcessing(false); }
        });
      } else if (mode === 'aidetect') {
        const res = await API.detectAI(input);
        onResult(res);
      } else if (mode === 'deepfake') {
        if (!attachedFile) throw new Error("Please upload an image first");
        const res = await API.detectDeepfake(attachedFile);
        onResult(res);
      } else if (mode === 'compare') {
        // Support both \n\n and ---VS--- as separators
const separator = input.includes('---VS---') ? '---VS---' : '\n\n';
const parts = input.split(separator);
if (parts.length < 2 || !parts[1].trim()) {
  throw new Error("Please separate the two articles with a blank line or ---VS---");
}
console.log("[DEBUG compare sending]:", { 
  text1: parts[0].trim().slice(0, 50), 
  text2: parts[1].trim().slice(0, 50) 
});
const res = await API.compareArticles(parts[0].trim(), parts[1].trim());
        console.log("[DEBUG compare result in state]:", res);
        onResult(res);
      }
    } catch (e) { 
      setError(e.message); 
      setIsProcessing(false); 
    }
  };

  const deleteHist = async (e, id) => {
    e.stopPropagation();
    try {
       await API.deleteHistory(id);
       setHistory(history.filter(h => h.id !== id));
    } catch (err) { console.error("Deleted failed", err); }
  };

  if (!isLoggedIn) {
     return (
       <div className="auth-overlay">
         <form className="auth-card" onSubmit={handleAuth}>
           <div style={{ textAlign: 'center', marginBottom: 32 }}>
             <div style={{ width: 64, height: 64, background: 'var(--accent)', borderRadius: 18, display: 'inline-flex', alignItems: 'center', justifyContent: 'center', marginBottom: 24, boxShadow: '0 12px 32px var(--accent-glow)', animation: 'pulse-glow 3s infinite' }}>
               <Shield size={32} color="white" />
             </div>
             <h1 className="auth-title" style={{ fontSize: '2rem' }}>{authMode === 'login' ? 'Welcome Back' : 'Create Account'}</h1>
             <p className="auth-sub">Enter your credentials to access VeritAI</p>
           </div>
           {error && <div style={{ color: 'var(--red)', fontSize: '0.85rem', marginBottom: 20, textAlign: 'center', padding: '12px', background: 'rgba(239, 68, 68, 0.1)', borderRadius: 10, border: '1px solid rgba(239,68,68,0.2)' }}>{error}</div>}
           {authMode === 'register' && (
             <input className="auth-input" placeholder="Full Name" value={fullName} onChange={e => setFullName(e.target.value)} required />
           )}
           <input className="auth-input" type="email" placeholder="Email Address" value={email} onChange={e => setEmail(e.target.value)} required />
           <input className="auth-input" type="password" placeholder="Password" value={password} onChange={e => setPassword(e.target.value)} required />
           <button className="auth-btn" type="submit" style={{ height: 50, fontSize: '1rem', marginTop: 8 }}>{authMode === 'login' ? 'Sign In' : 'Sign Up'}</button>
           <div style={{ marginTop: 32, textAlign: 'center', fontSize: '0.9rem', color: 'var(--text3)' }}>
             {authMode === 'login' ? "Don't have an account? " : "Already have an account? "}
             <span style={{ color: 'var(--accent)', cursor: 'pointer', fontWeight: 700 }} onClick={() => setAuthMode(authMode === 'login' ? 'register' : 'login')}>
               {authMode === 'login' ? 'Sign Up' : 'Sign In'}
             </span>
           </div>
         </form>
       </div>
     );
  }

  return (
    <div style={{ display: 'flex', height: '100vh', background: 'var(--bg)', color: 'var(--text)' }}>
      {/* Sidebar */}
      <nav className="sidebar">
        <div style={{ padding: '8px 0 16px' }}>
          <button className="new-btn" onClick={() => { setResults(null); setInput(''); setAttachedFile(null); setFilePreview(null); setError(''); setCurrentStep(0); }}>
            <Plus size={18} /> New Analysis
          </button>
        </div>

        <div className="sb-section">
          <div className="sb-label">Analysis Modes</div>
          <div className={`mode-btn ${mode === 'factcheck' ? 'active' : ''}`} onClick={() => setMode('factcheck')}>
            <Search size={18} /> <span>Fact Check</span>
          </div>
          <div className={`mode-btn ${mode === 'aidetect' ? 'active' : ''}`} onClick={() => setMode('aidetect')}>
            <Zap size={18} /> <span>AI Detection</span>
          </div>
          <div className={`mode-btn ${mode === 'deepfake' ? 'active' : ''}`} onClick={() => setMode('deepfake')}>
            <ImageIcon size={18} /> <span>Deepfake Analysis</span>
          </div>
          <div className={`mode-btn ${mode === 'compare' ? 'active' : ''}`} onClick={() => setMode('compare')}>
            <Scale size={18} /> <span>Source Comparison</span>
          </div>

          <div className="sb-label" style={{ marginTop: 32 }}>History</div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: 2 }}>
            {history.length > 0 ? history.map(item => (
              <div key={item.id} className="mode-btn" style={{ justifyContent: 'space-between', padding: '8px 12px' }} onClick={() => { setResults(JSON.parse(item.results)); setMode(item.mode); setInput(item.query); setError(''); setCurrentStep(4); }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: 12, overflow: 'hidden' }}>
                  <History size={16} style={{ flexShrink: 0, color: 'var(--text3)' }} />
                  <span style={{ overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap', fontSize: '0.8rem', color: 'var(--text2)' }}>{item.query}</span>
                </div>
                <button className="delete-btn" onClick={(e) => deleteHist(e, item.id)} style={{ background: 'transparent', border: 'none', color: 'var(--text3)', display: 'flex', cursor: 'pointer', padding: 4 }}>
                   <Trash2 size={13} />
                </button>
              </div>
            )) : <div style={{ padding: '12px', fontSize: '0.75rem', color: 'var(--text3)', fontStyle: 'italic' }}>No history yet</div>}
          </div>
        </div>

        <div style={{ padding: '16px 0 8px', borderTop: '1px solid var(--border)' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '12px', padding: '12px' }}>
            <div style={{ width: 36, height: 36, borderRadius: '12px', background: 'var(--surf3)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 14, fontWeight: 800, color: 'var(--accent2)', border: '1px solid var(--border2)' }}>
              {user?.full_name?.charAt(0) || 'U'}
            </div>
            <div style={{ flex: 1, overflow: 'hidden' }}>
              <div style={{ fontSize: '0.85rem', fontWeight: 700, color: 'var(--text)', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>{user?.full_name}</div>
              <div style={{ fontSize: '0.7rem', color: 'var(--text3)', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>Pro Member</div>
            </div>
            <button onClick={logout} style={{ background: 'transparent', border: 'none', color: 'var(--text3)', cursor: 'pointer', hover: { color: 'var(--red)' } }}>
               <LogOut size={16} />
            </button>
          </div>
        </div>
      </nav>

      <main className="main">
        <div className="scroll-area">
          {error && (
             <div style={{ width: '100%', maxWidth: '800px', marginBottom: 24, padding: '16px 20px', background: 'rgba(239,68,68,0.1)', border: '1px solid rgba(239,68,68,0.2)', borderRadius: '14px', display: 'flex', gap: 14, alignItems: 'center', color: 'var(--red)', animation: 'shake 0.5s ease-in-out' }}>
                <AlertTriangle size={20} />
                <div style={{ fontSize: '0.95rem', fontWeight: 600 }}>{error}</div>
             </div>
          )}

          {!results && !isProcessing && (
            <div className="empty" style={{ opacity: 0.9 }}>
              <h2 className="empty-title" style={{ fontSize: '2.8rem', letterSpacing: '-0.02em', marginBottom: 16 }}>
                {mode === 'factcheck' ? 'What should we verify?' : 
                 mode === 'aidetect' ? 'Is this AI written?' : 
                 mode === 'deepfake' ? 'Authenticity Check' : 
                 'Cross-Reference Sources'}
              </h2>
              <p className="empty-sub" style={{ fontSize: '1.2rem', marginBottom: 48 }}>VeritAI uses localized Llama models to fact-check the web in real-time.</p>
              
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(260px, 1fr))', gap: 16, width: '100%', maxWidth: '900px' }}>
                 {[
                   { icon: <Search size={20} />, label: 'Factual Accuracy', desc: 'Is it true that the Eiffel Tower grows in summer?', query: 'Does the Eiffel Tower grow in the summer?' },
                   { icon: <Zap size={20} />, label: 'AI Detection', desc: 'Check if this news snippet was written by ChatGPT.', query: 'Analyze if this text is AI: [Paste text here]' },
                   { icon: <ImageIcon size={20} />, label: 'Deepfake Forensics', desc: 'Verify if a profile picture is AI-generated.', query: '[Upload Image Below]' },
                   { icon: <Scale size={20} />, label: 'Source Bias', desc: 'Find contradictions between two coverage reports.', query: 'Compare these two articles: [Article 1] [Article 2]' }
                 ].map((t, i) => (
                   <div key={i} onClick={() => { setInput(t.query); setError(''); }} style={{ padding: '24px', background: 'var(--surf)', border: '1px solid var(--border)', borderRadius: '20px', cursor: 'pointer', transition: '0.3s cubic-bezier(0.4, 0, 0.2, 1)', display: 'flex', flexDirection: 'column', gap: 14, textAlign: 'left' }} className="demo-card">
                      <div style={{ width: 44, height: 44, borderRadius: 12, background: 'var(--surf2)', display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'var(--accent2)' }}>{t.icon}</div>
                      <div>
                        <div style={{ fontWeight: 700, fontSize: '1rem', marginBottom: 6 }}>{t.label}</div>
                        <div style={{ fontSize: '0.85rem', color: 'var(--text3)', lineHeight: 1.5 }}>{t.desc}</div>
                      </div>
                   </div>
                 ))}
              </div>
            </div>
          )}

          {isProcessing && (
            <div className="result-container" style={{ textAlign: 'center', marginTop: '12vh' }}>
              <Stepper currentStep={currentStep} status="running" />
              <div style={{ background: 'var(--surf)', padding: '32px', borderRadius: '24px', border: '1px solid var(--border)', display: 'inline-block', minWidth: 400 }}>
                <RefreshCw size={32} className="spin" style={{ color: 'var(--accent)', marginBottom: 20 }} />
                <div style={{ color: 'var(--text)', fontSize: '1.2rem', fontWeight: 700, marginBottom: 8 }}>{statusMsg}</div>
                <div style={{ color: 'var(--text3)', fontSize: '0.9rem' }}>VeritAI is cross-referencing sources...</div>
              </div>
            </div>
          )}

          {results && (
            <div className="result-container">
              <div style={{ marginBottom: 40, display: 'flex', alignItems: 'center', gap: 12, color: 'var(--text3)', fontSize: '0.85rem', fontWeight: 700, textTransform: 'uppercase', letterSpacing: '0.05em' }}>
                 <CheckCircle2 size={16} color="var(--green)" /> Analysis Completed
              </div>
              
              {results.url_safety && (
                <div style={{
                  marginBottom: 24, padding: '16px 20px', borderRadius: 14,
                  background: results.url_safety.risk_level === 'safe' 
                    ? 'rgba(16,163,127,0.08)' : 'rgba(239,68,68,0.08)',
                  border: `1px solid ${results.url_safety.risk_level === 'safe' 
                    ? 'rgba(16,163,127,0.2)' : 'rgba(239,68,68,0.2)'}`,
                  display: 'flex', gap: 14, alignItems: 'flex-start'
                }}>
                  <div style={{ fontSize: 22 }}>
                    {results.url_safety.risk_level === 'safe' ? '🛡️' : '⚠️'}
                  </div>
                  <div>
                    <div style={{ 
                      fontWeight: 700, fontSize: '0.95rem', marginBottom: 4,
                      color: results.url_safety.risk_level === 'safe' 
                        ? 'var(--green)' : 'var(--red)'
                    }}>
                      Site Safety: {results.url_safety.risk_level.toUpperCase()} — {results.url_safety.domain}
                      {results.url_safety.message && ` · ${results.url_safety.message}`}
                    </div>
                    {results.url_safety.risk_reasons?.length > 0 && (
                      <ul style={{ margin: 0, paddingLeft: 20, fontSize: '0.85rem', 
                                   color: 'var(--text2)', lineHeight: 1.7 }}>
                        {results.url_safety.risk_reasons.map((r, i) => 
                          <li key={i}>{r}</li>
                        )}
                      </ul>
                    )}
                  </div>
                </div>
              )}
              
              {mode === 'factcheck' && (
                <>
                  <div style={{ background: 'var(--surf)', padding: 32, borderRadius: 24, border: '1px solid var(--border)', marginBottom: 40, boxShadow: '0 20px 40px rgba(0,0,0,0.2)' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: 32 }}>
                      <div>
                        <div style={{ fontSize: '0.75rem', color: 'var(--text3)', textTransform: 'uppercase', fontWeight: 800, letterSpacing: '0.1em', marginBottom: 8 }}>Unified Trust Score</div>
                        <div style={{ fontSize: '3.5rem', fontWeight: 900, color: (results.summary?.trust_score ?? 0) > 75 ? 'var(--green)' : (results.summary?.trust_score ?? 0) > 40 ? 'var(--yellow)' : 'var(--red)', display: 'flex', alignItems: 'baseline', gap: 4 }}>
                          {results.summary?.trust_score ?? 0}<span style={{ fontSize: '1.5rem', fontWeight: 700, color: 'var(--text3)' }}>%</span>
                        </div>
                      </div>
                      <div style={{ textAlign: 'right' }}>
                        <div style={{ fontSize: '0.75rem', color: 'var(--text3)', textTransform: 'uppercase', fontWeight: 800, letterSpacing: '0.1em', marginBottom: 8 }}>Total Points Verified</div>
                        <div style={{ fontSize: '2rem', fontWeight: 800 }}>{results.summary?.total_claims || 0}</div>
                      </div>
                    </div>
                    
                    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: 16 }}>
                       <div style={{ background: 'rgba(16, 163, 127, 0.08)', padding: '16px', borderRadius: '14px', border: '1px solid rgba(16,163,127,0.1)' }}>
                         <div style={{ color: 'var(--green)', fontSize: '1.4rem', fontWeight: 900 }}>{results.summary?.true_count ?? 0}</div>
                         <div style={{ fontSize: '0.65rem', color: 'var(--text3)', textTransform: 'uppercase', fontWeight: 800, letterSpacing: '0.05em' }}>Confirmed True</div>
                       </div>
                       <div style={{ background: 'rgba(245, 158, 11, 0.08)', padding: '16px', borderRadius: '14px', border: '1px solid rgba(245,158,11,0.1)' }}>
                         <div style={{ color: 'var(--yellow)', fontSize: '1.4rem', fontWeight: 900 }}>{results.summary?.partial_count ?? 0}</div>
                         <div style={{ fontSize: '0.65rem', color: 'var(--text3)', textTransform: 'uppercase', fontWeight: 800, letterSpacing: '0.05em' }}>Mixed/Partial</div>
                       </div>
                       <div style={{ background: 'rgba(239, 68, 68, 0.08)', padding: '16px', borderRadius: '14px', border: '1px solid rgba(239,68,68,0.1)' }}>
                         <div style={{ color: 'var(--red)', fontSize: '1.4rem', fontWeight: 900 }}>{results.summary?.false_count ?? 0}</div>
                         <div style={{ fontSize: '0.65rem', color: 'var(--text3)', textTransform: 'uppercase', fontWeight: 800, letterSpacing: '0.05em' }}>Inaccurate</div>
                       </div>
                       <div style={{ background: 'rgba(103, 103, 103, 0.08)', padding: '16px', borderRadius: '14px', border: '1px solid rgba(103,103,103,0.1)' }}>
                         <div style={{ color: 'var(--text3)', fontSize: '1.4rem', fontWeight: 900 }}>{results.summary?.unverifiable_count ?? 0}</div>
                         <div style={{ fontSize: '0.65rem', color: 'var(--text3)', textTransform: 'uppercase', fontWeight: 800, letterSpacing: '0.05em' }}>Unverifiable</div>
                       </div>
                    </div>
                  </div>
                  
                  <div style={{ marginBottom: 20, fontSize: '0.9rem', fontWeight: 700, color: 'var(--text2)', display: 'flex', alignItems: 'center', gap: 10 }}>
                    <LayoutGrid size={18} /> Detailed Verdicts
                  </div>
                  <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
                    {results.claims?.map((c, i) => <ClaimCard key={i} claim={c} />)}
                  </div>
                </>
              )}

              {mode === 'aidetect' && results.ai_probability !== undefined && (
                 <div className="claim-card" style={{ padding: 40, borderRadius: 24, animation: 'fadeIn 0.6s' }}>
                    <div style={{ fontSize: '2.2rem', fontWeight: 900, marginBottom: 24, display: 'flex', alignItems: 'center', gap: 16 }}>
                       <div style={{ width: 56, height: 56, borderRadius: 16, background: results.ai_probability > 60 ? 'rgba(239,68,68,0.1)' : results.ai_probability > 40 ? 'rgba(245,158,11,0.1)' : 'rgba(16,163,127,0.1)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                         <Zap size={32} color={results.ai_probability > 60 ? 'var(--red)' : results.ai_probability > 40 ? 'var(--yellow)' : 'var(--green)'} />
                       </div>
                       {results.verdict_label || results.verdict || 'AI Analysis'}
                    </div>
                    <div style={{ background: 'var(--surf2)', height: 16, borderRadius: 8, marginBottom: 16 }}>
                       <div style={{ background: results.ai_probability > 60 ? 'var(--red)' : results.ai_probability > 40 ? 'var(--yellow)' : 'var(--green)', width: `${results.ai_probability ?? 50}%`, height: '100%', borderRadius: 8, boxShadow: `0 0 30px ${results.ai_probability > 60 ? 'rgba(239, 68, 68, 0.4)' : results.ai_probability > 40 ? 'rgba(245, 158, 11, 0.4)' : 'rgba(16, 163, 127, 0.4)'}` }}></div>
                    </div>
                    <div style={{ color: 'var(--text2)', fontSize: '1.1rem', fontWeight: 700, marginBottom: 40 }}>{results.ai_probability ?? 50}% AI Probability</div>
                    
                    <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 20, marginBottom: 32 }}>
                       <div style={{ background: 'var(--surf2)', padding: 20, borderRadius: 14, border: '1px solid var(--border)' }}>
                          <div style={{ fontSize: '0.75rem', color: 'var(--text3)', textTransform: 'uppercase', fontWeight: 800, marginBottom: 8 }}>Perplexity Score</div>
                          <div style={{ fontSize: '1.8rem', fontWeight: 900, color: 'var(--accent2)', marginBottom: 6 }}>{results.perplexity_score ?? 50}</div>
                          <div style={{ fontSize: '0.8rem', color: 'var(--text2)' }}>({results.perplexity_label || 'Unknown'})</div>
                       </div>
                       <div style={{ background: 'var(--surf2)', padding: 20, borderRadius: 14, border: '1px solid var(--border)' }}>
                          <div style={{ fontSize: '0.75rem', color: 'var(--text3)', textTransform: 'uppercase', fontWeight: 800, marginBottom: 8 }}>Burstiness Score</div>
                          <div style={{ fontSize: '1.8rem', fontWeight: 900, color: 'var(--accent)', marginBottom: 6 }}>{results.burstiness_score ?? 50}</div>
                          <div style={{ fontSize: '0.8rem', color: 'var(--text2)' }}>Sentence Variation</div>
                       </div>
                    </div>
                    
                    {results.top_indicators?.length > 0 && (
                       <ul style={{ background: 'var(--surf2)', padding: '24px 24px 24px 40px', borderRadius: '16px', border: '1px solid var(--border)', marginBottom: 32, fontSize: '0.95rem', color: 'var(--text2)', lineHeight: 1.6 }}>
                          {results.top_indicators.map((ind, i) => <li key={i} style={{ marginBottom: i < results.top_indicators.length - 1 ? 8 : 0 }}>{ind}</li>)}
                       </ul>
                    )}
                    
                    <div style={{ borderTop: '1px solid var(--border)', paddingTop: 24 }}>
                       <div style={{ fontSize: '0.75rem', color: 'var(--text3)', textTransform: 'uppercase', fontWeight: 800, marginBottom: 12, letterSpacing: '0.1em' }}>Analysis Reasoning</div>
                       <p style={{ color: 'var(--text2)', lineHeight: 1.8, fontSize: '1rem' }}>{results.reasoning || 'No detailed reasoning available.'}</p>
                    </div>
                 </div>
              )}

              {mode === 'deepfake' && (results.verdict || results.error) && (
   <div className="claim-card" style={{ padding: 40, borderRadius: 24, animation: 'fadeIn 0.6s' }}>
      <div style={{ fontSize: '2.2rem', fontWeight: 900, marginBottom: 8, display: 'flex', alignItems: 'center', gap: 16 }}>
         <div style={{ 
           width: 56, height: 56, borderRadius: 16, 
           background: results.verdict === 'ai_generated' ? 'rgba(239,68,68,0.1)' : results.verdict === 'suspicious' ? 'rgba(245,158,11,0.1)' : 'rgba(16,163,127,0.1)', 
           display: 'flex', alignItems: 'center', justifyContent: 'center' 
         }}>
           <ImageIcon size={32} color={results.verdict === 'ai_generated' ? 'var(--red)' : results.verdict === 'suspicious' ? 'var(--yellow)' : 'var(--green)'} />
         </div>
         {results.verdict_label ?? 'Analysis Complete'}
      </div>
      <div style={{ fontSize: '0.75rem', color: 'var(--text3)', textTransform: 'uppercase', fontWeight: 800, marginBottom: 32, marginLeft: 72, letterSpacing: '0.1em' }}>
         Classification: {results.image_type?.replace(/_/g, ' ') ?? 'Unknown'}
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 24, marginBottom: 40 }}>
         <div style={{ background: 'var(--surf2)', padding: 24, borderRadius: 20, border: '1px solid var(--border)' }}>
            <div style={{ fontSize: '0.75rem', color: 'var(--text3)', textTransform: 'uppercase', fontWeight: 800, marginBottom: 12 }}>GAN Artifacts</div>
            <div style={{ fontSize: '2rem', fontWeight: 900, color: (results.gan_artifact_score ?? 0) > 60 ? 'var(--red)' : (results.gan_artifact_score ?? 0) > 30 ? 'var(--yellow)' : 'var(--green)' }}>
              {results.gan_artifact_score ?? 0}%
            </div>
            <div style={{ marginTop: 10, background: 'var(--border)', height: 6, borderRadius: 3 }}>
              <div style={{ width: `${results.gan_artifact_score ?? 0}%`, height: '100%', borderRadius: 3, background: (results.gan_artifact_score ?? 0) > 60 ? 'var(--red)' : (results.gan_artifact_score ?? 0) > 30 ? 'var(--yellow)' : 'var(--green)' }} />
            </div>
         </div>
         <div style={{ background: 'var(--surf2)', padding: 24, borderRadius: 20, border: '1px solid var(--border)' }}>
            <div style={{ fontSize: '0.75rem', color: 'var(--text3)', textTransform: 'uppercase', fontWeight: 800, marginBottom: 12 }}>Facial Manipulation</div>
            <div style={{ fontSize: '2rem', fontWeight: 900, color: (results.face_manipulation_probability ?? 0) > 60 ? 'var(--red)' : (results.face_manipulation_probability ?? 0) > 30 ? 'var(--yellow)' : 'var(--green)' }}>
              {results.face_manipulation_probability ?? 0}%
            </div>
            <div style={{ marginTop: 10, background: 'var(--border)', height: 6, borderRadius: 3 }}>
              <div style={{ width: `${results.face_manipulation_probability ?? 0}%`, height: '100%', borderRadius: 3, background: (results.face_manipulation_probability ?? 0) > 60 ? 'var(--red)' : (results.face_manipulation_probability ?? 0) > 30 ? 'var(--yellow)' : 'var(--green)' }} />
            </div>
         </div>
      </div>

      {(results.key_evidence ?? []).length > 0 && (
         <div style={{ marginBottom: 40, background: 'rgba(255,255,255,0.02)', padding: 24, borderRadius: 20, border: '1px solid var(--border)' }}>
            <div style={{ fontSize: '0.8rem', fontWeight: 800, color: 'var(--accent)', marginBottom: 16, textTransform: 'uppercase', letterSpacing: '0.05em' }}>Key Forensic Evidence</div>
            <ul style={{ fontSize: '0.95rem', color: 'var(--text2)', lineHeight: 1.6, paddingLeft: 20 }}>
               {(results.key_evidence ?? []).map((ev, i) => <li key={i} style={{ marginBottom: 6 }}>{ev}</li>)}
            </ul>
         </div>
      )}

      <div style={{ marginBottom: 40 }}>
         <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 12 }}>
            <span style={{ fontSize: '0.9rem', fontWeight: 700 }}>AI Generation Confidence</span>
            <span style={{ fontSize: '0.9rem', fontWeight: 800, color: 'var(--accent)' }}>{results.ai_generation_probability ?? 0}%</span>
         </div>
         <div style={{ background: 'var(--surf2)', height: 12, borderRadius: 6 }}>
            <div style={{ 
              background: (results.ai_generation_probability ?? 0) > 60 ? 'var(--red)' : (results.ai_generation_probability ?? 0) > 30 ? 'var(--yellow)' : 'var(--green)', 
              width: `${results.ai_generation_probability ?? 0}%`, 
              height: '100%', borderRadius: 6, 
              transition: 'width 0.8s ease',
              boxShadow: '0 0 20px var(--accent-glow)' 
            }} />
         </div>
      </div>

      <div style={{ borderTop: '1px solid var(--border)', paddingTop: 32 }}>
         <div style={{ fontSize: '0.75rem', color: 'var(--text3)', textTransform: 'uppercase', fontWeight: 800, marginBottom: 16, letterSpacing: '0.1em' }}>Forensic Analysis Notes</div>
         <p style={{ color: 'var(--text2)', lineHeight: 1.8, fontSize: '1.1rem' }}>{results.reasoning ?? 'No analysis available.'}</p>
      </div>

      {results.error && (
         <div style={{ marginTop: 24, padding: 16, background: 'rgba(239,68,68,0.08)', border: '1px solid rgba(239,68,68,0.2)', borderRadius: 12 }}>
            <div style={{ color: 'var(--red)', fontSize: '0.85rem', fontWeight: 600 }}>⚠ Analysis encountered an error. Results may be incomplete.</div>
         </div>
      )}
   </div>
)}

              {mode === 'compare' && results && (
   <div className="claim-card" style={{ padding: 40, borderRadius: 24, animation: 'fadeIn 0.6s' }}>
      
      {/* Header */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 40 }}>
         <div style={{ fontSize: '2.2rem', fontWeight: 900, display: 'flex', alignItems: 'center', gap: 16 }}>
            <Scale size={32} color="var(--accent)" />
            {results.verdict_label ?? results.verdict ?? 'Comparison Complete'}
         </div>
         <div style={{ background: 'var(--surf3)', padding: '12px 24px', borderRadius: 16, border: '1px solid var(--border2)' }}>
            <div style={{ fontSize: '0.65rem', color: 'var(--text3)', textTransform: 'uppercase', fontWeight: 800, marginBottom: 4 }}>Consistency Score</div>
            <div style={{ fontSize: '1.8rem', fontWeight: 900, color: (results.similarity_score ?? 0) > 70 ? 'var(--green)' : (results.similarity_score ?? 0) > 40 ? 'var(--yellow)' : 'var(--red)' }}>
               {results.similarity_score ?? 0}%
            </div>
         </div>
      </div>

      {/* Source summaries */}
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 24, marginBottom: 32 }}>
         <div style={{ background: 'rgba(255,255,255,0.03)', padding: 24, borderRadius: 20, border: '1px solid var(--border)' }}>
            <div style={{ fontSize: '0.8rem', fontWeight: 800, color: 'var(--accent2)', marginBottom: 12, display: 'flex', alignItems: 'center', gap: 8 }}>
               <FileText size={16}/> Source A Summary
            </div>
            <div style={{ fontSize: '0.95rem', color: 'var(--text2)', lineHeight: 1.6 }}>
               {results.text1_summary ?? results.source_a_summary ?? 'No summary available.'}
            </div>
         </div>
         <div style={{ background: 'rgba(255,255,255,0.03)', padding: 24, borderRadius: 20, border: '1px solid var(--border)' }}>
            <div style={{ fontSize: '0.8rem', fontWeight: 800, color: 'var(--accent2)', marginBottom: 12, display: 'flex', alignItems: 'center', gap: 8 }}>
               <FileText size={16}/> Source B Summary
            </div>
            <div style={{ fontSize: '0.95rem', color: 'var(--text2)', lineHeight: 1.6 }}>
               {results.text2_summary ?? results.source_b_summary ?? 'No summary available.'}
            </div>
         </div>
      </div>

      {/* Agreements */}
      {(results.agreements ?? []).length > 0 && (
         <div style={{ marginBottom: 32 }}>
            <div style={{ fontSize: '0.9rem', fontWeight: 800, marginBottom: 16, display: 'flex', alignItems: 'center', gap: 10 }}>
               <CheckCircle2 size={18} color="var(--green)"/> Points of Agreement
            </div>
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: 10 }}>
               {(results.agreements ?? []).map((a, i) => (
                  <span key={i} style={{ background: 'rgba(16,163,127,0.1)', color: 'var(--green)', padding: '8px 16px', borderRadius: 12, fontSize: '0.85rem', fontWeight: 600 }}>
                     {typeof a === 'string' ? a : a.point ?? JSON.stringify(a)}
                  </span>
               ))}
            </div>
         </div>
      )}

      {/* Contradictions */}
      {(results.contradictions ?? []).length > 0 && (
         <div style={{ marginBottom: 32 }}>
            <div style={{ fontSize: '0.9rem', fontWeight: 800, marginBottom: 16, display: 'flex', alignItems: 'center', gap: 10 }}>
               <AlertCircle size={18} color="var(--red)"/> Factual Contradictions
            </div>
            <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
               {(results.contradictions ?? []).map((c, i) => (
                  <div key={i} style={{ background: 'rgba(239,68,68,0.05)', border: '1px solid rgba(239,68,68,0.1)', padding: 20, borderRadius: 16 }}>
                     <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 20, marginBottom: 12 }}>
                        <div style={{ fontSize: '0.85rem', color: 'var(--text2)', fontStyle: 'italic' }}>
                           "{c.text1_claim ?? c.source_a ?? c.claim_a ?? ''}"
                        </div>
                        <div style={{ fontSize: '0.85rem', color: 'var(--text2)', fontStyle: 'italic' }}>
                           "{c.text2_claim ?? c.source_b ?? c.claim_b ?? ''}"
                        </div>
                     </div>
                     <div style={{ fontSize: '0.9rem', fontWeight: 600, color: 'var(--red)' }}>
                        {c.explanation ?? c.reason ?? 'These claims contradict each other.'}
                     </div>
                  </div>
               ))}
            </div>
         </div>
      )}

      {/* Overall analysis */}
      {(results.overall_analysis ?? results.analysis ?? results.reasoning) && (
         <div style={{ borderTop: '1px solid var(--border)', paddingTop: 32 }}>
            <div style={{ fontSize: '0.75rem', color: 'var(--text3)', textTransform: 'uppercase', fontWeight: 800, marginBottom: 12, letterSpacing: '0.1em' }}>
               Overall Analysis
            </div>
            <p style={{ color: 'var(--text2)', lineHeight: 1.8, fontSize: '1rem' }}>
               {results.overall_analysis ?? results.analysis ?? results.reasoning}
            </p>
         </div>
      )}

      {/* Fallback: show raw result if nothing rendered */}
      {!(results.text1_summary ?? results.source_a_summary) && 
       !(results.agreements?.length) && 
       !(results.contradictions?.length) && (
         <div style={{ padding: 20, background: 'var(--surf2)', borderRadius: 14, border: '1px solid var(--border)' }}>
            <div style={{ fontSize: '0.75rem', color: 'var(--text3)', textTransform: 'uppercase', fontWeight: 800, marginBottom: 12 }}>Raw Result (Debug)</div>
            <pre style={{ color: 'var(--text2)', fontSize: '0.8rem', whiteSpace: 'pre-wrap', wordBreak: 'break-all' }}>
               {JSON.stringify(results, null, 2)}
            </pre>
         </div>
      )}

   </div>
)}
            </div>
          )}
        </div>

        {/* Improved Input Bar */}
        <form className="input-bar" onSubmit={handleSend} style={{ marginBottom: 20 }}>
          <div className="input-wrap" style={{ padding: '8px 16px 8px 12px' }}>
            <button type="button" className="attach-btn" onClick={() => document.getElementById('file-upload').click()} title="Attach file" style={{ background: 'var(--surf2)', border: 'none', width: 40, height: 40 }}>
              <Plus size={22} />
            </button>
            <input id="file-upload" type="file" style={{ display: 'none' }} onChange={(e) => {
                const file = e.target.files[0];
                if (file) {
                  setAttachedFile(file);
                  const reader = new FileReader();
                  reader.onload = ev => setFilePreview(ev.target.result);
                  reader.readAsDataURL(file);
                }
              }} />
            
            <textarea 
              ref={textAreaRef}
              className="input-field" 
              placeholder={mode === 'deepfake' ? "Post a link or upload a photo to verify authenticity..." : "Verify a claim, detect AI, or compare articles..."}
              rows={1}
              value={input}
              onChange={(e) => {
                setInput(e.target.value);
                setError('');
                e.target.style.height = 'auto';
                e.target.style.height = Math.min(e.target.scrollHeight, 300) + 'px';
              }}
              onKeyDown={(e) => {
                if (e.key === 'Enter' && !e.shiftKey) { 
                   e.preventDefault(); 
                   handleSend(); 
                }
              }}
              style={{ padding: '12px 4px' }}
            />

            <button type="submit" className="send-btn" disabled={isProcessing || (!input.trim() && !attachedFile)} title="Queue Analysis" style={{ width: 40, height: 40, background: (input.trim() || attachedFile) ? 'var(--text)' : 'var(--surf2)' }}>
              {isProcessing ? <RefreshCw size={20} className="spin" /> : <Send size={20} />}
            </button>
          </div>
          {filePreview && (
            <div style={{ display: 'flex', alignItems: 'center', gap: 12, marginTop: 14, background: 'var(--surf)', padding: '10px 20px', borderRadius: 18, width: 'fit-content', border: '1px solid var(--border)', animation: 'slideUp 0.3s ease', boxShadow: '0 8px 24px rgba(0,0,0,0.2)' }}>
               <img src={filePreview} style={{ width: 44, height: 44, borderRadius: 10, objectFit: 'cover' }} alt="Attachment" />
               <div style={{ maxWidth: 220, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap', fontSize: '0.9rem', fontWeight: 700 }}>{attachedFile?.name}</div>
               <X size={18} style={{ cursor: 'pointer', color: 'var(--text3)', marginLeft: 8 }} onClick={() => { setAttachedFile(null); setFilePreview(null); }} />
            </div>
          )}
        </form>
      </main>
    </div>
  );
}
