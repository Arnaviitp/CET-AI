import React, { useState } from 'react';
import { 
  RotateCw, 
  ChevronLeft, 
  ChevronRight, 
  CheckCircle, 
  AlertCircle, 
  Shuffle, 
  RotateCcw,
  Sparkles,
  FileText
} from 'lucide-react';

export default function FlashcardView({ flashcards = [], onCitationClick }) {
  const [deck, setDeck] = useState(flashcards);
  const [currentIndex, setCurrentIndex] = useState(0);
  const [isFlipped, setIsFlipped] = useState(false);
  const [masteredMap, setMasteredMap] = useState({});

  if (!deck || deck.length === 0) {
    return (
      <div className="studio-empty-state">
        <Sparkles size={36} className="text-muted" />
        <p>No flashcards generated for this course material yet.</p>
      </div>
    );
  }

  const currentCard = deck[currentIndex];
  const totalCards = deck.length;
  const isCurrentMastered = masteredMap[currentCard.id] ?? currentCard.isMastered;

  const totalMastered = deck.filter(c => masteredMap[c.id] ?? c.isMastered).length;
  const masteryPercentage = Math.round((totalMastered / totalCards) * 100);

  const handleFlip = () => {
    setIsFlipped(!isFlipped);
  };

  const handleNext = () => {
    setIsFlipped(false);
    setCurrentIndex(prev => (prev + 1) % totalCards);
  };

  const handlePrev = () => {
    setIsFlipped(false);
    setCurrentIndex(prev => (prev - 1 + totalCards) % totalCards);
  };

  const toggleMastery = (cardId, status) => {
    setMasteredMap(prev => ({
      ...prev,
      [cardId]: status
    }));
  };

  const handleShuffle = () => {
    setIsFlipped(false);
    const shuffled = [...deck].sort(() => Math.random() - 0.5);
    setDeck(shuffled);
    setCurrentIndex(0);
  };

  const handleResetMastery = () => {
    const resetObj = {};
    deck.forEach(c => { resetObj[c.id] = false; });
    setMasteredMap(resetObj);
  };

  return (
    <div className="flashcard-view-container animate-fade-in">
      {/* Top Mastery Progress Bar */}
      <div className="flashcard-top-bar card">
        <div className="top-bar-left">
          <span className="font-bold text-sm">
            Card {currentIndex + 1} of {totalCards}
          </span>
          <div className="mastery-progress-track">
            <div 
              className="mastery-progress-bar"
              style={{ width: `${masteryPercentage}%` }}
            ></div>
          </div>
        </div>

        <div className="top-bar-right">
          <span className="mastery-count-pill font-mono">
            Mastered: <strong>{totalMastered}</strong>/{totalCards} ({masteryPercentage}%)
          </span>
          <button 
            className="btn btn-ghost btn-sm" 
            onClick={handleShuffle} 
            title="Shuffle deck"
          >
            <Shuffle size={14} />
          </button>
          <button 
            className="btn btn-ghost btn-sm text-muted" 
            onClick={handleResetMastery} 
            title="Reset all to review"
          >
            <RotateCcw size={14} />
          </button>
        </div>
      </div>

      {/* 3D Flashcard Flip Scene */}
      <div className="flashcard-scene" onClick={handleFlip}>
        <div className={`flashcard-card ${isFlipped ? 'is-flipped' : ''}`}>
          {/* Front Face */}
          <div className="flashcard-face flashcard-front">
            <div className="face-header">
              <span className="badge badge-navy">{currentCard.category || 'Concept'}</span>
              <span className="flip-hint-text text-muted text-xs">
                <RotateCw size={12} className="inline-icon" /> Click to flip
              </span>
            </div>

            <div className="face-content">
              <h3 className="card-question-text">{currentCard.front}</h3>
            </div>

            <div className="face-footer">
              <span className="hint-label">Question / Concept Anchor</span>
              {isCurrentMastered ? (
                <span className="badge badge-official">✓ Mastered</span>
              ) : (
                <span className="badge badge-sample">Needs Review</span>
              )}
            </div>
          </div>

          {/* Back Face */}
          <div className="flashcard-face flashcard-back">
            <div className="face-header">
              <span className="badge badge-gold">Verified Answer</span>
              <span className="flip-hint-text text-light text-xs">
                <RotateCw size={12} className="inline-icon" /> Click to flip back
              </span>
            </div>

            <div className="face-content">
              <p className="card-answer-text">{currentCard.back}</p>
            </div>

            <div className="face-footer" onClick={(e) => e.stopPropagation()}>
              <div className="source-row">
                <span className="text-light text-xs">Citation:</span>
                <button
                  className="citation-badge"
                  onClick={() => {
                    const match = currentCard.source.match(/Page\s*(\d+)/i);
                    const pageNum = match ? parseInt(match[1], 10) : 1;
                    onCitationClick?.({
                      docName: currentCard.source.split(',')[0],
                      page: pageNum,
                      label: currentCard.source
                    });
                  }}
                >
                  <FileText size={11} />
                  <span>{currentCard.source}</span>
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Control Buttons Bar */}
      <div className="flashcard-controls-panel">
        <div className="nav-buttons-group">
          <button className="btn btn-secondary btn-sm" onClick={handlePrev} title="Previous card">
            <ChevronLeft size={16} />
            <span>Prev</span>
          </button>
          <button className="btn btn-gold btn-sm" onClick={handleFlip}>
            <RotateCw size={14} />
            <span>{isFlipped ? 'Show Front' : 'Flip Card'}</span>
          </button>
          <button className="btn btn-secondary btn-sm" onClick={handleNext} title="Next card">
            <span>Next</span>
            <ChevronRight size={16} />
          </button>
        </div>

        {/* Active Recall Mastery Rating */}
        <div className="mastery-rating-buttons">
          <button 
            className={`rating-btn btn-need-review ${!isCurrentMastered ? 'active' : ''}`}
            onClick={(e) => {
              e.stopPropagation();
              toggleMastery(currentCard.id, false);
            }}
          >
            <AlertCircle size={15} />
            <span>Need Review</span>
          </button>
          <button 
            className={`rating-btn btn-mastered ${isCurrentMastered ? 'active' : ''}`}
            onClick={(e) => {
              e.stopPropagation();
              toggleMastery(currentCard.id, true);
            }}
          >
            <CheckCircle size={15} />
            <span>Mark Mastered</span>
          </button>
        </div>
      </div>
    </div>
  );
}
