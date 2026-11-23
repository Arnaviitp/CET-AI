import React, { useState, useMemo, useCallback } from 'react';
import {
  Gauge,
  Award,
  TrendingUp,
  AlertTriangle,
  CheckCircle2,
  FileText,
  RefreshCw,
  Loader2,
  AlertCircle,
  ShieldCheck,
  Target,
  Zap,
  Activity,
  Layers,
  Sparkles
} from 'lucide-react';
import { fetchExamReadinessAudit } from '../../services/api';

const RADAR = { size: 340, cx: 170, cy: 170, radius: 120 };

export default function ExamReadinessView({
  notebookId,
  documentId,
  documentTitle,
  onCitationClick,
  onNavigateTab
}) {
  const [auditData, setAuditData] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [errorMsg, setErrorMsg] = useState(null);
  const [hoveredAxis, setHoveredAxis] = useState(null);

  const loadAudit = useCallback(async () => {
    if (!notebookId) return;
    setIsLoading(true);
    setErrorMsg(null);
    try {
      const data = await fetchExamReadinessAudit(notebookId, documentId);
      setAuditData(data);
    } catch (err) {
      setErrorMsg(err.message || 'Failed to generate exam readiness audit.');
    } finally {
      setIsLoading(false);
    }
  }, [notebookId, documentId]);

  const axesData = useMemo(() => {
    if (!auditData?.cognitive_axes || auditData.cognitive_axes.length === 0) return [];
    const axes = auditData.cognitive_axes;
    const totalAxes = axes.length;

    return axes.map((item, idx) => {
      const angle = -Math.PI / 2 + idx * ((2 * Math.PI) / totalAxes);
      const scoreRatio = Math.max(0.1, Math.min(1.0, item.score / 100));
      const benchRatio = Math.max(0.1, Math.min(1.0, (item.benchmark || 60) / 100));

      const x = RADAR.cx + RADAR.radius * scoreRatio * Math.cos(angle);
      const y = RADAR.cy + RADAR.radius * scoreRatio * Math.sin(angle);

      const bx = RADAR.cx + RADAR.radius * benchRatio * Math.cos(angle);
      const by = RADAR.cy + RADAR.radius * benchRatio * Math.sin(angle);

      const lx = RADAR.cx + (RADAR.radius + 28) * Math.cos(angle);
      const ly = RADAR.cy + (RADAR.radius + 28) * Math.sin(angle);

      return {
        ...item,
        angle,
        x,
        y,
        bx,
        by,
        lx,
        ly
      };
    });
  }, [auditData]);

  // Polygon Points String
  const polygonPoints = useMemo(() => {
    if (axesData.length === 0) return '';
    return axesData.map(a => `${a.x},${a.y}`).join(' ');
  }, [axesData]);

  const benchmarkPoints = useMemo(() => {
    if (axesData.length === 0) return '';
    return axesData.map(a => `${a.bx},${a.by}`).join(' ');
  }, [axesData]);

  // Concentric Grid Rings
  const gridLevels = [0.2, 0.4, 0.6, 0.8, 1.0];

  return (
    <div className="exam-readiness-cockpit animate-fade-in">
      {/* Top Toolbar */}
      <div className="summary-actions-toolbar card" style={{ marginBottom: '16px', padding: '12px 16px' }}>
        <div className="toolbar-left" style={{ display: 'flex', alignItems: 'center', gap: '10px', flexWrap: 'wrap' }}>
          <span className="badge badge-gold">
            <Gauge size={13} /> Bloom's Cognitive Radar &amp; Exam Readiness Cockpit
          </span>
          <span className="doc-source-label text-muted font-mono text-xs">
            Course Unit: <strong>{documentTitle || 'Notebook Syllabus'}</strong>
          </span>
          <span className="badge badge-navy text-xs" style={{ display: 'flex', alignItems: 'center', gap: '4px' }}>
            <ShieldCheck size={11} /> NEP 2020 Competency Assessment
          </span>
        </div>

        <div className="toolbar-right" style={{ display: 'flex', gap: '8px' }}>
          <button
            className="btn btn-gold btn-sm"
            onClick={loadAudit}
            disabled={isLoading}
            title="Recalculate cognitive mastery audit"
          >
            {isLoading ? <Loader2 size={14} className="animate-spin" /> : <RefreshCw size={14} />}
            <span>{isLoading ? 'Assessing...' : auditData ? 'Re-Audit' : 'Run Audit'}</span>
          </button>
        </div>
      </div>

      {/* Error Message */}
      {errorMsg && (
        <div className="card animate-fade-in" style={{ background: '#fef2f2', border: '1px solid #fecaca', color: '#991b1b', padding: '12px 16px', marginBottom: '16px', display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '12px' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <AlertCircle size={18} className="text-error" />
            <span style={{ fontSize: '0.85rem' }}>{errorMsg}</span>
          </div>
          <button className="btn btn-secondary btn-xs" onClick={loadAudit}>
            Retry
          </button>
        </div>
      )}

      {/* Loading State */}
      {isLoading && (
        <div className="studio-empty-state card animate-fade-in" style={{ padding: '48px 20px', textAlign: 'center' }}>
          <Loader2 size={40} className="text-gold animate-spin" style={{ margin: '0 auto 14px auto' }} />
          <h4 style={{ fontWeight: 700, color: 'var(--color-navy)', fontSize: '1.1rem' }}>
            Calculating Cognitive Competency Vector...
          </h4>
          <p className="text-muted text-sm" style={{ maxWidth: '440px', margin: '6px auto 0 auto' }}>
            Auditing syllabus topics across Bloom's Revised Taxonomy (Remembering, Understanding, Applying, Analyzing, Evaluating) for <strong>{documentTitle || 'your document'}</strong>.
          </p>
        </div>
      )}

      {/* Empty Initial State */}
      {!auditData && !isLoading && !errorMsg && (
        <div className="studio-empty-state card" style={{ padding: '48px 20px', textAlign: 'center' }}>
          <div style={{ width: '64px', height: '64px', borderRadius: '50%', background: 'linear-gradient(135deg, rgba(10,25,47,0.1), rgba(212,175,55,0.2))', display: 'flex', alignItems: 'center', justifyContent: 'center', margin: '0 auto 16px auto' }}>
            <Gauge size={32} className="text-gold" />
          </div>
          <h3 style={{ fontSize: '1.25rem', fontWeight: 800, color: 'var(--color-navy)' }}>
            Bloom's Cognitive Radar &amp; Exam Readiness Cockpit
          </h3>
          <p className="text-muted text-sm" style={{ maxWidth: '480px', margin: '8px auto 20px auto' }}>
            Synthesize an AI diagnostic evaluation of your course syllabus across <strong>Remembering, Understanding, Applying, Analyzing, and Evaluating</strong>. Predict your IIT Patna semester grade and generate a 1-click remediation action plan.
          </p>
          <button className="btn btn-gold btn-lg" onClick={loadAudit}>
            <Sparkles size={16} />
            <span>Generate Exam Readiness Audit</span>
          </button>
        </div>
      )}

      {/* Ready State */}
      {auditData && !isLoading && (
        <div className="cockpit-content-grid" style={{ display: 'flex', flexDirection: 'column', gap: '18px' }}>
          {/* Top Overview Row: Score Card & Bloom's Radar */}
          <div className="readiness-hero-card card" style={{ padding: '22px', background: 'linear-gradient(135deg, rgba(10,25,47,0.03) 0%, rgba(212,175,55,0.08) 100%)', border: '1.5px solid rgba(212,175,55,0.4)', borderRadius: '12px' }}>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', gap: '24px', alignItems: 'center' }}>
              
              {/* Left Column: Predicted Grade & Readiness Indices */}
              <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                  <div style={{ width: '48px', height: '48px', borderRadius: '50%', background: 'rgba(212,175,55,0.18)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                    <Award size={28} className="text-gold" />
                  </div>
                  <div>
                    <span className="text-muted text-xs font-mono" style={{ textTransform: 'uppercase', letterSpacing: '0.05em' }}>
                      IIT Patna Endsem Projection
                    </span>
                    <h2 style={{ margin: '2px 0 0 0', fontSize: '1.45rem', fontWeight: 800, color: 'var(--color-navy)' }}>
                      {auditData.predicted_grade}
                    </h2>
                  </div>
                </div>

                {/* Score Meters Grid */}
                <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '12px' }}>
                  <div style={{ background: '#ffffff', borderRadius: '8px', padding: '14px', border: '1px solid rgba(0,0,0,0.06)' }}>
                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '4px' }}>
                      <span style={{ fontSize: '0.72rem', textTransform: 'uppercase', fontWeight: 700, color: 'var(--color-text-muted)' }}>
                        Readiness Index
                      </span>
                      <Activity size={13} className="text-gold" />
                    </div>
                    <div style={{ fontSize: '1.6rem', fontWeight: 800, color: auditData.overall_readiness >= 80 ? '#059669' : '#b45309' }}>
                      {auditData.overall_readiness}%
                    </div>
                    <div style={{ fontSize: '0.72rem', color: 'var(--color-text-muted)', marginTop: '2px' }}>
                      {auditData.overall_readiness >= 80 ? '🌟 Honors Standard' : '🎯 Passing Benchmark'}
                    </div>
                  </div>

                  <div style={{ background: '#ffffff', borderRadius: '8px', padding: '14px', border: '1px solid rgba(0,0,0,0.06)' }}>
                    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '4px' }}>
                      <span style={{ fontSize: '0.72rem', textTransform: 'uppercase', fontWeight: 700, color: 'var(--color-text-muted)' }}>
                        Projected Marks
                      </span>
                      <Target size={13} className="text-gold" />
                    </div>
                    <div style={{ fontSize: '1.6rem', fontWeight: 800, color: 'var(--color-navy)' }}>
                      {auditData.projected_exam_range}
                    </div>
                    <div style={{ fontSize: '0.72rem', color: 'var(--color-text-muted)', marginTop: '2px' }}>
                      Based on syllabus weightage
                    </div>
                  </div>
                </div>

                {/* Cognitive Balance Insight Box */}
                <div style={{ background: '#ffffff', borderRadius: '8px', padding: '14px', border: '1px solid rgba(212,175,55,0.25)' }}>
                  <div style={{ fontSize: '0.74rem', fontWeight: 700, textTransform: 'uppercase', color: 'var(--color-navy)', display: 'flex', alignItems: 'center', gap: '6px', marginBottom: '6px' }}>
                    <Zap size={13} className="text-gold" />
                    Cognitive Psychometric Insight:
                  </div>
                  <p style={{ margin: 0, fontSize: '0.86rem', lineHeight: '1.5', color: 'var(--color-text-primary)' }}>
                    {auditData.cognitive_balance_insight}
                  </p>
                </div>
              </div>

              {/* Right Column: Interactive SVG Spider/Radar Chart */}
              <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center' }}>
                <div className="radar-chart-wrapper" style={{ position: 'relative' }}>
                  <svg width={RADAR.size} height={RADAR.size} viewBox={`0 0 ${RADAR.size} ${RADAR.size}`}>
                    <defs>
                      <radialGradient id="radarFill" cx="50%" cy="50%" r="50%">
                        <stop offset="0%" stopColor="rgba(212, 175, 55, 0.45)" />
                        <stop offset="100%" stopColor="rgba(10, 25, 47, 0.25)" />
                      </radialGradient>
                    </defs>

                    {/* Concentric Grid Pentagons */}
                    {gridLevels.map((lvl, lIdx) => {
                      const pts = axesData.map(a => {
                        const r = RADAR.radius * lvl;
                        const gx = RADAR.cx + r * Math.cos(a.angle);
                        const gy = RADAR.cy + r * Math.sin(a.angle);
                        return `${gx},${gy}`;
                      }).join(' ');

                      return (
                        <polygon
                          key={lIdx}
                          points={pts}
                          fill="none"
                          stroke="rgba(0,0,0,0.08)"
                          strokeWidth="1"
                          strokeDasharray={lvl === 0.6 ? '3 3' : 'none'}
                        />
                      );
                    })}

                    {/* Spokes / Axis Lines */}
                    {axesData.map((a, i) => {
                      const endX = RADAR.cx + RADAR.radius * Math.cos(a.angle);
                      const endY = RADAR.cy + RADAR.radius * Math.sin(a.angle);
                      return (
                        <line
                          key={i}
                          x1={RADAR.cx}
                          y1={RADAR.cy}
                          x2={endX}
                          y2={endY}
                          stroke="rgba(0,0,0,0.12)"
                          strokeWidth="1"
                        />
                      );
                    })}

                    {/* Baseline Passing Threshold (60%) */}
                    {benchmarkPoints && (
                      <polygon
                        points={benchmarkPoints}
                        fill="none"
                        stroke="#94a3b8"
                        strokeWidth="1.5"
                        strokeDasharray="4 4"
                      />
                    )}

                    {/* Student Actual Mastery Polygon */}
                    {polygonPoints && (
                      <polygon
                        points={polygonPoints}
                        fill="url(#radarFill)"
                        stroke="var(--color-navy)"
                        strokeWidth="2.5"
                        style={{ filter: 'drop-shadow(0 2px 8px rgba(212,175,55,0.35))' }}
                      />
                    )}

                    {/* Vertex Data Points */}
                    {axesData.map((a, i) => {
                      const isHovered = hoveredAxis === a.axis;
                      return (
                        <g key={i}>
                          <circle
                            cx={a.x}
                            cy={a.y}
                            r={isHovered ? 7 : 5}
                            fill={a.score >= 80 ? '#059669' : a.score >= 65 ? '#d4af37' : '#dc2626'}
                            stroke="#ffffff"
                            strokeWidth="2"
                            style={{ cursor: 'pointer', transition: 'r 0.15s ease' }}
                            onMouseEnter={() => setHoveredAxis(a.axis)}
                            onMouseLeave={() => setHoveredAxis(null)}
                          />
                          {/* Label around circumference */}
                          <text
                            x={a.lx}
                            y={a.ly + 4}
                            textAnchor="middle"
                            fontSize="11"
                            fontWeight="700"
                            fill={isHovered ? 'var(--color-gold)' : 'var(--color-navy)'}
                            style={{ cursor: 'pointer', userSelect: 'none' }}
                            onMouseEnter={() => setHoveredAxis(a.axis)}
                            onMouseLeave={() => setHoveredAxis(null)}
                          >
                            {a.axis}
                          </text>
                        </g>
                      );
                    })}
                  </svg>
                </div>

                {/* Radar Chart Legend */}
                <div style={{ display: 'flex', gap: '16px', alignItems: 'center', marginTop: '6px' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '6px', fontSize: '0.74rem' }}>
                    <span style={{ width: '12px', height: '12px', background: 'var(--color-navy)', borderRadius: '3px', display: 'inline-block' }} />
                    <span style={{ fontWeight: 600 }}>Your Cognitive Vector</span>
                  </div>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '6px', fontSize: '0.74rem', color: '#64748b' }}>
                    <span style={{ width: '14px', height: '2px', background: '#94a3b8', display: 'inline-block', borderTop: '1.5px dashed #94a3b8' }} />
                    <span>IITP Baseline (60%)</span>
                  </div>
                </div>
              </div>

            </div>
          </div>

          {/* Cognitive Competency Level Cards (Bloom's 5 Axes) */}
          <div className="card" style={{ padding: '20px' }}>
            <h3 style={{ margin: '0 0 14px 0', fontSize: '1.05rem', fontWeight: 700, color: 'var(--color-navy)', display: 'flex', alignItems: 'center', gap: '8px' }}>
              <Layers size={16} className="text-gold" />
              Bloom's Taxonomy Cognitive Breakdown
            </h3>

            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '12px' }}>
              {auditData.cognitive_axes.map((ax, idx) => {
                const isHovered = hoveredAxis === ax.axis;
                return (
                  <div
                    key={idx}
                    onMouseEnter={() => setHoveredAxis(ax.axis)}
                    onMouseLeave={() => setHoveredAxis(null)}
                    style={{
                      background: isHovered ? 'rgba(212,175,55,0.08)' : '#ffffff',
                      border: `1.5px solid ${isHovered ? 'var(--color-gold)' : 'rgba(0,0,0,0.07)'}`,
                      borderRadius: '8px',
                      padding: '12px',
                      transition: 'all 0.15s ease'
                    }}
                  >
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '4px' }}>
                      <span style={{ fontWeight: 700, fontSize: '0.88rem', color: 'var(--color-navy)' }}>
                        {ax.axis}
                      </span>
                      <span className="font-mono text-xs font-bold" style={{ color: ax.score >= 80 ? '#059669' : ax.score >= 65 ? '#b45309' : '#dc2626' }}>
                        {ax.score}%
                      </span>
                    </div>

                    <div style={{ width: '100%', height: '6px', background: '#f1f5f9', borderRadius: '3px', overflow: 'hidden', margin: '6px 0 8px 0' }}>
                      <div
                        style={{
                          width: `${ax.score}%`,
                          height: '100%',
                          background: ax.score >= 80 ? '#10b981' : ax.score >= 65 ? '#d4af37' : '#ef4444',
                          borderRadius: '3px',
                          transition: 'width 0.4s ease'
                        }}
                      />
                    </div>

                    <div style={{ fontSize: '0.72rem', fontWeight: 600, color: 'var(--color-text-muted)', textTransform: 'uppercase', marginBottom: '2px' }}>
                      Level: {ax.level}
                    </div>
                    <div style={{ fontSize: '0.78rem', color: 'var(--color-text-secondary)', lineHeight: '1.4' }}>
                      {ax.description}
                    </div>
                  </div>
                );
              })}
            </div>
          </div>

          {/* Syllabus Vulnerability Heatmap */}
          <div className="card" style={{ padding: '20px' }}>
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '8px', marginBottom: '14px' }}>
              <div>
                <h3 style={{ margin: 0, fontSize: '1.05rem', fontWeight: 700, color: 'var(--color-navy)', display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <AlertTriangle size={16} className="text-gold" />
                  Syllabus Topic Vulnerability &amp; Risk Heatmap
                </h3>
                <p className="text-muted text-xs" style={{ margin: '2px 0 0 0' }}>
                  Automated risk categorization identifying topics requiring remediation prior to exam
                </p>
              </div>

              <div style={{ display: 'flex', gap: '8px', fontSize: '0.72rem' }}>
                <span className="badge" style={{ background: '#fef2f2', color: '#dc2626', border: '1px solid #fecaca' }}>
                  ● High Risk (&lt;50%)
                </span>
                <span className="badge" style={{ background: '#fffbeb', color: '#b45309', border: '1px solid #fde68a' }}>
                  ● Moderate (50–74%)
                </span>
                <span className="badge" style={{ background: '#ecfdf5', color: '#059669', border: '1px solid #a7f3d0' }}>
                  ● Mastered (&ge;75%)
                </span>
              </div>
            </div>

            <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
              {auditData.topics.map((item, idx) => {
                const isHigh = item.risk_level === 'high' || item.mastery_score < 50;
                const isMed = item.risk_level === 'medium' || (item.mastery_score >= 50 && item.mastery_score < 75);

                const statusColor = isHigh ? '#dc2626' : isMed ? '#b45309' : '#059669';
                const statusBg = isHigh ? '#fef2f2' : isMed ? '#fffbeb' : '#ecfdf5';
                const statusBorder = isHigh ? '#fecaca' : isMed ? '#fde68a' : '#a7f3d0';

                return (
                  <div
                    key={idx}
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'space-between',
                      flexWrap: 'wrap',
                      gap: '12px',
                      background: statusBg,
                      border: `1px solid ${statusBorder}`,
                      borderRadius: '8px',
                      padding: '12px 16px'
                    }}
                  >
                    <div style={{ display: 'flex', alignItems: 'center', gap: '12px', flex: '1 1 300px' }}>
                      <div style={{ width: '38px', height: '38px', borderRadius: '50%', background: '#ffffff', display: 'flex', alignItems: 'center', justifyContent: 'center', fontWeight: 800, fontSize: '0.85rem', color: statusColor, flexShrink: 0 }}>
                        {item.mastery_score}%
                      </div>
                      <div>
                        <div style={{ fontWeight: 700, fontSize: '0.9rem', color: 'var(--color-navy)' }}>
                          {item.topic}
                        </div>
                        <div style={{ fontSize: '0.78rem', color: 'var(--color-text-secondary)', marginTop: '2px' }}>
                          {item.recommendation}
                        </div>
                      </div>
                    </div>

                    <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                      {item.page && (
                        <button
                          className="citation-badge"
                          onClick={() => onCitationClick?.({
                            docName: documentTitle,
                            page: item.page,
                            label: `${documentTitle}, Page ${item.page}`
                          })}
                          title="View verified source page in PDF reader"
                        >
                          <FileText size={11} />
                          <span>Page {item.page}</span>
                        </button>
                      )}

                      <span
                        className="badge"
                        style={{
                          fontSize: '0.72rem',
                          fontWeight: 700,
                          background: '#ffffff',
                          color: statusColor,
                          border: `1px solid ${statusBorder}`
                        }}
                      >
                        {item.status}
                      </span>
                    </div>
                  </div>
                );
              })}
            </div>
          </div>

          {/* 1-Click Adaptive Remediation Plan */}
          <div className="card" style={{ padding: '20px', background: 'linear-gradient(135deg, #ffffff 0%, rgba(212,175,55,0.06) 100%)', border: '1.5px solid rgba(212,175,55,0.3)' }}>
            <h3 style={{ margin: '0 0 10px 0', fontSize: '1.05rem', fontWeight: 700, color: 'var(--color-navy)', display: 'flex', alignItems: 'center', gap: '8px' }}>
              <TrendingUp size={16} className="text-gold" />
              1-Click Adaptive Remediation Plan ("Fix Weak Spots")
            </h3>
            <p className="text-muted text-xs" style={{ margin: '0 0 14px 0' }}>
              Targeted high-yield interventions to close identified knowledge gaps before the exam
            </p>

            <div style={{ display: 'flex', flexDirection: 'column', gap: '8px', marginBottom: '16px' }}>
              {auditData.remediation_steps.map((step, i) => (
                <div key={i} style={{ display: 'flex', alignItems: 'flex-start', gap: '8px', fontSize: '0.86rem', color: 'var(--color-navy)' }}>
                  <CheckCircle2 size={16} className="text-gold" style={{ flexShrink: 0, marginTop: '2px' }} />
                  <span>{step}</span>
                </div>
              ))}
            </div>

            <div style={{ display: 'flex', gap: '10px', flexWrap: 'wrap' }}>
              <button
                className="btn btn-gold btn-sm"
                onClick={() => onNavigateTab?.('quiz')}
                title="Jump to diagnostic quizzes"
              >
                <Target size={14} />
                <span>Drill Diagnostic Quizzes</span>
              </button>
              <button
                className="btn btn-secondary btn-sm"
                onClick={() => onNavigateTab?.('flashcards')}
                title="Jump to SRS flashcards"
              >
                <Layers size={14} />
                <span>Practice SRS Flashcards</span>
              </button>
              <button
                className="btn btn-secondary btn-sm"
                onClick={() => onNavigateTab?.('viva')}
                title="Simulate mock viva voce defense"
              >
                <Award size={14} />
                <span>Oral Defense Simulator</span>
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
