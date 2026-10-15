import React, { useState } from 'react';
import { 
  FileText, 
  HelpCircle, 
  Layers, 
  BookOpen, 
  Headphones, 
  Maximize2,
  Minimize2
} from 'lucide-react';
import SummaryView from './SummaryView';
import QuizView from './QuizView';
import FlashcardView from './FlashcardView';
import StudyGuideView from './StudyGuideView';
import AudioOverviewView from './AudioOverviewView';

export default function StudyStudioPanel({ 
  notebook, 
  activeDocument, 
  onCitationClick,
  initialTab = 'summary' 
}) {
  const [activeTab, setActiveTab] = useState(initialTab);
  const [isExpanded, setIsExpanded] = useState(false);

  const tabs = [
    { id: 'summary', label: 'Summary', icon: FileText, count: notebook?.summary ? '1' : null },
    { id: 'quiz', label: 'Quiz', icon: HelpCircle, count: notebook?.quizzes?.length },
    { id: 'flashcards', label: 'Flashcards', icon: Layers, count: notebook?.flashcards?.length },
    { id: 'guide', label: 'Study Guide', icon: BookOpen, count: null },
    { id: 'audio', label: 'Audio Overview', icon: Headphones, badge: 'Neural' }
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
              >
                <Icon size={15} />
                <span>{tab.label}</span>
                {tab.count !== null && tab.count !== undefined && (
                  <span className="tab-count-badge font-mono">{tab.count}</span>
                )}
                {tab.badge && (
                  <span className="tab-pill-badge">{tab.badge}</span>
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
            summary={notebook?.summary} 
            documentTitle={activeDocument?.filename || notebook?.documentTitle} 
          />
        )}

        {activeTab === 'quiz' && (
          <QuizView 
            quizzes={notebook?.quizzes} 
            onCitationClick={onCitationClick} 
          />
        )}

        {activeTab === 'flashcards' && (
          <FlashcardView 
            flashcards={notebook?.flashcards} 
            onCitationClick={onCitationClick} 
          />
        )}

        {activeTab === 'guide' && (
          <StudyGuideView 
            studyGuide={notebook?.studyGuide} 
            notebookTitle={notebook?.title} 
          />
        )}

        {activeTab === 'audio' && (
          <AudioOverviewView 
            audioOverview={notebook?.audioOverview} 
            notebookTitle={notebook?.title} 
          />
        )}
      </div>
    </div>
  );
}
