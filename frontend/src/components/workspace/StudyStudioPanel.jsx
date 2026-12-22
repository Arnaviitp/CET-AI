import React, { useState } from 'react';
import {
  FileText,
  HelpCircle,
  Layers,
  BookOpen,
  Headphones,
  Maximize2,
  Minimize2,
  BookMarked,
  Award,
  Network,
  Gauge
} from 'lucide-react';
import SummaryView from './SummaryView';
import QuizView from './QuizView';
import FlashcardView from './FlashcardView';
import StudyGuideView from './StudyGuideView';
import AudioOverviewView from './AudioOverviewView';
import BookRecommenderView from '../tools/BookRecommenderView';
import MockVivaView from './MockVivaView';
import ConceptMindMapView from './ConceptMindMapView';
import ExamReadinessView from './ExamReadinessView';

const resolveCourseForNotebook = (nb, doc) => {
  const tag = (nb?.programTag || '').toUpperCase();
  const knownPrograms = ['CSDA', 'AICS', 'BBA', 'MBA', 'MTECH', 'PHD'];
  const match = knownPrograms.find(p => tag.includes(p));
  if (match) return match;

  const docText = `${doc?.filename || ''} ${doc?.title || ''} ${nb?.title || ''}`.toUpperCase();
  if (docText.includes('AICS') || docText.includes('AI') || docText.includes('CYBER')) return 'AICS';
  if (docText.includes('CSDA') || docText.includes('DATA')) return 'CSDA';
  if (docText.includes('BBA')) return 'BBA';
  if (docText.includes('MBA')) return 'MBA';
  return 'CSDA';
};

export default function StudyStudioPanel({
  notebook,
  activeDocument,
  onCitationClick,
  onUpdateStudyTool,
  initialTab = 'summary'
}) {
  const [activeTab, setActiveTab] = useState(initialTab);
  const [isExpanded, setIsExpanded] = useState(false);

  const currentDocId = activeDocument?.id || notebook?.documentId;
  const currentDocTitle = activeDocument?.filename || notebook?.documentTitle || notebook?.title;

  // Filter study tools to strictly belong to the active document
  const isDocMatch = (item) => {
    if (!item) return false;
    // For user-uploaded documents, NEVER display institutional CET demo data
    if (!activeDocument?.isInstitutional) {
      if (item.documentId && currentDocId) return item.documentId === currentDocId;
      if (item.documentTitle && currentDocTitle) return item.documentTitle.toLowerCase() === currentDocTitle.toLowerCase();
      if (item === notebook?.audioOverview && item?.script) return true;
      return false;
    }
    // For official institutional documents
    if (item.documentId && currentDocId) return item.documentId === currentDocId;
    if (item.documentTitle && currentDocTitle) return item.documentTitle.toLowerCase() === currentDocTitle.toLowerCase();
    return true;
  };

  const activeSummary = isDocMatch(notebook?.summary) ? notebook.summary : null;
  const activeQuizzes = (Array.isArray(notebook?.quizzes) && (notebook.quizzesDocumentId === currentDocId || isDocMatch(notebook.quizzes[0]))) ? notebook.quizzes : null;
  const activeFlashcards = (Array.isArray(notebook?.flashcards) && (notebook.flashcardsDocumentId === currentDocId || isDocMatch(notebook.flashcards[0]))) ? notebook.flashcards : null;
  const activeStudyGuide = isDocMatch(notebook?.studyGuide) ? notebook.studyGuide : null;
  const activeAudio = isDocMatch(notebook?.audioOverview) ? notebook.audioOverview : null;

  const tabs = [
    { id: 'summary', label: 'Summary', title: 'Executive Summary & Key Concepts', icon: FileText, count: activeSummary ? '1' : null },
    { id: 'quiz', label: 'Quiz', title: 'Interactive Practice Quizzes', icon: HelpCircle, count: activeQuizzes?.length },
    { id: 'flashcards', label: 'Cards', title: 'Active Recall Flashcards', icon: Layers, count: activeFlashcards?.length },
    { id: 'readiness', label: 'Readiness', title: 'Bloom Cognitive Radar & Exam Readiness Cockpit', icon: Gauge },
    { id: 'viva', label: 'Viva', title: 'Mock Oral Viva Voce Defense', icon: Award },
    { id: 'mindmap', label: 'Mind Map', title: 'Interactive Concept Knowledge Graph', icon: Network },
    { id: 'guide', label: 'Guide', title: 'Syllabus-Aligned Study Guide', icon: BookOpen, count: activeStudyGuide?.units?.length ? `${activeStudyGuide.units.length}U` : null },
    { id: 'audio', label: 'Audio', title: 'Spoken Podcast Audio Overview', icon: Headphones, hasAudio: Boolean(activeAudio) },
    { id: 'books', label: 'Books', title: 'Curriculum Textbook Recommendations', icon: BookMarked }
  ];

  return (
    <div className={`study-studio-container ${isExpanded ? 'studio-expanded' : ''}`}>
      {/* Studio Top Navigation Bar */}
      <div className="studio-tabs-bar">
        <div className="studio-tabs-scroll">
          {tabs.map((tab) => {
            const Icon = tab.icon;
            const isActive = activeTab === tab.id;
            return (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={`studio-tab-btn ${isActive ? 'active' : ''}`}
                aria-selected={isActive}
                title={tab.title}
              >
                <Icon size={14} />
                <span>{tab.label}</span>
                {tab.count !== null && tab.count !== undefined && (
                  <span className="tab-count-badge font-mono">{tab.count}</span>
                )}
                {tab.hasAudio && (
                  <span className="tab-audio-dot" title="Spoken overview ready" />
                )}
              </button>
            );
          })}
        </div>

        <button
          className="studio-expand-btn hide-on-mobile"
          onClick={() => setIsExpanded(!isExpanded)}
          title={isExpanded ? 'Restore split layout' : 'Expand studio panel'}
        >
          {isExpanded ? <Minimize2 size={15} /> : <Maximize2 size={15} />}
        </button>
      </div>

      {/* Tab Content Body */}
      <div className="studio-content-viewport">
        {activeTab === 'summary' && (
          <SummaryView
            summary={activeSummary}
            documentTitle={currentDocTitle}
            notebookId={notebook?.id}
            documentId={currentDocId}
            onSaveSummary={(summaryData) => onUpdateStudyTool?.(notebook?.id, 'summary', { ...summaryData, documentId: currentDocId, documentTitle: currentDocTitle })}
          />
        )}

        {activeTab === 'quiz' && (
          <QuizView
            key={`quiz-${notebook?.id}-${currentDocId}`}
            quizzes={activeQuizzes}
            onCitationClick={onCitationClick}
            notebookId={notebook?.id}
            documentId={currentDocId}
            documentTitle={currentDocTitle}
            onSaveQuizzes={(quizData) => onUpdateStudyTool?.(notebook?.id, 'quizzes', quizData, { documentId: currentDocId })}
          />
        )}

        {activeTab === 'flashcards' && (
          <FlashcardView
            key={`cards-${notebook?.id}-${currentDocId}`}
            flashcards={activeFlashcards}
            onCitationClick={onCitationClick}
            notebookId={notebook?.id}
            documentId={currentDocId}
            documentTitle={currentDocTitle}
            onSaveFlashcards={(cardsData) => onUpdateStudyTool?.(notebook?.id, 'flashcards', cardsData, { documentId: currentDocId })}
          />
        )}

        {activeTab === 'readiness' && (
          <ExamReadinessView
            key={`readiness-${notebook?.id}-${currentDocId}`}
            notebookId={notebook?.id}
            documentId={currentDocId}
            documentTitle={currentDocTitle}
            onCitationClick={onCitationClick}
            onNavigateTab={(tabName) => setActiveTab(tabName)}
          />
        )}

        {activeTab === 'viva' && (
          <MockVivaView
            key={`viva-${notebook?.id}-${currentDocId}`}
            notebookId={notebook?.id}
            documentId={currentDocId}
            documentTitle={currentDocTitle}
            onCitationClick={onCitationClick}
          />
        )}

        {activeTab === 'mindmap' && (
          <ConceptMindMapView
            key={`mindmap-${notebook?.id}-${currentDocId}`}
            notebookId={notebook?.id}
            documentId={currentDocId}
            documentTitle={currentDocTitle}
            onCitationClick={onCitationClick}
          />
        )}

        {activeTab === 'guide' && (
          <StudyGuideView
            key={`guide-${notebook?.id}-${currentDocId}`}
            studyGuide={activeStudyGuide}
            notebookTitle={notebook?.title}
            notebookId={notebook?.id}
            documentId={currentDocId}
            documentTitle={currentDocTitle}
            onSaveStudyGuide={(guideData) => onUpdateStudyTool?.(notebook?.id, 'studyGuide', { ...guideData, documentId: currentDocId, documentTitle: currentDocTitle })}
          />
        )}

        {activeTab === 'audio' && (
          <AudioOverviewView
            audioOverview={activeAudio}
            notebookTitle={notebook?.title}
            documentTitle={currentDocTitle}
            summary={activeSummary}
            activeDocument={activeDocument}
            isInstitutional={Boolean(activeDocument?.isInstitutional)}
            notebookId={notebook?.id}
            documentId={currentDocId}
            onSaveAudioOverview={(audioData) => onUpdateStudyTool?.(notebook?.id, 'audioOverview', { ...audioData, documentId: currentDocId, documentTitle: currentDocTitle })}
            onSaveSummary={(summaryData) => onUpdateStudyTool?.(notebook?.id, 'summary', { ...summaryData, documentId: currentDocId, documentTitle: currentDocTitle })}
          />
        )}

        {activeTab === 'books' && (
          <BookRecommenderView
            key={`books-${notebook?.id}-${resolveCourseForNotebook(notebook, activeDocument)}`}
            initialCourse={resolveCourseForNotebook(notebook, activeDocument)}
            notebookId={notebook?.id}
            notebookTitle={notebook?.title}
            onSaveToNotebook={(bookData) => onUpdateStudyTool?.(notebook?.id, 'bookRecommendations', bookData)}
            embedded={true}
          />
        )}
      </div>
    </div>
  );
}
