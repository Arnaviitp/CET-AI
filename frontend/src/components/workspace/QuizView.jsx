import React, { useState } from 'react';
import { 
  CheckCircle2, 
  XCircle, 
  HelpCircle, 
  RotateCcw, 
  Award, 
  ChevronRight, 
  ChevronLeft, 
  FileText
} from 'lucide-react';

export default function QuizView({ quizzes = [], onCitationClick }) {
  const [currentIndex, setCurrentIndex] = useState(0);
  const [selectedAnswers, setSelectedAnswers] = useState({}); // { [questionIndex]: optionIndex }

  if (!quizzes || quizzes.length === 0) {
    return (
      <div className="studio-empty-state">
        <HelpCircle size={36} className="text-muted" />
        <p>No quiz questions available for this module yet.</p>
      </div>
    );
  }

  const currentQuestion = quizzes[currentIndex];
  const totalQuestions = quizzes.length;
  const answeredCount = Object.keys(selectedAnswers).length;
  const isCurrentAnswered = selectedAnswers[currentIndex] !== undefined;
  const selectedOptionIdx = selectedAnswers[currentIndex];
  const isCurrentCorrect = isCurrentAnswered && selectedOptionIdx === currentQuestion.correctAnswer;

  // Compute total correct
  const correctCount = Object.entries(selectedAnswers).reduce((acc, [qIdx, ansIdx]) => {
    return ansIdx === quizzes[parseInt(qIdx, 10)]?.correctAnswer ? acc + 1 : acc;
  }, 0);

  const percentage = Math.round((correctCount / totalQuestions) * 100);

  const handleSelectOption = (optIdx) => {
    if (isCurrentAnswered) return; // Prevent changing after selection to preserve diagnostic integrity
    setSelectedAnswers(prev => ({
      ...prev,
      [currentIndex]: optIdx
    }));
  };

  const handleResetQuiz = () => {
    setSelectedAnswers({});
    setCurrentIndex(0);
    setShowResultsModal(false);
  };

  return (
    <div className="quiz-view-container animate-fade-in">
      {/* Quiz Progress & Score Top Bar */}
      <div className="quiz-top-bar card">
        <div className="quiz-top-left">
          <span className="quiz-counter-text font-bold">
            Question {currentIndex + 1} of {totalQuestions}
          </span>
          <div className="quiz-progress-track">
            <div 
              className="quiz-progress-bar"
              style={{ width: `${((currentIndex + 1) / totalQuestions) * 100}%` }}
            ></div>
          </div>
        </div>

        <div className="quiz-top-right">
          <div className="score-badge">
            <Award size={15} className="text-gold" />
            <span className="font-mono">
              Score: <strong>{correctCount}</strong>/{answeredCount} ({answeredCount > 0 ? percentage : 0}%)
            </span>
          </div>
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
        {quizzes.map((_, idx) => {
          const isAnswered = selectedAnswers[idx] !== undefined;
          const isCorrect = isAnswered && selectedAnswers[idx] === quizzes[idx].correctAnswer;
          let statusClass = 'unanswered';
          if (isAnswered) {
            statusClass = isCorrect ? 'correct' : 'incorrect';
          }
          if (currentIndex === idx) {
            statusClass += ' active-pill';
          }

          return (
            <button
              key={idx}
              className={`question-pill ${statusClass}`}
              onClick={() => setCurrentIndex(idx)}
              aria-label={`Jump to question ${idx + 1}`}
            >
              <span>Q{idx + 1}</span>
            </button>
          );
        })}
      </div>

      {/* Active Question Card */}
      <div className="quiz-question-card card">
        <h3 className="quiz-question-prompt">
          {currentQuestion.question}
        </h3>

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
                optionClass = 'option-highlight-correct'; // Reveal correct answer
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
            onClick={() => setCurrentIndex(prev => Math.max(prev - 1, 0))}
            disabled={currentIndex === 0}
          >
            <ChevronLeft size={16} />
            <span>Previous</span>
          </button>

          <span className="text-muted text-xs font-mono">
            {answeredCount} of {totalQuestions} Answered
          </span>

          <button
            className="btn btn-gold btn-sm"
            onClick={() => setCurrentIndex(prev => Math.min(prev + 1, totalQuestions - 1))}
            disabled={currentIndex === totalQuestions - 1}
          >
            <span>Next Question</span>
            <ChevronRight size={16} />
          </button>
        </div>
      </div>
    </div>
  );
}
