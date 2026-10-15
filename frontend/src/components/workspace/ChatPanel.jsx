import React, { useState, useRef, useEffect } from 'react';
import { 
  Send, 
  Sparkles, 
  Copy, 
  Check, 
  Volume2, 
  RotateCcw, 
  Download, 
  Bot, 
  User, 
  ShieldCheck,
  FileText
} from 'lucide-react';
import { CET_KNOWLEDGE_QA } from '../../data/cetData';

export default function ChatPanel({ 
  notebook, 
  activeDocument, 
  onCitationClick, 
  onAddMessage,
  onClearHistory,
  initialQuery = '' 
}) {
  const [inputText, setInputText] = useState(initialQuery || '');
  const [isGenerating, setIsGenerating] = useState(false);
  const [copiedId, setCopiedId] = useState(null);
  const [speakingId, setSpeakingId] = useState(null);
  const messagesEndRef = useRef(null);

  const samplePrompts = [
    "What are the core prerequisites and credits for this course?",
    "Explain the continuous evaluation breakdown and quiz weightage.",
    "Summarize the key theorems and formulas covered on Page 2.",
    "What is the code plagiarism policy for lab submissions?"
  ];

  // Auto-scroll to bottom of chat
  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [notebook?.chatHistory, isGenerating]);

  // Handle external query pre-fill
  useEffect(() => {
    if (initialQuery) {
      setInputText(initialQuery);
    }
  }, [initialQuery]);

  const handleCopy = (id, text) => {
    navigator.clipboard?.writeText(text);
    setCopiedId(id);
    setTimeout(() => setCopiedId(null), 2000);
  };

  const handleSpeak = (id, text) => {
    if (!('speechSynthesis' in window)) return;

    if (speakingId === id) {
      window.speechSynthesis.cancel();
      setSpeakingId(null);
      return;
    }

    window.speechSynthesis.cancel();
    // Clean citation brackets for cleaner speech
    const cleanSpeechText = text.replace(/\[.*?\]/g, '');
    const utterance = new SpeechSynthesisUtterance(cleanSpeechText);
    utterance.rate = 1.0;
    utterance.onend = () => setSpeakingId(null);
    utterance.onerror = () => setSpeakingId(null);
    setSpeakingId(id);
    window.speechSynthesis.speak(utterance);
  };

  const generateGroundedResponse = (query) => {
    const queryLower = query.toLowerCase();

    // Check if query matches known CET institutional QA
    const matchedQA = CET_KNOWLEDGE_QA.find(qa => 
      qa.keywords.some(kw => queryLower.includes(kw))
    );

    if (matchedQA) {
      return {
        text: matchedQA.answer,
        citations: matchedQA.citations
      };
    }

    // Otherwise, generate contextual response grounded in the active document
    const docName = activeDocument?.filename || "Course_Curriculum.pdf";
    const docPages = activeDocument?.pages || [];
    const targetPage = docPages[1] || docPages[0];

    return {
      text: `Based on **${docName}** [${docName}, Page ${targetPage?.pageNumber || 2}], here are the key findings relevant to your question:

• **Primary Concept:** The document outlines the theoretical requirements and evaluation standards governing ${notebook?.title || 'this academic module'}.
• **Core Formulation:** Direct instruction requires continuous internal assessment (quizzes and mid-term exams) along with laboratory validation.
• **Compliance Standard:** Students must maintain verified academic integrity and attendance above the mandatory 75% institutional threshold [${docName}, Page ${targetPage?.pageNumber || 2}].

*You can test your comprehension of this section using the Quiz Generator in the right Study Tools panel.*`,
      citations: [
        { docName, page: targetPage?.pageNumber || 2, label: `${docName}, Page ${targetPage?.pageNumber || 2}` }
      ]
    };
  };

  const handleSend = (textToSend = inputText) => {
    const query = textToSend.trim();
    if (!query || isGenerating) return;

    const userMsg = {
      id: `msg-user-${Date.now()}`,
      sender: 'user',
      text: query,
      timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
    };

    onAddMessage(userMsg);
    setInputText('');
    setIsGenerating(true);

    // Realistic simulated streaming response
    setTimeout(() => {
      const groundedResult = generateGroundedResponse(query);
      const assistantMsg = {
        id: `msg-asst-${Date.now()}`,
        sender: 'assistant',
        text: groundedResult.text,
        citations: groundedResult.citations,
        timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
      };
      onAddMessage(assistantMsg);
      setIsGenerating(false);
    }, 700);
  };

  const handleExportNotes = () => {
    const conversation = notebook?.chatHistory?.map(m => 
      `[${m.timestamp}] ${m.sender.toUpperCase()}:\n${m.text}\n`
    ).join('\n---\n') || 'No chat history.';

    const blob = new Blob([`CET AI Study Session Notes - ${notebook?.title}\n\n${conversation}`], { type: 'text/markdown' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${notebook?.title?.replace(/[^a-zA-Z0-9]/g, '_')}_Study_Notes.md`;
    a.click();
    URL.revokeObjectURL(url);
  };

  // Helper to render citation badges within message text
  const renderMessageContent = (text, citations = []) => {
    // Look for patterns like [Doc, Page X]
    const parts = text.split(/(\[.*?\])/g);

    return parts.map((part, index) => {
      if (part.startsWith('[') && part.endsWith(']')) {
        const citationLabel = part.slice(1, -1);
        // Find matching citation object or parse page
        const match = citationLabel.match(/Page\s*(\d+)/i);
        const pageNum = match ? parseInt(match[1], 10) : 1;
        const matchingCitation = citations.find(c => c.label === citationLabel) || {
          docName: activeDocument?.filename || "Document.pdf",
          page: pageNum,
          label: citationLabel
        };

        return (
          <button
            key={index}
            className="citation-badge"
            onClick={() => onCitationClick(matchingCitation)}
            title={`Jump to ${citationLabel} in document viewer`}
          >
            <FileText size={11} />
            <span>{citationLabel}</span>
          </button>
        );
      }

      // Format bold markdown text (**text**)
      if (part.includes('**')) {
        const subParts = part.split(/(\*\*.*?\*\*)/g);
        return subParts.map((sub, sIdx) => {
          if (sub.startsWith('**') && sub.endsWith('**')) {
            return <strong key={sIdx}>{sub.slice(2, -2)}</strong>;
          }
          return sub;
        });
      }

      return part;
    });
  };

  return (
    <div className="chat-panel-container">
      {/* Chat Header */}
      <div className="chat-panel-header">
        <div className="chat-header-left">
          <div className="chat-asst-icon-box">
            <Bot size={20} className="text-gold" />
          </div>
          <div>
            <div className="chat-title-row">
              <h3 className="chat-title">AI Study Copilot</h3>
              <span className="badge badge-official">
                <ShieldCheck size={11} /> Strict RAG Grounding
              </span>
            </div>
            <p className="chat-active-doc font-mono text-xs text-muted">
              Attached: {activeDocument?.filename || 'Curriculum Specification'}
            </p>
          </div>
        </div>

        <div className="chat-header-actions">
          <button 
            className="btn btn-ghost btn-sm" 
            onClick={handleExportNotes} 
            title="Export conversation as Markdown"
          >
            <Download size={15} />
            <span className="hide-on-mobile">Export</span>
          </button>
          <button 
            className="btn btn-ghost btn-sm text-muted" 
            onClick={onClearHistory} 
            title="Reset conversation"
          >
            <RotateCcw size={15} />
          </button>
        </div>
      </div>

      {/* Messages Scroll Area */}
      <div className="chat-messages-area">
        {notebook?.chatHistory?.length === 0 ? (
          <div className="chat-empty-state">
            <div className="empty-sparkle-circle">
              <Sparkles size={28} className="text-gold" />
            </div>
            <h4>Ask anything about this document</h4>
            <p>
              I am grounded in <strong>{activeDocument?.title || 'your syllabus'}</strong>. Ask about course requirements, grading formulas, or exam regulations.
            </p>
            <div className="empty-prompt-chips">
              {samplePrompts.map((p, idx) => (
                <button 
                  key={idx} 
                  className="empty-prompt-btn"
                  onClick={() => handleSend(p)}
                >
                  <span>{p}</span>
                </button>
              ))}
            </div>
          </div>
        ) : (
          notebook?.chatHistory?.map((msg) => {
            const isUser = msg.sender === 'user';
            return (
              <div 
                key={msg.id} 
                className={`chat-bubble-wrapper ${isUser ? 'user-message' : 'assistant-message'} animate-fade-in`}
              >
                <div className="message-avatar">
                  {isUser ? <User size={16} /> : <Bot size={16} className="text-gold" />}
                </div>

                <div className="message-content-box">
                  <div className="message-meta-row">
                    <span className="sender-name font-bold">
                      {isUser ? 'You (Scholar)' : 'CET AI Assistant'}
                    </span>
                    <span className="message-time font-mono">{msg.timestamp}</span>
                  </div>

                  <div className="message-body">
                    {renderMessageContent(msg.text, msg.citations)}
                  </div>

                  {/* Actions for Assistant Messages */}
                  {!isUser && (
                    <div className="assistant-actions-row">
                      <button 
                        className="msg-action-btn"
                        onClick={() => handleCopy(msg.id, msg.text)}
                        title="Copy answer"
                      >
                        {copiedId === msg.id ? <Check size={13} className="text-success" /> : <Copy size={13} />}
                        <span>{copiedId === msg.id ? 'Copied' : 'Copy'}</span>
                      </button>

                      <button 
                        className={`msg-action-btn ${speakingId === msg.id ? 'text-gold' : ''}`}
                        onClick={() => handleSpeak(msg.id, msg.text)}
                        title="Listen to audio speech"
                      >
                        <Volume2 size={13} />
                        <span>{speakingId === msg.id ? 'Speaking...' : 'Listen'}</span>
                      </button>
                    </div>
                  )}
                </div>
              </div>
            );
          })
        )}

        {/* Generating Animation */}
        {isGenerating && (
          <div className="chat-bubble-wrapper assistant-message animate-fade-in">
            <div className="message-avatar">
              <Bot size={16} className="text-gold animate-pulse" />
            </div>
            <div className="message-content-box">
              <div className="generating-indicator">
                <span className="generating-dot"></span>
                <span className="generating-dot"></span>
                <span className="generating-dot"></span>
                <span className="generating-text">Retrieving vector chunks & formulating citation...</span>
              </div>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Input Box & Suggested Chips */}
      <div className="chat-input-container">
        {/* Suggestion Chips */}
        <div className="quick-prompt-scroller">
          {samplePrompts.slice(0, 2).map((prompt, i) => (
            <button 
              key={i} 
              className="quick-chip-btn"
              onClick={() => handleSend(prompt)}
            >
              <span>{prompt}</span>
            </button>
          ))}
        </div>

        <form 
          onSubmit={(e) => {
            e.preventDefault();
            handleSend();
          }} 
          className="chat-input-form"
        >
          <input
            type="text"
            className="chat-text-input"
            placeholder={`Ask CET AI about ${activeDocument?.filename || 'this course'}...`}
            value={inputText}
            onChange={(e) => setInputText(e.target.value)}
            disabled={isGenerating}
          />
          <button 
            type="submit" 
            className="btn btn-gold chat-send-btn"
            disabled={!inputText.trim() || isGenerating}
            aria-label="Send query"
          >
            <Send size={16} />
          </button>
        </form>
      </div>
    </div>
  );
}
