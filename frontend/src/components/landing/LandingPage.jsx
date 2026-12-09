import React, { useState } from 'react';
import { 
  Sparkles, 
  BookOpen, 
  FileCheck2, 
  Layers, 
  Headphones, 
  ArrowRight, 
  ShieldCheck, 
  GraduationCap, 
  Search, 
  ChevronRight,
  BookMarked,
  ExternalLink,
  Award,
  PhoneCall,
  CheckCircle2
} from 'lucide-react';
import { 
  CET_INSTITUTION_INFO,
  CET_PROGRAMS, 
  CET_HYBRID_PILLARS,
  CET_ADMISSION_STEPS,
  STUDENT_PERSONAS 
} from '../../data/cetData';

export default function LandingPage({ onNavigate, onSelectQuickQuery }) {
  const [quickQueryInput, setQuickQueryInput] = useState('');
  const [activeProgramTab, setActiveProgramTab] = useState('all');

  const programTabs = [
    { id: 'all', label: 'All Programs' },
    { id: 'ug', label: 'UG Programs' },
    { id: 'integrated', label: 'Integrated Dual' },
    { id: 'pg', label: 'PG & Master’s' },
    { id: 'joint', label: 'Joint IIIT Ranchi' },
    { id: 'doctoral', label: 'Doctoral (PhD)' }
  ];

  const filteredPrograms = activeProgramTab === 'all'
    ? CET_PROGRAMS
    : CET_PROGRAMS.filter((p) => p.category === activeProgramTab);

  const sampleQuestions = [
    "Are IIT Patna hybrid degrees recognized by MoE and WES?",
    "What are the NEP 2020 exit options in BS AICS & CSDA?",
    "Tell me about Joint IIIT Ranchi & IIT Patna MCA and MTech programs",
    "What is the evaluation scheme and 75% attendance rule?",
    "Recommend core textbooks for BSc CSDA"
  ];

  const handleQuerySubmit = (e) => {
    e.preventDefault();
    if (quickQueryInput.trim()) {
      onSelectQuickQuery(quickQueryInput.trim());
    }
  };

  return (
    <div className="landing-page animate-fade-in">
      {/* Hero Section */}
      <section className="hero-section">
        <div className="hero-backdrop-glow"></div>
        <div className="container hero-container">
          {/* Top Pill */}
          <div className="hero-pill-badge">
            <span className="pill-dot"></span>
            <span className="pill-text">IIT Patna Hybrid & CET Companion • Spring 2026–27 Admissions Open</span>
            <span className="pill-tag">NEP 2020 & NCF</span>
          </div>

          <h1 className="hero-headline">
            AI-Powered Academic Learning & Study Companion for{' '}
            <span className="hero-highlight">IIT Patna Hybrid Programs</span>
          </h1>

          <p className="hero-subtext">
            Aligned with <strong>iitp-cep.in</strong> &amp; <strong>cet.iitp.ac.in</strong> — explore UG, PG, Doctoral &amp; Joint IIIT Ranchi hybrid degrees, verify institutional policies with clickable citations, and turn syllabus PDFs into interactive quizzes, flashcards, and spoken audio overviews.
          </p>

          {/* Quick Grounded Question Bar */}
          <div className="hero-query-box card glass-dark">
            <div className="query-box-header">
              <Sparkles size={16} className="text-saffron" />
              <span>Ask the Institutional Assistant (Grounded in Verified iitp-cep.in &amp; CET Records)</span>
            </div>
            <form onSubmit={handleQuerySubmit} className="hero-search-form">
              <div className="search-input-wrapper">
                <Search size={18} className="search-icon text-muted" />
                <input
                  type="text"
                  className="hero-search-input"
                  placeholder="e.g., Are hybrid degrees equivalent to regular degrees, or how do I apply for Spring 2026–27?"
                  value={quickQueryInput}
                  onChange={(e) => setQuickQueryInput(e.target.value)}
                />
              </div>
              <button type="submit" className="btn btn-saffron btn-md">
                <span>Ask CET AI</span>
                <ArrowRight size={16} />
              </button>
            </form>

            <div className="sample-prompts-row">
              <span className="prompts-label">Try Asking:</span>
              <div className="prompts-chips">
                {sampleQuestions.map((q, idx) => (
                  <button
                    key={idx}
                    type="button"
                    className="prompt-chip"
                    onClick={() => onSelectQuickQuery(q)}
                  >
                    <span>{q}</span>
                    <ChevronRight size={12} />
                  </button>
                ))}
              </div>
            </div>
          </div>

          {/* CTAs */}
          <div className="hero-cta-group">
            <button 
              className="btn btn-saffron btn-lg shadow-saffron"
              onClick={() => onNavigate('dashboard')}
            >
              <BookOpen size={20} />
              <span>Open Notebook Workspace</span>
            </button>
            <button 
              className="btn btn-secondary btn-lg"
              onClick={() => onNavigate('assistant')}
            >
              <Sparkles size={20} className="text-saffron" />
              <span>Launch Institutional Assistant</span>
            </button>
            <button 
              className="btn btn-outline-light btn-lg"
              onClick={() => onNavigate('tools')}
            >
              <Layers size={20} />
              <span>Study Tools</span>
            </button>
            <a 
              href={CET_INSTITUTION_INFO.portalUrl}
              target="_blank"
              rel="noreferrer"
              className="btn btn-outline-light btn-lg"
            >
              <ExternalLink size={18} className="text-saffron" />
              <span>Official iitp-cep.in</span>
            </a>
          </div>

          {/* Key Metric Strip */}
          <div className="hero-metrics-grid">
            <div className="metric-box">
              <span className="metric-num">100%</span>
              <span className="metric-label">Verifiable Source Citations</span>
            </div>
            <div className="metric-divider"></div>
            <div className="metric-box">
              <span className="metric-num">11+</span>
              <span className="metric-label">IITP &amp; Joint Degree Tracks</span>
            </div>
            <div className="metric-divider"></div>
            <div className="metric-box">
              <span className="metric-num">MoE &amp; WES</span>
              <span className="metric-label">Recognized Full-Time Degrees</span>
            </div>
            <div className="metric-divider"></div>
            <div className="metric-box">
              <span className="metric-num">335+</span>
              <span className="metric-label">IIT Patna Hybrid Alumni</span>
            </div>
          </div>
        </div>
      </section>

      {/* IIT Patna Hybrid Advantages & Recognition Bar (aligned with iitp-cep.in) */}
      <section className="hybrid-advantages-section">
        <div className="container">
          <div className="hybrid-advantages-grid">
            {CET_HYBRID_PILLARS.map((item, idx) => (
              <div key={idx} className="hybrid-advantage-card">
                <div className="advantage-badge-row">
                  <Award size={15} className="text-saffron" />
                  <span className="advantage-tag">{item.badge}</span>
                </div>
                <h3 className="advantage-title">{item.title}</h3>
                <p className="advantage-detail">{item.detail}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Program Catalog Preview with Filter Tabs (aligned with iitp-cep.in) */}
      <section className="programs-section" id="programs">
        <div className="container">
          <div className="section-header programs-header-flex">
            <div>
              <span className="badge badge-navy">iitp-cep.in Degree Catalog</span>
              <h2 className="section-title">IIT Patna &amp; Joint IIIT Ranchi Hybrid Programs</h2>
              <p className="section-sub-left">
                Full-time hybrid UG, Integrated Dual, Postgraduate, Collaborative IIIT Ranchi, and Doctoral degrees with 240 seats per programme.
              </p>
            </div>
            <div className="program-filter-tabs" role="tablist" aria-label="Filter degree programs">
              {programTabs.map((tab) => (
                <button
                  key={tab.id}
                  type="button"
                  role="tab"
                  aria-selected={activeProgramTab === tab.id}
                  className={`program-tab-btn ${activeProgramTab === tab.id ? 'active' : ''}`}
                  onClick={() => setActiveProgramTab(tab.id)}
                >
                  {tab.label}
                </button>
              ))}
            </div>
          </div>

          <div className="programs-grid">
            {filteredPrograms.map((prog) => (
              <div key={prog.id} className="program-card card">
                <div className="program-header">
                  <div className="prog-badges-left">
                    <span className="prog-code-pill">{prog.code}</span>
                    <span className="prog-mode-pill">{prog.mode}</span>
                  </div>
                  <span className="prog-duration">{prog.duration}</span>
                </div>

                <h3 className="program-name">{prog.name}</h3>
                <p className="program-degree text-muted">{prog.degree}</p>

                {prog.intake && (
                  <div className="prog-intake-line">
                    <CheckCircle2 size={13} className="text-saffron" />
                    <span>Intake: <strong>{prog.intake}</strong></span>
                  </div>
                )}

                <div className="program-focus-tags">
                  {prog.focusAreas.slice(0, 3).map((f, i) => (
                    <span key={i} className="focus-pill">{f}</span>
                  ))}
                </div>

                <div className="program-nep-box">
                  <div className="nep-label">
                    <GraduationCap size={14} className="text-saffron" />
                    <span>{prog.nepExitOptions.length > 0 ? 'NEP 2020 Exit Certifications:' : 'Eligibility & Delivery:'}</span>
                  </div>
                  {prog.nepExitOptions.length > 0 ? (
                    <ul className="nep-exit-list">
                      {prog.nepExitOptions.map((opt) => (
                        <li key={opt.year}>
                          <strong>Year {opt.year} ({opt.credits} Cr):</strong> {opt.exitAward}
                        </li>
                      ))}
                    </ul>
                  ) : (
                    <p className="text-muted text-sm">{prog.eligibility}</p>
                  )}
                </div>

                <div className="program-footer program-footer-actions">
                  <button 
                    className="btn btn-secondary btn-sm"
                    style={{ flex: 1 }}
                    onClick={() => onSelectQuickQuery(`Explain the eligibility, curriculum, and admission details for ${prog.name}`)}
                  >
                    <span>Ask AI</span>
                    <ArrowRight size={14} />
                  </button>
                  {prog.applyUrl && (
                    <a
                      href={prog.applyUrl}
                      target="_blank"
                      rel="noreferrer"
                      className="btn btn-primary btn-sm"
                    >
                      <span>Apply Portal</span>
                      <ExternalLink size={13} />
                    </a>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* 6-Step Admission Process Strip (from iitp-cep.in) */}
      <section className="admission-journey-section">
        <div className="container">
          <div className="admission-journey-box">
            <div className="admission-journey-header">
              <div>
                <span className="badge badge-saffron">Admission Process • iitp-cep.in</span>
                <h2 className="section-title" style={{ color: '#ffffff' }}>6-Step Online Admission Journey</h2>
                <p className="admission-journey-sub">
                  Apply online through the official IIT Patna Hybrid registration portal with dedicated academic advisor support.
                </p>
              </div>
              <div className="admission-journey-actions">
                <a href={CET_INSTITUTION_INFO.admissionsPortal} target="_blank" rel="noreferrer" className="btn btn-saffron btn-md">
                  <span>Apply at registrations.iitp-cep.in</span>
                  <ExternalLink size={15} />
                </a>
                <a href="tel:919021156156" className="btn btn-outline-light btn-md">
                  <PhoneCall size={15} />
                  <span>{CET_INSTITUTION_INFO.phone}</span>
                </a>
              </div>
            </div>

            <div className="admission-steps-grid">
              {CET_ADMISSION_STEPS.map((item) => (
                <div key={item.step} className="admission-step-card">
                  <span className="admission-step-num">STEP {item.step}</span>
                  <h4 className="admission-step-title">{item.title}</h4>
                  <p className="admission-step-desc">{item.desc}</p>
                </div>
              ))}
            </div>
          </div>
        </div>
      </section>

      {/* Feature Architecture Matrix */}
      <section className="features-section">
        <div className="container">
          <div className="section-header text-center">
            <span className="badge badge-gold">The Companion Solution</span>
            <h2 className="section-title">Solving the Passive Information Challenge</h2>
            <p className="section-sub">
              Rather than manually hunting across multiple institutional portals and multi-page curriculum PDFs, CET AI provides a unified, two-way academic workspace.
            </p>
          </div>

          <div className="features-grid">
            {/* Feature 1 */}
            <div className="feature-card card card-interactive">
              <div className="feature-icon-box bg-navy-light">
                <FileCheck2 size={26} className="text-navy" />
              </div>
              <h3 className="feature-title">Split-Screen PDF Reader</h3>
              <p className="feature-desc">
                Inspect official curriculum documents and lecture notes side-by-side with an AI conversational assistant that references specific paragraph sections.
              </p>
              <div className="feature-tag-row">
                <span className="badge badge-navy">In-Browser PDF</span>
                <span className="badge badge-gold">Page Jumper</span>
              </div>
            </div>

            {/* Feature 2 */}
            <div className="feature-card card card-interactive">
              <div className="feature-icon-box bg-gold-light">
                <ShieldCheck size={26} className="text-gold" />
              </div>
              <h3 className="feature-title">Verifiable Source Citations</h3>
              <p className="feature-desc">
                Every generated response includes clickable citation badges like <code className="font-mono text-gold">[AICS, Page 2]</code>. Click any badge to highlight that exact line in the document.
              </p>
              <div className="feature-tag-row">
                <span className="badge badge-official">Zero Hallucination</span>
                <span className="badge badge-navy">Strict RAG</span>
              </div>
            </div>

            {/* Feature 3 */}
            <div className="feature-card card card-interactive">
              <div className="feature-icon-box bg-emerald-light">
                <Layers size={26} className="text-success" />
              </div>
              <h3 className="feature-title">Diagnostic Quiz &amp; SRS Studios</h3>
              <p className="feature-desc">
                Turn any syllabus or lecture module into timed MCQs, Anki-exportable SRS flashcards, Mock Viva Voce sessions, and interactive Concept Mind Maps.
              </p>
              <div className="feature-tag-row">
                <span className="badge badge-navy">Active Recall</span>
                <span className="badge badge-official">Bloom's Radar</span>
              </div>
            </div>

            {/* Feature 4 */}
            <div className="feature-card card card-interactive">
              <div className="feature-icon-box bg-purple-light">
                <Headphones size={26} className="text-purple" />
              </div>
              <h3 className="feature-title">AI Spoken Audio Overview</h3>
              <p className="feature-desc">
                Synthesizes a 3-minute conversational podcast dialogue of the course material with multi-speed playback, allowing learners to revise on the go.
              </p>
              <div className="feature-tag-row">
                <span className="badge badge-gold">Audio Briefings</span>
                <span className="badge badge-navy">Speed Scrubbing</span>
              </div>
            </div>

            {/* Feature 5 */}
            <div className="feature-card card card-interactive" onClick={() => onNavigate('books')} style={{ cursor: 'pointer' }}>
              <div className="feature-icon-box bg-gold-light">
                <BookMarked size={26} className="text-gold" />
              </div>
              <h3 className="feature-title">AI Textbook Recommendations</h3>
              <p className="feature-desc">
                Instant core textbook recommendations curated for IIT Patna Hybrid &amp; Joint IIIT Ranchi programs (CSDA, AICS, BBA, MS, MBA, MCA, MTech, PhD).
              </p>
              <div className="feature-tag-row">
                <span className="badge badge-gold">12+ Programs</span>
                <span className="badge badge-official">IIT/NIT Curricula</span>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* User Personas Testimonials */}
      <section className="personas-section">
        <div className="container">
          <div className="section-header text-center">
            <span className="badge badge-gold">User Personas</span>
            <h2 className="section-title">Tailored for Scholars, Working Professionals &amp; Applicants</h2>
            <p className="section-sub">
              How learners across IIT Patna's hybrid undergraduate, postgraduate, and executive cohorts benefit from CET AI.
            </p>
          </div>

          <div className="personas-grid">
            {STUDENT_PERSONAS.map((person, idx) => (
              <div key={idx} className="persona-card card">
                <div className="persona-header">
                  <div className="persona-avatar">
                    <span>{person.name.charAt(0)}</span>
                  </div>
                  <div>
                    <h4 className="persona-name">{person.name}</h4>
                    <p className="persona-role">{person.role}</p>
                  </div>
                  <span className="persona-badge">{person.badge}</span>
                </div>
                <blockquote className="persona-quote">
                  "{person.quote}"
                </blockquote>
                <div className="persona-program text-muted font-mono text-xs">
                  Target: {person.program}
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Capstone Transparency Callout */}
      <section className="callout-section">
        <div className="container">
          <div className="callout-card card glass-dark">
            <div className="callout-content">
              <div className="callout-seal">
                <GraduationCap size={40} className="text-saffron" />
              </div>
              <div className="callout-text">
                <h3 className="callout-title">Academic Companion Prototype &amp; Official Portal Alignment</h3>
                <p className="callout-desc">
                  CET AI is built as an independent, decoupled study companion aligned with IIT Patna Hybrid Programs (iitp-cep.in) and CET academic regulations. It does not modify live institute servers or replace official Senate notifications.
                </p>
                <div className="callout-actions">
                  <button 
                    className="btn btn-saffron"
                    onClick={() => onNavigate('dashboard')}
                  >
                    <span>Explore My Notebooks</span>
                    <ArrowRight size={16} />
                  </button>
                  <button 
                    className="btn btn-outline-gold"
                    onClick={() => onNavigate('about')}
                  >
                    <span>View Architecture Specification</span>
                  </button>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>
    </div>
  );
}
