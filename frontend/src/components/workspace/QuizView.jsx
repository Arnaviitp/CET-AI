import React, { useState, useEffect } from 'react';
import { 
  CheckCircle2, 
  XCircle, 
  HelpCircle, 
  RotateCcw, 
  Award, 
  ChevronRight, 
  ChevronLeft, 
  FileText, 
  Sparkles, 
  RefreshCw, 
  Loader2, 
  AlertCircle,
  Clock,
  Filter,
  BarChart3
} from 'lucide-react';
import { generateDiagnosticQuiz } from '../../services/api';

export default function QuizView({ 
  quizzes = [], 
  onCitationClick, 
  notebookId, 
  documentId, 
  documentTitle, 
  onSaveQuizzes 
}) {
  const [currentIndex, setCurrentIndex] = useState(0);
  const [selectedAnswers, setSelectedAnswers] = useState({}); // { [questionIndex]: optionIndex }
  const [selectedNumQuestions, setSelectedNumQuestions] = useState(5);
  const [isLoading, setIsLoading] = useState(false);
  const [errorMsg, setErrorMsg] = useState(null);

  // Timed Exam Simulation state
  const [timerMinutes, setTimerMinutes] = useState(0); // 0 = off, 5, 10, 15
  const [secondsRemaining, setSecondsRemaining] = useState(0);
  const [isTimerRunning, setIsTimerRunning] = useState(false);
  const [isExamCompleted, setIsExamCompleted] = useState(false);
  const [isReviewingMissed, setIsReviewingMissed] = useState(false);

  // Timer countdown hook
  useEffect(() => {
    if (!isTimerRunning || secondsRemaining <= 0) return;

    const interval = setInterval(() => {
      setSecondsRemaining(prev => {
        if (prev <= 1) {
          setIsTimerRunning(false);
          setIsExamCompleted(true);
          return 0;
        }
        return prev - 1;
      });
    }, 1000);
    return () => clearInterval(interval);
  }, [isTimerRunning, secondsRemaining]);

  const handleStartTimer = (mins) => {
    setTimerMinutes(mins);
    if (mins > 0) {
      setSecondsRemaining(mins * 60);
      setIsTimerRunning(true);
    } else {
      setSecondsRemaining(0);
      setIsTimerRunning(false);
    }
    setIsExamCompleted(false);
  };

  const handleGenerate = async (numToGenerate = selectedNumQuestions) => {
    if (!notebookId) return;
    setIsLoading(true);
    setErrorMsg(null);

    try {
      const result = await generateDiagnosticQuiz(notebookId, documentId, numToGenerate);
      if (onSaveQuizzes && result.quizzes) {
        onSaveQuizzes(result.quizzes);
        setSelectedAnswers({});
        setCurrentIndex(0);
        setIsExamCompleted(false);
        setIsReviewingMissed(false);
        if (timerMinutes > 0) {
          setSecondsRemaining(timerMinutes * 60);
          setIsTimerRunning(true);
        }
      }
    } catch (err) {
      setErrorMsg(err.message || "Failed to generate diagnostic quiz.");
    } finally {
      setIsLoading(false);
    }
  };

  const handleResetQuiz = () => {
    setSelectedAnswers({});
    setCurrentIndex(0);
    setIsExamCompleted(false);
    setIsReviewingMissed(false);
    if (timerMinutes > 0) {
      setSecondsRemaining(timerMinutes * 60);
      setIsTimerRunning(true);
    }
  };

  const safeQuizzes = Array.isArray(quizzes) ? quizzes : [];
  
  // Calculate missed questions for targeted review
  const missedIndices = safeQuizzes
    .map((q, idx) => ({ q, idx }))
    .filter(({ q, idx }) => {
      const ans = selectedAnswers[idx];
      return ans !== undefined && ans !== q.correctAnswer;
    })
    .map(item => item.idx);

  // Active quiz pool (either all quizzes or only missed)
  const activeDeck = isReviewingMissed
    ? safeQuizzes.filter((_, idx) => missedIndices.includes(idx))
    : safeQuizzes;

  const totalQuestions = safeQuizzes.length;
  const answeredCount = Object.keys(selectedAnswers).length;
  
  const correctCount = Object.entries(selectedAnswers).reduce((acc, [qIdx, ansIdx]) => {
    return ansIdx === safeQuizzes[parseInt(qIdx, 10)]?.correctAnswer ? acc + 1 : acc;
  }, 0);

  const percentage = totalQuestions > 0 ? Math.round((correctCount / totalQuestions) * 100) : 0;
  const liveAccuracy = answeredCount > 0 ? Math.round((correctCount / answeredCount) * 100) : 0;
  const safeIndex = Math.min(currentIndex, Math.max(0, activeDeck.length - 1));
  
  const currentQuestion = isReviewingMissed
    ? activeDeck[safeIndex] || null
    : safeQuizzes[safeIndex] || null;

  // Real question index in global quiz list
  const realQuestionIndex = isReviewingMissed
    ? missedIndices[safeIndex] ?? 0
    : safeIndex;

  const isCurrentAnswered = currentQuestion && selectedAnswers[realQuestionIndex] !== undefined;
  const selectedOptionIdx = selectedAnswers[realQuestionIndex];
  const isCurrentCorrect = isCurrentAnswered && selectedOptionIdx === currentQuestion.correctAnswer;

  const handleSelectOption = (optIdx) => {
    if (isCurrentAnswered || isExamCompleted) return;
    setSelectedAnswers(prev => {
      const next = {
        ...prev,
        [realQuestionIndex]: optIdx
      };
      // Check if all answered
      if (Object.keys(next).length === totalQuestions) {
        setIsExamCompleted(true);
        setIsTimerRunning(false);
      }
      return next;
    });
  };

  const formatTimer = (totalSec) => {
    const mins = Math.floor(totalSec / 60);
    const secs = totalSec % 60;
    return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
  };

  return (
    <div className="quiz-view-container animate-fade-in">
      {/* Top Controls Bar */}
      <div className="summary-actions-toolbar card" style={{ marginBottom: '16px', padding: '12px 16px' }}>
        <div className="toolbar-left" style={{ display: 'flex', alignItems: 'center', gap: '10px', flexWrap: 'wrap' }}>
          <span className="badge badge-gold">
            <Sparkles size={13} /> AI Diagnostic Quiz Studio
          </span>
          <span className="doc-source-label text-muted font-mono text-xs">
            Source: <strong>{documentTitle || 'Notebook Materials'}</strong>
          </span>
          <div className="summary-length-selector" style={{ display: 'inline-flex', gap: '4px', background: 'rgba(0,0,0,0.04)', padding: '2px', borderRadius: '6px' }}>
            {[5, 10, 15].map((count) => (
              <button
                key={count}
                className={`btn btn-xs ${selectedNumQuestions === count ? 'btn-navy' : 'btn-ghost'}`}
                style={{ fontSize: '0.72rem', padding: '2px 8px' }}
                onClick={() => {
                  setSelectedNumQuestions(count);
                  if (safeQuizzes.length > 0) {
                    handleGenerate(count);
                  }
                }}
                disabled={isLoading}
              >
                {count} MCQs
              </button>
            ))}
          </div>

          {/* Timed Exam Simulation Selector */}
          <div className="quiz-timer-selector" style={{ display: 'inline-flex', alignItems: 'center', gap: '6px', background: 'rgba(0,0,0,0.04)', padding: '2px 6px', borderRadius: '6px' }}>
            <span className="text-muted text-xs" style={{ display: 'flex', alignItems: 'center', gap: '3px' }}>
              <Clock size={11} /> Exam Timer:
            </span>
            {[
              { label: 'Off', val: 0 },
              { label: '5m', val: 5 },
              { label: '10m', val: 10 },
              { label: '15m', val: 15 }
            ].map((t) => (
              <button
                key={t.val}
                className={`btn btn-xs ${timerMinutes === t.val ? 'btn-gold' : 'btn-ghost'}`}
                style={{ fontSize: '0.70rem', padding: '2px 6px' }}
                onClick={() => handleStartTimer(t.val)}
                disabled={isLoading}
              >
                {t.label}
              </button>
            ))}
          </div>

          {isTimerRunning && (
            <div className={`timer-live-badge ${secondsRemaining < 60 ? 'urgent' : ''}`}>
              <Clock size={12} className={secondsRemaining < 60 ? 'animate-pulse' : ''} />
              <span>{formatTimer(secondsRemaining)} remaining</span>
            </div>
          )}
        </div>

        <div className="toolbar-right" style={{ display: 'flex', gap: '8px' }}>
          <button 
            className="btn btn-gold btn-sm" 
            onClick={() => handleGenerate(selectedNumQuestions)}
            disabled={isLoading}
            title="Generate diagnostic quiz from uploaded PDF"
          >
            {isLoading ? <Loader2 size={14} className="animate-spin" /> : <RefreshCw size={14} />}
            <span>{isLoading ? 'Synthesizing...' : safeQuizzes.length > 0 ? 'New Quiz' : 'Generate Quiz'}</span>
          </button>
        </div>
      </div>

      {/* Error Banner */}
      {errorMsg && (
        <div className="card animate-fade-in" style={{ background: '#fef2f2', border: '1px solid #fecaca', color: '#991b1b', padding: '12px 16px', marginBottom: '16px', display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '12px' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <AlertCircle size={18} className="text-error" />
            <span style={{ fontSize: '0.85rem' }}>{errorMsg}</span>
          </div>
          <button className="btn btn-secondary btn-xs" onClick={() => handleGenerate(selectedNumQuestions)}>
            Retry
          </button>
        </div>
      )}

      {/* Loading State */}
      {isLoading && (
        <div className="studio-empty-state card animate-fade-in" style={{ padding: '40px 20px', textAlign: 'center' }}>
          <Loader2 size={36} className="text-gold animate-spin" style={{ margin: '0 auto 12px auto' }} />
          <h4 style={{ fontWeight: 600, color: 'var(--color-navy)' }}>Generating Diagnostic Questions...</h4>
          <p className="text-muted text-sm" style={{ maxWidth: '420px', margin: '4px auto 0 auto' }}>
            Formulating {selectedNumQuestions} multi-choice questions with 4 distinct options and source citations grounded in <strong>{documentTitle || 'your document'}</strong>.
          </p>
        </div>
      )}

      {/* Empty State */}
      {!isLoading && safeQuizzes.length === 0 && !errorMsg && (
        <div className="studio-empty-state card" style={{ padding: '48px 20px', textAlign: 'center' }}>
          <HelpCircle size={44} className="text-muted" style={{ margin: '0 auto 12px auto' }} />
          <h3 style={{ fontSize: '1.1rem', fontWeight: 600, color: 'var(--color-navy)' }}>
            No Quiz Generated Yet
          </h3>
          <p className="text-muted text-sm" style={{ maxWidth: '440px', margin: '6px auto 16px auto' }}>
            Test your comprehension of <strong>{documentTitle || 'this material'}</strong> with AI-generated multiple-choice questions, instant scoring, and page-by-page citations.
          </p>
          <div style={{ display: 'flex', gap: '8px', justifyContent: 'center' }}>
            <button className="btn btn-gold" onClick={() => handleGenerate(selectedNumQuestions)}>
              <Sparkles size={16} />
              <span>Generate {selectedNumQuestions}-Question Quiz</span>
            </button>
          </div>
        </div>
      )}

      {/* Active Quiz Content */}
      {!isLoading && safeQuizzes.length > 0 && currentQuestion && (
        <>
          {/* Scorecard Modal / Completion Overview */}
          {isExamCompleted && (
            <div className="card quiz-scorecard-card animate-fade-in" style={{ background: 'linear-gradient(135deg, rgba(10, 25, 47, 0.03) 0%, rgba(212, 175, 55, 0.08) 100%)', border: '1px solid rgba(212, 175, 55, 0.35)', padding: '20px', marginBottom: '16px', borderRadius: '12px' }}>
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '12px', marginBottom: '16px' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
                  <div style={{ width: '44px', height: '44px', borderRadius: '50%', background: 'rgba(212, 175, 55, 0.15)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                    <Award size={24} className="text-gold" />
                  </div>
                  <div>
                    <h3 style={{ margin: 0, fontSize: '1.1rem', fontWeight: 700, color: 'var(--color-navy, #0a192f)' }}>
                      Exam Scorecard &amp; Diagnostic Breakdown
                    </h3>
                    <p className="text-muted text-xs" style={{ margin: '2px 0 0 0' }}>
                      Academic assessment grounded in <strong>{documentTitle || 'Notebook Material'}</strong>
                    </p>
                  </div>
                </div>
                <span className="badge" style={{ 
                  padding: '6px 14px', 
                  fontSize: '0.8rem', 
                  fontWeight: 700,
                  background: percentage >= 80 ? 'rgba(16, 185, 129, 0.15)' : percentage >= 60 ? 'rgba(212, 175, 55, 0.2)' : 'rgba(239, 68, 68, 0.15)',
                  color: percentage >= 80 ? '#059669' : percentage >= 60 ? '#b45309' : '#dc2626',
                  border: '1px solid currentColor',
                  borderRadius: '20px'
                }}>
                  {percentage >= 80 ? '🌟 IITP Distinction' : percentage >= 60 ? '🎯 IITP Proficient' : '📚 Review Recommended'}
                </span>
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(130px, 1fr))', gap: '12px', marginBottom: '16px' }}>
                <div style={{ background: '#fff', border: '1px solid rgba(0,0,0,0.06)', borderRadius: '8px', padding: '12px', textAlign: 'center' }}>
                  <span style={{ fontSize: '0.72rem', textTransform: 'uppercase', color: 'var(--color-text-muted)', fontWeight: 600 }}>Score</span>
                  <div style={{ fontSize: '1.4rem', fontWeight: 800, color: 'var(--color-navy)', marginTop: '2px' }}>{correctCount} / {totalQuestions}</div>
                </div>
                <div style={{ background: '#fff', border: '1px solid rgba(0,0,0,0.06)', borderRadius: '8px', padding: '12px', textAlign: 'center' }}>
                  <span style={{ fontSize: '0.72rem', textTransform: 'uppercase', color: 'var(--color-text-muted)', fontWeight: 600 }}>Accuracy</span>
                  <div style={{ fontSize: '1.4rem', fontWeight: 800, color: percentage >= 70 ? '#059669' : '#b45309', marginTop: '2px' }}>{percentage}%</div>
                </div>
                <div style={{ background: '#fff', border: '1px solid rgba(0,0,0,0.06)', borderRadius: '8px', padding: '12px', textAlign: 'center' }}>
                  <span style={{ fontSize: '0.72rem', textTransform: 'uppercase', color: 'var(--color-text-muted)', fontWeight: 600 }}>Missed</span>
                  <div style={{ fontSize: '1.4rem', fontWeight: 800, color: missedIndices.length > 0 ? '#dc2626' : '#059669', marginTop: '2px' }}>{missedIndices.length}</div>
                </div>
              </div>

              <div style={{ display: 'flex', gap: '10px', flexWrap: 'wrap' }}>
                {missedIndices.length > 0 && !isReviewingMissed && (
                  <button 
                    className="btn btn-gold btn-sm"
                    onClick={() => {
                      setIsReviewingMissed(true);
                      setCurrentIndex(0);
                    }}
                  >
                    <Filter size={14} />
                    <span>Drill {missedIndices.length} Missed Question{missedIndices.length > 1 ? 's' : ''}</span>
                  </button>
                )}
                <button className="btn btn-secondary btn-sm" onClick={handleResetQuiz}>
                  <RotateCcw size={14} />
                  <span>Retake Full Exam</span>
                </button>
                <button className="btn btn-ghost btn-sm" onClick={() => setIsExamCompleted(false)}>
                  Review Details Below
                </button>
              </div>
            </div>
          )}

          {/* Missed Drill Active Banner */}
          {isReviewingMissed && (
            <div className="card missed-drill-banner animate-fade-in" style={{ background: '#fffbeb', border: '1px solid #fde68a', padding: '10px 16px', marginBottom: '14px', display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '10px' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px', color: '#92400e', fontSize: '0.86rem', fontWeight: 600 }}>
                <Filter size={15} />
                <span>Focused Practice: Drilling <strong>{missedIndices.length} Missed Question{missedIndices.length > 1 ? 's' : ''}</strong></span>
              </div>
              <button 
                className="btn btn-secondary btn-xs"
                onClick={() => {
                  setIsReviewingMissed(false);
                  setCurrentIndex(0);
                }}
              >
                Return to Full Exam
              </button>
            </div>
          )}

          {/* Quiz Progress & Score Top Bar */}
          <div className="quiz-top-bar card">
            <div className="quiz-top-left">
              <span className="quiz-counter-text font-bold">
                Question {safeIndex + 1} of {activeDeck.length}
                {isReviewingMissed && <span className="text-muted text-xs font-normal" style={{ marginLeft: '6px' }}>(Drill Mode)</span>}
              </span>
              <div className="quiz-progress-track">
                <div 
                  className="quiz-progress-bar"
                  style={{ width: `${((safeIndex + 1) / activeDeck.length) * 100}%` }}
                ></div>
              </div>
            </div>

            <div className="quiz-top-right">
              <div className="score-badge">
                <Award size={15} className="text-gold" />
                <span className="font-mono">
                  Score: <strong>{correctCount}</strong>/{answeredCount} ({liveAccuracy}%)
                </span>
              </div>
              {answeredCount > 0 && (
                <button 
                  className={`btn btn-xs ${isExamCompleted ? 'btn-gold' : 'btn-secondary'}`}
                  onClick={() => setIsExamCompleted(prev => !prev)}
                  title="Toggle exam summary scorecard"
                  style={{ display: 'flex', alignItems: 'center', gap: '4px' }}
                >
                  <BarChart3 size={13} />
                  <span>Scorecard</span>
                </button>
              )}
              <button 
                className="btn btn-ghost btn-sm" 
                onClick={handleResetQuiz}
                title="Reset and retake quiz"
              >
                <RotateCcw size={14} />
                <span className="hide-on-mobile">Reset</span>
              </button>
            </div>
          </div>

          {/* Question Selector Pills */}
          <div className="quiz-nav-pills">
            {(isReviewingMissed ? missedIndices : safeQuizzes.map((_, i) => i)).map((targetIdx, displayIdx) => {
              const isAnswered = selectedAnswers[targetIdx] !== undefined;
              const isCorrect = isAnswered && selectedAnswers[targetIdx] === safeQuizzes[targetIdx].correctAnswer;
              let statusClass = 'unanswered';
              if (isAnswered) {
                statusClass = isCorrect ? 'correct' : 'incorrect';
              }
              if (safeIndex === displayIdx) {
                statusClass += ' active-pill';
              }

              return (
                <button
                  key={targetIdx}
                  className={`quiz-pill-btn ${statusClass}`}
                  onClick={() => setCurrentIndex(displayIdx)}
                >
                  {displayIdx + 1}
                </button>
              );
            })}
          </div>

          {/* Question Card */}
          <div className="quiz-question-card card">
            <div className="question-text-box">
              <h3 className="question-title-text">{currentQuestion.question}</h3>
            </div>

            {/* Options List */}
            <div className="quiz-options-list">
              {currentQuestion.options.map((option, optIdx) => {
                const isSelected = selectedOptionIdx === optIdx;
                const isAnswerKey = currentQuestion.correctAnswer === optIdx;

                let optionClass = 'option-neutral';
                if (isCurrentAnswered) {
                  if (isSelected) {
                    optionClass = isCurrentCorrect ? 'option-correct' : 'option-incorrect';
                  } else if (isAnswerKey) {
                    optionClass = 'option-highlight-correct';
                  }
                }

                return (
                  <button
                    key={optIdx}
                    className={`quiz-option-btn ${optionClass}`}
                    onClick={() => handleSelectOption(optIdx)}
                    disabled={isCurrentAnswered}
                  >
                    <div className="option-marker">
                      {isCurrentAnswered && isSelected && isCurrentCorrect && (
                        <CheckCircle2 size={18} className="text-success" />
                      )}
                      {isCurrentAnswered && isSelected && !isCurrentCorrect && (
                        <XCircle size={18} className="text-error" />
                      )}
                      {(!isCurrentAnswered || (!isSelected && !isAnswerKey)) && (
                        <span className="option-letter">{String.fromCharCode(65 + optIdx)}</span>
                      )}
                      {isCurrentAnswered && !isSelected && isAnswerKey && (
                        <CheckCircle2 size={18} className="text-success" />
                      )}
                    </div>
                    <span className="option-text">{option}</span>
                  </button>
                );
              })}
            </div>

            {/* Post-Answer Explanation Box */}
            {isCurrentAnswered && (
              <div className={`quiz-explanation-card animate-fade-in ${isCurrentCorrect ? 'exp-correct' : 'exp-incorrect'}`}>
                <div className="exp-header">
                  {isCurrentCorrect ? (
                    <>
                      <CheckCircle2 size={18} className="text-success" />
                      <strong>Correct Answer!</strong>
                    </>
                  ) : (
                    <>
                      <XCircle size={18} className="text-error" />
                      <strong>Incorrect Selection</strong>
                    </>
                  )}
                </div>
                <p className="exp-text">{currentQuestion.explanation}</p>
                {currentQuestion.sourceCitation && (
                  <div className="exp-citation-row">
                    <span className="text-muted text-xs">Verified Source:</span>
                    <button
                      className="citation-badge"
                      onClick={() => {
                        const match = currentQuestion.sourceCitation.match(/Page\s*(\d+)/i);
                        const pageNum = match ? parseInt(match[1], 10) : 1;
                        onCitationClick?.({
                          docName: currentQuestion.sourceCitation.split(',')[0],
                          page: pageNum,
                          label: currentQuestion.sourceCitation
                        });
                      }}
                      title="Highlight this source page in the document preview"
                    >
                      <FileText size={11} />
                      <span>{currentQuestion.sourceCitation}</span>
                    </button>
                  </div>
                )}
              </div>
            )}

            {/* Navigation Buttons */}
            <div className="quiz-card-footer">
              <button
                className="btn btn-secondary btn-sm"
                onClick={() => setCurrentIndex(prev => Math.max(Math.min(prev, activeDeck.length - 1) - 1, 0))}
                disabled={safeIndex === 0}
              >
                <ChevronLeft size={16} />
                <span>Previous</span>
              </button>

              <span className="text-muted text-xs font-mono">
                {answeredCount} of {totalQuestions} Answered
              </span>

              <button
                className="btn btn-gold btn-sm"
                onClick={() => setCurrentIndex(prev => Math.min(prev + 1, activeDeck.length - 1))}
                disabled={safeIndex >= activeDeck.length - 1}
              >
                <span>Next Question</span>
                <ChevronRight size={16} />
              </button>
            </div>
          </div>
        </>
      )}
    </div>
  );
}
