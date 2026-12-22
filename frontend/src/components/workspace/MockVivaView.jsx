import React, { useState, useEffect, useRef } from 'react';
import {
  Award,
  Volume2,
  VolumeX,
  Mic,
  MicOff,
  Send,
  RotateCcw,
  Sparkles,
  Loader2,
  AlertCircle,
  FileText,
  ChevronRight,
  TrendingUp,
  Brain,
  MessageSquare
} from 'lucide-react';
import { generateVivaQuestion, evaluateVivaAnswer } from '../../services/api';

export default function MockVivaView({
  notebookId,
  documentId,
  documentTitle,
  onCitationClick
}) {
  const [turnNumber, setTurnNumber] = useState(1);
  const [currentQuestionData, setCurrentQuestionData] = useState(null);
  const [studentAnswer, setStudentAnswer] = useState('');
  const [isGeneratingQuestion, setIsGeneratingQuestion] = useState(false);
  const [isEvaluating, setIsEvaluating] = useState(false);
  const [latestEvaluation, setLatestEvaluation] = useState(null);
  const [turnHistory, setTurnHistory] = useState([]);
  const [errorMsg, setErrorMsg] = useState(null);

  // Audio speech synthesis state
  const [isSpeaking, setIsSpeaking] = useState(false);

  // Speech-to-text recognition state
  const [isListening, setIsListening] = useState(false);
  const recognitionRef = useRef(null);

  const formatRubricScore = (val) => {
    const num = Number(val);
    if (Number.isNaN(num)) return '—';
    return num <= 10 ? `${num.toFixed(1)} / 10` : `${Math.round(num)}%`;
  };

  const isHighRubricScore = (val) => {
    const num = Number(val);
    if (Number.isNaN(num)) return false;
    return num <= 10 ? num >= 8.0 : num >= 80;
  };

  // Initialize Speech Recognition if supported
  useEffect(() => {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (SpeechRecognition) {
      const recognition = new SpeechRecognition();
      recognition.continuous = true;
      recognition.interimResults = false;
      recognition.lang = 'en-US';

      recognition.onresult = (event) => {
        let finalTranscript = '';
        for (let i = event.resultIndex; i < event.results.length; i++) {
          if (event.results[i].isFinal) {
            finalTranscript += event.results[i][0].transcript;
          }
        }
        if (finalTranscript.trim()) {
          setStudentAnswer(prev => prev + (prev.endsWith(' ') || prev === '' ? '' : ' ') + finalTranscript.trim());
        }
      };

      recognition.onerror = () => {
        setIsListening(false);
      };

      recognition.onend = () => {
        setIsListening(false);
      };

      recognitionRef.current = recognition;
    }

    return () => {
      try {
        recognitionRef.current?.stop();
      } catch {}
      if ('speechSynthesis' in window) {
        window.speechSynthesis.cancel();
      }
    };
  }, []);

  const toggleListening = () => {
    if (!recognitionRef.current) {
      alert("Speech recognition is not supported in this browser. Please type your response.");
      return;
    }
    if (isListening) {
      recognitionRef.current.stop();
      setIsListening(false);
    } else {
      try {
        recognitionRef.current.start();
        setIsListening(true);
      } catch (err) {
        console.warn("Could not start speech recognition:", err);
      }
    }
  };

  // Text-to-speech for Dr. Verma
  const handleSpeakQuestion = (text) => {
    if (!('speechSynthesis' in window)) return;

    if (isSpeaking) {
      window.speechSynthesis.cancel();
      setIsSpeaking(false);
      return;
    }

    window.speechSynthesis.cancel();
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.rate = 0.95;
    utterance.pitch = 0.92; // Slightly deeper academic mentor pitch

    utterance.onend = () => setIsSpeaking(false);
    utterance.onerror = () => setIsSpeaking(false);

    setIsSpeaking(true);
    window.speechSynthesis.speak(utterance);
  };

  // Fetch initial or follow-up question
  const fetchQuestion = async (previousTurnsData = turnHistory) => {
    if (!notebookId) return;
    setIsGeneratingQuestion(true);
    setErrorMsg(null);
    setLatestEvaluation(null);
    setStudentAnswer('');

    try {
      const res = await generateVivaQuestion(notebookId, documentId, previousTurnsData);
      setCurrentQuestionData(res);
      setTurnNumber(res.turn_number || previousTurnsData.length + 1);
    } catch (err) {
      setErrorMsg(err.message || 'Failed to generate viva question.');
    } finally {
      setIsGeneratingQuestion(false);
    }
  };

  // Submit student answer for formal rubric evaluation
  const handleSubmitAnswer = async () => {
    if (!studentAnswer.trim() || !currentQuestionData || !notebookId) return;
    if (isListening && recognitionRef.current) {
      recognitionRef.current.stop();
      setIsListening(false);
    }

    setIsEvaluating(true);
    setErrorMsg(null);

    try {
      const evalRes = await evaluateVivaAnswer(
        notebookId,
        documentId,
        currentQuestionData.question,
        studentAnswer.trim(),
        currentQuestionData.target_points || [],
        turnNumber
      );

      setLatestEvaluation(evalRes);

      // Add to turn history with fields expected by backend prompt context
      const completedTurn = {
        turn: turnNumber,
        turn_number: turnNumber,
        question: currentQuestionData.question,
        student_answer: studentAnswer.trim(),
        feedback: evalRes.feedback || evalRes.critique || '',
        evaluation: evalRes
      };
      setTurnHistory(prev => [...prev, completedTurn]);
    } catch (err) {
      setErrorMsg(err.message || 'Failed to evaluate viva response.');
    } finally {
      setIsEvaluating(false);
    }
  };

  const handleResetSession = () => {
    if (window.speechSynthesis) window.speechSynthesis.cancel();
    setIsSpeaking(false);
    if (isListening && recognitionRef.current) {
      recognitionRef.current.stop();
      setIsListening(false);
    }
    setTurnNumber(1);
    setCurrentQuestionData(null);
    setStudentAnswer('');
    setLatestEvaluation(null);
    setTurnHistory([]);
    setErrorMsg(null);
  };

  return (
    <div className="viva-simulator-container animate-fade-in">
      {/* Top Controls & Header */}
      <div className="summary-actions-toolbar card" style={{ marginBottom: '16px', padding: '12px 16px' }}>
        <div className="toolbar-left" style={{ display: 'flex', alignItems: 'center', gap: '10px', flexWrap: 'wrap' }}>
          <span className="badge badge-gold">
            <Award size={13} /> Mock Viva Voce Oral Defense
          </span>
          <span className="doc-source-label text-muted font-mono text-xs">
            Topic: <strong>{documentTitle || 'Notebook Syllabus'}</strong>
          </span>
          {turnHistory.length > 0 && (
            <span className="badge badge-navy font-mono text-xs">
              Turn {turnNumber} of Defense
            </span>
          )}
        </div>

        <div className="toolbar-right" style={{ display: 'flex', gap: '8px' }}>
          {currentQuestionData && (
            <button className="btn btn-ghost btn-sm" onClick={handleResetSession} title="Restart defense session">
              <RotateCcw size={14} />
              <span className="hide-on-mobile">Restart</span>
            </button>
          )}
        </div>
      </div>

      {/* Error Banner */}
      {errorMsg && (
        <div className="card animate-fade-in" style={{ background: '#fef2f2', border: '1px solid #fecaca', color: '#991b1b', padding: '12px 16px', marginBottom: '16px', display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '12px' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <AlertCircle size={18} className="text-error" />
            <span style={{ fontSize: '0.85rem' }}>{errorMsg}</span>
          </div>
          <button className="btn btn-secondary btn-xs" onClick={() => fetchQuestion(turnHistory)}>
            Retry
          </button>
        </div>
      )}

      {/* Initial Empty State */}
      {!currentQuestionData && !isGeneratingQuestion && (
        <div className="studio-empty-state card" style={{ padding: '44px 20px', textAlign: 'center' }}>
          <div style={{ width: '64px', height: '64px', borderRadius: '50%', background: 'linear-gradient(135deg, rgba(10,25,47,0.1), rgba(212,175,55,0.2))', display: 'flex', alignItems: 'center', justifyContent: 'center', margin: '0 auto 16px auto' }}>
            <Brain size={32} className="text-gold" />
          </div>
          <h3 style={{ fontSize: '1.2rem', fontWeight: 700, color: 'var(--color-navy)' }}>
            Oral Defense &amp; Viva Voce Simulator
          </h3>
          <p className="text-muted text-sm" style={{ maxWidth: '460px', margin: '8px auto 20px auto' }}>
            Defend your understanding before <strong>Dr. Alok Verma</strong> (CET Academic Mentor). Receive oral inquiries, formulate scholarly arguments, and get assessed on Correctness, Academic Depth, and Clarity.
          </p>
          <button className="btn btn-gold btn-lg" onClick={() => fetchQuestion([])}>
            <Sparkles size={16} />
            <span>Begin Oral Defense Session</span>
          </button>
        </div>
      )}

      {/* Question Generation Loading State */}
      {isGeneratingQuestion && (
        <div className="studio-empty-state card animate-fade-in" style={{ padding: '44px 20px', textAlign: 'center' }}>
          <Loader2 size={36} className="text-gold animate-spin" style={{ margin: '0 auto 12px auto' }} />
          <h4 style={{ fontWeight: 600, color: 'var(--color-navy)' }}>Formulating Defense Inquiries...</h4>
          <p className="text-muted text-sm" style={{ maxWidth: '400px', margin: '4px auto 0 auto' }}>
            Dr. Alok Verma is reviewing <strong>{documentTitle || 'your material'}</strong> to construct a rigorous conceptual defense question.
          </p>
        </div>
      )}

      {/* Active Question & Defense Workspace */}
      {currentQuestionData && !isGeneratingQuestion && (
        <div className="viva-session-deck">
          {/* Examiner Dialogue Box */}
          <div className="card examiner-box" style={{ padding: '20px', marginBottom: '16px', borderLeft: '4px solid var(--color-gold)' }}>
            <div className="examiner-header" style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '12px' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                <div className="avatar-examiner" style={{ width: '38px', height: '38px', borderRadius: '50%', background: 'var(--color-navy)', color: '#fff', display: 'flex', alignItems: 'center', justifyContent: 'center', fontWeight: 700, fontSize: '0.85rem' }}>
                  AV
                </div>
                <div>
                  <div style={{ fontWeight: 700, fontSize: '0.95rem', color: 'var(--color-navy)' }}>
                    {currentQuestionData.examiner || 'Dr. Alok Verma'}
                  </div>
                  <div style={{ fontSize: '0.72rem', color: 'var(--color-text-muted)' }}>
                    CET Academic Mentor · Oral Viva Examiner
                  </div>
                </div>
              </div>

              <button
                className={`btn btn-sm ${isSpeaking ? 'btn-gold' : 'btn-ghost'}`}
                onClick={() => handleSpeakQuestion(currentQuestionData.question)}
                title={isSpeaking ? 'Stop speech' : 'Listen to Dr. Verma ask this question'}
                style={{ display: 'flex', alignItems: 'center', gap: '6px' }}
              >
                {isSpeaking ? <VolumeX size={15} /> : <Volume2 size={15} />}
                <span>{isSpeaking ? 'Stop Audio' : 'Listen'}</span>
              </button>
            </div>

            {currentQuestionData.topic && (
              <div style={{ marginBottom: '6px' }}>
                <span className="badge badge-navy font-mono text-xs">
                  Topic: {currentQuestionData.topic}
                </span>
              </div>
            )}

            <div className="examiner-question-text" style={{ fontSize: '1.05rem', lineHeight: '1.55', fontWeight: 600, color: 'var(--color-navy)', margin: '12px 0' }}>
              &ldquo;{currentQuestionData.question}&rdquo;
            </div>

            {(currentQuestionData.context_hint || currentQuestionData.sourceCitation) && (() => {
              const citationText = currentQuestionData.context_hint || currentQuestionData.sourceCitation;
              return (
                <div style={{ display: 'flex', alignItems: 'center', gap: '6px', marginTop: '10px' }}>
                  <span className="text-muted text-xs">Syllabus Reference:</span>
                  <button
                    className="citation-badge"
                    onClick={() => {
                      const match = citationText.match(/Page\s*(\d+)/i);
                      const pageNum = match ? parseInt(match[1], 10) : 1;
                      onCitationClick?.({
                        docName: citationText.split(',')[0].trim(),
                        page: pageNum,
                        label: citationText
                      });
                    }}
                  >
                    <FileText size={11} />
                    <span>{citationText}</span>
                  </button>
                </div>
              );
            })()}
          </div>

          {/* Student Response Workspace */}
          {!latestEvaluation && (
            <div className="card student-answer-card" style={{ padding: '20px', marginBottom: '16px' }}>
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '8px' }}>
                <label style={{ fontSize: '0.85rem', fontWeight: 700, color: 'var(--color-navy)', display: 'flex', alignItems: 'center', gap: '6px' }}>
                  <MessageSquare size={14} className="text-gold" />
                  Your Scholarly Defense Argument:
                </label>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                  <button
                    className={`btn btn-xs ${isListening ? 'btn-gold animate-pulse' : 'btn-secondary'}`}
                    onClick={toggleListening}
                    title="Dictate your response using your microphone"
                    style={{ display: 'flex', alignItems: 'center', gap: '4px' }}
                  >
                    {isListening ? <MicOff size={13} /> : <Mic size={13} />}
                    <span>{isListening ? 'Listening...' : 'Voice Dictate'}</span>
                  </button>
                  <span className="text-muted text-xs font-mono">
                    {studentAnswer.trim() ? `${studentAnswer.trim().split(/\s+/).length} words` : '0 words'}
                  </span>
                </div>
              </div>

              <textarea
                className="input-textarea"
                rows={5}
                placeholder="State your conceptual principles clearly, explain theoretical rationale, and cite standard definitions or formulas..."
                value={studentAnswer}
                onChange={(e) => setStudentAnswer(e.target.value)}
                disabled={isEvaluating}
                style={{ width: '100%', borderRadius: '8px', padding: '12px', fontSize: '0.92rem', fontFamily: 'inherit', resize: 'vertical' }}
              />

              <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '8px', marginTop: '12px' }}>
                <button
                  className="btn btn-gold btn-sm"
                  onClick={handleSubmitAnswer}
                  disabled={!studentAnswer.trim() || isEvaluating}
                >
                  {isEvaluating ? <Loader2 size={15} className="animate-spin" /> : <Send size={15} />}
                  <span>{isEvaluating ? 'Evaluating Defense...' : 'Submit Defense Argument'}</span>
                </button>
              </div>
            </div>
          )}

          {/* Evaluation & Rubric Card */}
          {latestEvaluation && (
            <div className="card viva-eval-card animate-fade-in" style={{ padding: '22px', marginBottom: '20px', border: '1px solid rgba(212,175,55,0.4)', background: 'linear-gradient(135deg, rgba(255,255,255,1) 0%, rgba(254,249,195,0.15) 100%)' }}>
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '10px', marginBottom: '16px' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                  <Award size={26} className="text-gold" />
                  <div>
                    <h3 style={{ margin: 0, fontSize: '1.05rem', fontWeight: 700, color: 'var(--color-navy)' }}>
                      Examiner Evaluation &amp; Rubric Scoring
                    </h3>
                    <span className="text-muted text-xs">Turn #{turnNumber} Defense Assessment</span>
                  </div>
                </div>

                <span className="badge" style={{
                  padding: '6px 14px',
                  borderRadius: '20px',
                  fontWeight: 700,
                  fontSize: '0.82rem',
                  background: latestEvaluation.rubric_grade === 'Distinction' ? 'rgba(16,185,129,0.15)' : latestEvaluation.rubric_grade === 'Merit' ? 'rgba(212,175,55,0.2)' : 'rgba(239,68,68,0.15)',
                  color: latestEvaluation.rubric_grade === 'Distinction' ? '#059669' : latestEvaluation.rubric_grade === 'Merit' ? '#b45309' : '#dc2626',
                  border: '1px solid currentColor'
                }}>
                  {latestEvaluation.rubric_grade}
                </span>
              </div>

              {/* Rubric Score Tri-Gauge */}
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(130px, 1fr))', gap: '12px', marginBottom: '16px' }}>
                <div style={{ background: '#fff', border: '1px solid rgba(0,0,0,0.06)', borderRadius: '8px', padding: '12px', textAlign: 'center' }}>
                  <span style={{ fontSize: '0.72rem', textTransform: 'uppercase', color: 'var(--color-text-muted)', fontWeight: 600 }}>Correctness</span>
                  <div style={{ fontSize: '1.35rem', fontWeight: 800, color: isHighRubricScore(latestEvaluation.correctness_score) ? '#059669' : '#b45309', marginTop: '2px' }}>
                    {formatRubricScore(latestEvaluation.correctness_score)}
                  </div>
                </div>
                <div style={{ background: '#fff', border: '1px solid rgba(0,0,0,0.06)', borderRadius: '8px', padding: '12px', textAlign: 'center' }}>
                  <span style={{ fontSize: '0.72rem', textTransform: 'uppercase', color: 'var(--color-text-muted)', fontWeight: 600 }}>Academic Depth</span>
                  <div style={{ fontSize: '1.35rem', fontWeight: 800, color: isHighRubricScore(latestEvaluation.depth_score) ? '#059669' : '#b45309', marginTop: '2px' }}>
                    {formatRubricScore(latestEvaluation.depth_score)}
                  </div>
                </div>
                <div style={{ background: '#fff', border: '1px solid rgba(0,0,0,0.06)', borderRadius: '8px', padding: '12px', textAlign: 'center' }}>
                  <span style={{ fontSize: '0.72rem', textTransform: 'uppercase', color: 'var(--color-text-muted)', fontWeight: 600 }}>Clarity &amp; Delivery</span>
                  <div style={{ fontSize: '1.35rem', fontWeight: 800, color: isHighRubricScore(latestEvaluation.clarity_score) ? '#059669' : '#b45309', marginTop: '2px' }}>
                    {formatRubricScore(latestEvaluation.clarity_score)}
                  </div>
                </div>
              </div>

              {/* Qualitative Critique */}
              <div style={{ background: '#fff', border: '1px solid rgba(0,0,0,0.08)', borderRadius: '8px', padding: '14px', marginBottom: '14px' }}>
                <div style={{ fontSize: '0.75rem', fontWeight: 700, color: 'var(--color-navy)', textTransform: 'uppercase', marginBottom: '6px' }}>
                  Examiner Critique:
                </div>
                <p style={{ margin: 0, fontSize: '0.9rem', lineHeight: '1.55', color: 'var(--color-text-primary)' }}>
                  {latestEvaluation.feedback || latestEvaluation.critique || 'Response evaluated against course rubric criteria.'}
                </p>
              </div>

              {/* Missing Key Concepts */}
              {(() => {
                const missingItems = latestEvaluation.missing_concepts || latestEvaluation.missing_points || [];
                if (!Array.isArray(missingItems) || missingItems.length === 0) return null;
                return (
                  <div style={{ marginBottom: '16px' }}>
                    <div style={{ fontSize: '0.75rem', fontWeight: 700, color: '#92400e', textTransform: 'uppercase', marginBottom: '6px' }}>
                      Key Concepts to Integrate Next Time:
                    </div>
                    <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px' }}>
                      {missingItems.map((pt, i) => (
                        <span key={i} className="badge badge-gold" style={{ fontSize: '0.76rem' }}>
                          {pt}
                        </span>
                      ))}
                    </div>
                  </div>
                );
              })()}

              {/* Suggested Follow-up Prompt */}
              {latestEvaluation.follow_up_question && (
                <div style={{ background: 'rgba(0,33,71,0.04)', border: '1px dashed rgba(0,33,71,0.2)', borderRadius: '8px', padding: '10px 14px', marginBottom: '16px' }}>
                  <div style={{ fontSize: '0.72rem', fontWeight: 700, color: 'var(--color-navy)', textTransform: 'uppercase', marginBottom: '4px' }}>
                    Suggested Follow-Up Angle:
                  </div>
                  <p style={{ margin: 0, fontSize: '0.84rem', color: 'var(--color-text-secondary)', fontStyle: 'italic' }}>
                    &ldquo;{latestEvaluation.follow_up_question}&rdquo;
                  </p>
                </div>
              )}

              {/* Follow-up question trigger */}
              <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '10px' }}>
                <button
                  className="btn btn-gold btn-sm"
                  onClick={() => fetchQuestion(turnHistory)}
                  disabled={isGeneratingQuestion}
                >
                  <ChevronRight size={15} />
                  <span>Next Defense Question (Turn #{turnNumber + 1})</span>
                </button>
              </div>
            </div>
          )}

          {/* Previous Defense Turns Log */}
          {turnHistory.length > 0 && (
            <div className="card turn-history-panel" style={{ padding: '16px' }}>
              <h4 style={{ fontSize: '0.88rem', fontWeight: 700, color: 'var(--color-navy)', marginBottom: '12px', display: 'flex', alignItems: 'center', gap: '6px' }}>
                <TrendingUp size={14} className="text-gold" />
                Viva Defense Record ({turnHistory.length} Question{turnHistory.length > 1 ? 's' : ''} Defended)
              </h4>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
                {turnHistory.map((t, idx) => (
                  <div key={idx} style={{ background: 'rgba(0,0,0,0.02)', border: '1px solid rgba(0,0,0,0.06)', borderRadius: '8px', padding: '10px 14px' }}>
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '4px' }}>
                      <span className="font-mono text-xs font-bold" style={{ color: 'var(--color-navy)' }}>
                        Turn #{t.turn_number}
                      </span>
                      <span className="text-xs font-bold" style={{ color: isHighRubricScore(t.evaluation?.overall_score ?? t.evaluation?.correctness_score) ? '#059669' : '#b45309' }}>
                        Grade: {t.evaluation?.rubric_grade} ({formatRubricScore(t.evaluation?.overall_score ?? t.evaluation?.correctness_score)})
                      </span>
                    </div>
                    <div style={{ fontSize: '0.84rem', fontWeight: 600, color: 'var(--color-navy)' }}>
                      Q: {t.question}
                    </div>
                    <div style={{ fontSize: '0.8rem', color: 'var(--color-text-muted)', marginTop: '4px' }}>
                      Candidate Answer: {t.student_answer.slice(0, 120)}{t.student_answer.length > 120 ? '...' : ''}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
