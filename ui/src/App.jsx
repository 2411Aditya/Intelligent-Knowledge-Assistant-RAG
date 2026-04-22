import React, { useState, useRef } from 'react';
import axios from 'axios';
import { 
  Upload, 
  Send, 
  ShieldCheck, 
  AlertTriangle, 
  BookOpen, 
  FileText, 
  CheckCircle2,
  BrainCircuit
} from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';

const API_BASE = 'http://localhost:8000';

function App() {
  const [messages, setMessages] = useState([
    { role: 'bot', content: "Hello! I am your Intelligent Knowledge Assistant. Upload a PDF to get started." }
  ]);
  const [query, setQuery] = useState('');
  const [loading, setLoading] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [currentSources, setCurrentSources] = useState([]);
  const [docStatus, setDocStatus] = useState(null);
  const fileInputRef = useRef(null);

  const handleUpload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    setUploading(true);
    const formData = new FormData();
    formData.append('file', file);

    try {
      const res = await axios.post(`${API_BASE}/upload-docs`, formData);
      setDocStatus({ name: file.name, chunks: res.data.chunks });
      setMessages(prev => [...prev, { 
        role: 'bot', 
        content: `Successfully ingested "${file.name}". You can now ask questions about it.` 
      }]);
    } catch (err) {
      console.error(err);
      alert('Upload failed. Ensure backend is running.');
    } finally {
      setUploading(false);
    }
  };

  const handleQuery = async (e) => {
    e.preventDefault();
    if (!query.trim() || loading) return;

    const userMsg = { role: 'user', content: query };
    setMessages(prev => [...prev, userMsg]);
    setQuery('');
    setLoading(true);

    try {
      const res = await axios.post(`${API_BASE}/query`, { query: userMsg.content });
      const botMsg = {
        role: 'bot',
        content: res.data.answer,
        hallucination: res.data.hallucination_detected,
        sources: res.data.sources
      };
      setMessages(prev => [...prev, botMsg]);
      setCurrentSources(res.data.sources);
    } catch (err) {
      console.error(err);
      setMessages(prev => [...prev, { role: 'bot', content: "Sorry, I encountered an error. Please try again." }]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app-container">
      {/* SIDEBAR */}
      <aside className="sidebar">
        <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
          <BrainCircuit size={32} color="#38bdf8" />
          <h1>IKA <span className="title-gradient">Pro</span></h1>
        </div>

        <div>
          <h3 style={{ marginBottom: '16px', display: 'flex', alignItems: 'center', gap: '8px' }}>
            <Upload size={18} /> Ingestion Pipeline
          </h3>
          <div className="upload-area" onClick={() => fileInputRef.current.click()}>
            <input 
              type="file" 
              hidden 
              ref={fileInputRef} 
              onChange={handleUpload} 
              accept=".pdf" 
            />
            {uploading ? (
              <p>Processing...</p>
            ) : (
              <>
                <FileText size={32} style={{ margin: '0 auto 10px', color: '#94a3b8' }} />
                <p style={{ fontSize: '0.9rem', color: '#94a3b8' }}>Click to upload PDF</p>
              </>
            )}
          </div>
          {docStatus && (
            <div style={{ marginTop: '12px', fontSize: '0.85rem', color: '#10b981', display: 'flex', alignItems: 'center', gap: '6px' }}>
              <CheckCircle2 size={14} /> Active: {docStatus.name}
            </div>
          )}
        </div>

        <div style={{ marginTop: 'auto' }}>
          <div className="status-badge status-live">
            Governance: Active
          </div>
          <p style={{ fontSize: '0.75rem', color: '#64748b', marginTop: '12px' }}>
            Hallucination Detection v2.1 Enabled
          </p>
        </div>
      </aside>

      {/* MAIN CHAT */}
      <main className="main-content">
        <div className="chat-container">
          <AnimatePresence initial={false}>
            {messages.map((m, i) => (
              <motion.div 
                key={i}
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                className={`message ${m.role}`}
                onClick={() => m.sources && setCurrentSources(m.sources)}
                style={{ cursor: m.sources ? 'pointer' : 'default' }}
              >
                {m.content}
                {m.hallucination && (
                  <div className="hallucination-warning">
                    <ShieldCheck size={14} /> System flagged hallucination - Corrected with context.
                  </div>
                )}
                {m.sources && (
                  <div style={{ marginTop: '8px', fontSize: '0.7rem', opacity: 0.6, display: 'flex', alignItems: 'center', gap: '4px' }}>
                    <BookOpen size={10} /> Click to view {m.sources.length} sources
                  </div>
                )}
              </motion.div>
            ))}
            {loading && (
              <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="message bot">
                Thinking...
              </motion.div>
            )}
          </AnimatePresence>
        </div>

        <form className="input-area" onSubmit={handleQuery}>
          <input 
            type="text" 
            placeholder="Ask a question about your documents..." 
            value={query}
            onChange={(e) => setQuery(e.target.value)}
          />
          <button className="btn" type="submit" disabled={loading}>
            <Send size={18} />
          </button>
        </form>
      </main>

      {/* SOURCE CONTEXT PANEL */}
      <aside className="source-panel">
        <h2 style={{ marginBottom: '20px', display: 'flex', alignItems: 'center', gap: '10px' }}>
          <BookOpen size={20} color="#38bdf8" /> Source Context
        </h2>
        
        {currentSources.length > 0 ? (
          currentSources.map((s, i) => (
            <div key={i} className="source-card">
              <span className="source-badge">PAGE {s.page + 1}</span>
              <p style={{ fontSize: '0.85rem', color: '#cbd5e1', lineHeight: '1.4' }}>
                {s.content}
              </p>
            </div>
          ))
        ) : (
          <div style={{ textAlign: 'center', color: '#64748b', marginTop: '40px' }}>
            <AlertTriangle size={32} style={{ margin: '0 auto 10px', opacity: 0.5 }} />
            <p>Select a message to view the extracted context segments.</p>
          </div>
        )}
      </aside>
    </div>
  );
}

export default App;
