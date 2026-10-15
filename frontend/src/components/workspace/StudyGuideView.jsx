import React from 'react';
import { BookOpen, CheckSquare, Target, Printer } from 'lucide-react';

export default function StudyGuideView({ studyGuide, notebookTitle }) {
  if (!studyGuide) {
    return (
      <div className="studio-empty-state">
        <BookOpen size={36} className="text-muted" />
        <p>No formal study guide generated for this module yet.</p>
      </div>
    );
  }

  const handlePrint = () => {
    window.print();
  };

  return (
    <div className="study-guide-container animate-fade-in">
      <div className="guide-header-bar">
        <div>
          <span className="badge badge-navy">Comprehensive Study Guide</span>
          <h3 className="guide-main-title">{studyGuide.title || notebookTitle}</h3>
          <p className="guide-target-exam text-muted text-xs">
            Target Milestone: <strong>{studyGuide.targetExam || 'Semester Examination'}</strong>
          </p>
        </div>
        <div className="guide-actions">
          <button className="btn btn-secondary btn-sm" onClick={handlePrint} title="Print study guide">
            <Printer size={14} />
            <span>Print</span>
          </button>
        </div>
      </div>

      {/* Units List */}
      <div className="guide-units-list">
        {studyGuide.units?.map((unit) => (
          <div key={unit.unitNumber} className="unit-card card">
            <div className="unit-header-row">
              <div className="unit-title-group">
                <span className="unit-number-pill">Unit {unit.unitNumber}</span>
                <h4 className="unit-name">{unit.unitName}</h4>
              </div>
              <span className="badge badge-gold font-mono">{unit.weightage}</span>
            </div>

            {/* Topics Checklist */}
            <div className="unit-section">
              <h5 className="unit-section-title">
                <Target size={14} className="text-navy" />
                <span>Core Competency Topics</span>
              </h5>
              <ul className="unit-topic-checklist">
                {unit.topics?.map((topic, tIdx) => (
                  <li key={tIdx} className="unit-topic-item">
                    <span className="topic-checkbox">✓</span>
                    <span>{topic}</span>
                  </li>
                ))}
              </ul>
            </div>

            {/* Must Solve Problems */}
            {unit.mustSolveProblems && unit.mustSolveProblems.length > 0 && (
              <div className="unit-section must-solve-section">
                <h5 className="unit-section-title">
                  <CheckSquare size={14} className="text-gold" />
                  <span>Must-Solve Analytical Problems</span>
                </h5>
                <div className="problems-list">
                  {unit.mustSolveProblems.map((prob, pIdx) => (
                    <div key={pIdx} className="problem-box">
                      <span className="problem-idx">Problem {pIdx + 1}:</span>
                      <p className="problem-text font-mono text-sm">{prob}</p>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
