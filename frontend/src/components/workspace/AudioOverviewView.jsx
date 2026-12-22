/**
 * IITP CET AI — Spoken Audio Overview Studio (components/workspace/AudioOverviewView.jsx)
 * ---------------------------------------------------------------------------------------
 * Conversational, AI-synthesized audio study capsules:
 *   1. Detailed Synthesis: Comprehensive 12-turn deep-dive audio study session covering:
 *      - Full executive summary & theoretical scope.
 *      - Exhaustive walkthrough of all key concepts & definitions.
 *      - Mathematical equations, formulas, and analytical anchors.
 *      - High-yield examination takeaways and student misconceptions.
 *      - Actionable active recall roadmap with quizzes and flashcards.
 *   2. Adaptive Personas:
 *      - Verified Institutional CET records: Dr. Alok Verma & Host Priya with persona badges.
 *      - User-Uploaded Documents: Persona badges are completely removed; dialogue features
 *        neutral academic co-hosts (AI Host & Academic Copilot) tailored to the uploaded material.
 *   3. Web Speech API (window.speechSynthesis): Zero-latency in-browser neural audio.
 *   4. Soundwave Visualizer: 10-bar equalizer animating on playback.
 *   5. Controls: Speed toggle (1x-2x), Scrub bar, Restart, Stop, Play/Pause.
 *   6. Click-to-Speak Turns: Students can play the whole overview or individual turns.
 */

import React, { useState, useEffect, useRef } from 'react';
import { 
  Play, 
  Pause, 
  RotateCcw, 
  Headphones, 
  Gauge, 
  AlertCircle, 
  Square, 
  Sparkles, 
  Copy, 
  Check, 
  RefreshCw, 
  Download,
  Loader2
} from 'lucide-react';
import { generateDocumentSummary } from '../../services/api';

function buildDetailedDialogueScript({ docName, nbTitle, sumObj, isInstitutional, activeDoc }) {
  const effectiveDoc = docName || nbTitle || 'Course Study Material';
  const hostName = isInstitutional ? 'Host Priya' : 'AI Host';
  const mentorName = isInstitutional ? 'Dr. Alok Verma' : 'Academic Copilot';

  const keyConcepts = Array.isArray(sumObj?.keyConcepts) ? sumObj.keyConcepts : [];
  const formulas = Array.isArray(sumObj?.coreFormulas) ? sumObj.coreFormulas : [];
  const takeaways = Array.isArray(sumObj?.examTakeaways) ? sumObj.examTakeaways : [];
  const execSummary = sumObj?.executiveSummary || '';

  // Extract page topics or lead sentences if summary is sparse
  const pages = Array.isArray(activeDoc?.pages) ? activeDoc.pages : [];
  const pageTexts = pages.map(p => p.content || p.text || '').filter(t => t.trim().length > 30);
  let fallbackContext = '';
  if (pageTexts.length > 0) {
    const sampleSentences = pageTexts.slice(0, 3).map(pt => {
      const clean = pt.replace(/\s+/g, ' ').trim();
      return clean.length > 180 ? clean.substring(0, 180) + '...' : clean;
    });
    fallbackContext = sampleSentences.join(' ');
  }

  // Turn 1: Introduction
  const turn1 = isInstitutional
    ? `[${hostName}]: Welcome to the CET AI Audio Study Capsule for IIT Patna! Today, we are conducting a comprehensive, in-depth academic breakdown of "${effectiveDoc}". Dr. Verma, could you open our review with an executive conceptual overview of what this curriculum material covers and what students should expect to master?`
    : `[${hostName}]: Welcome to your AI Audio Study Deep-Dive on "${effectiveDoc}". In this comprehensive overview, we'll walk through the core theoretical frameworks, critical definitions, analytical formulas, and high-yield examination takeaways found across this document. Let's begin with an executive synthesis of the material.`;

  // Turn 2: Executive Summary
  let turn2Content = '';
  if (execSummary) {
    turn2Content = isInstitutional
      ? `Gladly, Priya. The core conceptual digest of this document indicates: ${execSummary} This material serves as a foundational pillar, establishing rigorous theoretical standards, evaluation metrics, and progressive competencies for students.`
      : `Certainly. Across this document, the central thesis and scope can be synthesized as follows: ${execSummary} It outlines essential theoretical mechanisms and analytical structures designed to provide deep subject-matter mastery.`;
  } else if (fallbackContext) {
    turn2Content = `To synthesize the overarching scope of "${effectiveDoc}": The material opens with foundational principles, noting that: ${fallbackContext} Across its sections, the document progresses from fundamental definitions into specialized problem-solving methodologies and evaluation standards.`;
  } else {
    turn2Content = `In analyzing "${effectiveDoc}", the central focus is on establishing robust analytical foundations, systematic topic progression, and rigorous examination readiness. Students must transition from passive reading into active structural comprehension of each underlying concept.`;
  }
  const turn2 = `[${mentorName}]: ${turn2Content}`;

  // Turn 3: Core Concepts Inquiry
  const turn3 = isInstitutional
    ? `[${hostName}]: That establishes clear high-level orientation, Dr. Verma. When students dive into the detailed units, what are the primary foundational concepts and technical definitions they must master first?`
    : `[${hostName}]: That gives us excellent high-level context. Now let's explore the core conceptual building blocks. What are the essential terms, mechanisms, and definitions that every student needs to understand first?`;

  // Turn 4: First Batch of Key Concepts
  let turn4Content = '';
  if (keyConcepts.length > 0) {
    const firstBatch = keyConcepts.slice(0, 3);
    const conceptDetails = firstBatch.map((c, i) => {
      const pageInfo = c.page ? ` (referenced on page ${c.page})` : '';
      return `${i === 0 ? 'First' : i === 1 ? 'Second' : 'Third'}, consider "${c.term}"${pageInfo}: ${c.definition}`;
    }).join('. ');
    turn4Content = `Pay close attention to these foundational anchors: ${conceptDetails}. Understanding the exact boundaries of these definitions prevents ambiguity when tackling advanced proofs and problem scenarios.`;
  } else {
    turn4Content = `First, identify the primary operational definitions stated across the opening sections. Focus on how core terms define the system boundaries, constraints, and baseline assumptions before moving toward multi-variable analysis.`;
  }
  const turn4 = `[${mentorName}]: ${turn4Content}`;

  // Turn 5: Advanced Concepts Inquiry
  const turn5 = isInstitutional
    ? `[${hostName}]: That clarifies the foundational terminology. How do the more advanced principles and interconnected mechanisms build upon these starting concepts?`
    : `[${hostName}]: Those definitions provide solid grounding. Moving deeper into the document, how do the subsequent sections develop these ideas into more sophisticated analytical frameworks?`;

  // Turn 6: Second Batch of Key Concepts
  let turn6Content = '';
  if (keyConcepts.length > 3) {
    const secondBatch = keyConcepts.slice(3, 7);
    const advancedDetails = secondBatch.map((c, i) => {
      return `${i === 0 ? 'Next' : i === 1 ? 'Furthermore' : 'Additionally'}, "${c.term}": ${c.definition}`;
    }).join('. ');
    turn6Content = `Moving into the advanced layers: ${advancedDetails}. Notice how these concepts interact dynamically—mastering how one parameter influences the other is where true conceptual expertise begins.`;
  } else if (keyConcepts.length > 0) {
    turn6Content = `Building directly on those principles: students should analyze how these definitions interlock. In particular, notice how theoretical constraints dictate system performance and establish the criteria used in comparative evaluation.`;
  } else {
    turn6Content = `In subsequent sections, the document introduces relational dependencies. Look specifically at how variables trade off against one another, how boundary conditions constrain solutions, and how edge cases are systematically handled.`;
  }
  const turn6 = `[${mentorName}]: ${turn6Content}`;

  // Turn 7: Formulas & Equations Inquiry
  const turn7 = isInstitutional
    ? `[${hostName}]: Dr. Verma, analytical problem solving often requires navigating mathematical formulations or exact quantitative rules. What core formulas and equations are vital here?`
    : `[${hostName}]: When shifting from qualitative theory to analytical problem solving, what mathematical formulas, governing equations, or computational rules are central to this material?`;

  // Turn 8: Mathematical & Methodological Breakdown
  let turn8Content = '';
  if (formulas.length > 0) {
    const formulaDetails = formulas.map((f, i) => {
      return `${i === 0 ? 'Primary equation' : 'Next'}: For "${f.title}", the formulation is given by ${f.formula}`;
    }).join('. ');
    turn8Content = `Keep these mathematical anchors at the forefront of your revision: ${formulaDetails}. When solving problems, remember to always verify unit consistency, state your governing assumptions, and check dimensional balance before computing final numerical answers.`;
  } else {
    turn8Content = `For this subject, problem solving is driven by structured algorithmic reasoning: carefully map given constraints, verify boundary conditions step by step, and validate your intermediate working rather than jumping directly to conclusions.`;
  }
  const turn8 = `[${mentorName}]: ${turn8Content}`;

  // Turn 9: Exam Takeaways Inquiry
  const turn9 = isInstitutional
    ? `[${hostName}]: In semester examinations and IIT Patna academic evaluations, where do students typically lose marks or stumble? What are the highest-yield takeaways to focus on?`
    : `[${hostName}]: Looking ahead to examinations, assessments, or technical evaluations: what are the highest-yield takeaways and common student misconceptions to avoid?`;

  // Turn 10: Exam Takeaways & Pitfall Analysis
  let turn10Content = '';
  if (takeaways.length > 0) {
    const takeawaysList = takeaways.map((t, i) => `Point ${i + 1}: ${t}`).join('. ');
    turn10Content = `Here are the critical exam takeaways to lock into memory: ${takeawaysList}. A frequent pitfall is conflating closely related terminology or skipping intermediate derivation steps. Always write structured, clearly annotated answers with supporting diagrams where applicable.`;
  } else {
    turn10Content = `Three high-yield exam rules to remember: First, prioritize active recall by sketching conceptual flowcharts from memory. Second, anticipate boundary condition questions where standard assumptions break down. Third, practice explaining each key theorem in your own words.`;
  }
  const turn10 = `[${mentorName}]: ${turn10Content}`;

  // Turn 11: Synthesis & Study Workflow
  const turn11 = isInstitutional
    ? `[${hostName}]: This provides a thorough and actionable roadmap, Dr. Verma. How should students leverage the CET AI Study Studio tools right now to reinforce this material?`
    : `[${hostName}]: This has been an incredibly rich deep-dive. What is the optimal study strategy to convert this audio overview into long-term retention?`;

  // Turn 12: Actionable Wrap-Up
  const turn12 = isInstitutional
    ? `[${mentorName}]: Start by reviewing this dialogue transcript and re-listening to any difficult turns. Then, switch to the Flashcards tab to drill active recall on the technical terms we covered. Finally, attempt the diagnostic practice Quiz in your Study Studio to test your retention under timed conditions. Consistent spaced repetition is the key to academic excellence at IIT Patna!`
    : `[${mentorName}]: The most effective three-step workflow: First, re-read this synchronized transcript and highlight key turns. Second, head to the Flashcards panel to test your retrieval of every concept definition. Third, complete the interactive diagnostic Quiz to identify any knowledge gaps. Spaced active recall will solidify this material for exams and real-world application!`;

  return [turn1, turn2, turn3, turn4, turn5, turn6, turn7, turn8, turn9, turn10, turn11, turn12].join('\n\n');
}

export default function AudioOverviewView({ 
  audioOverview, 
  notebookTitle, 
  documentTitle,
  summary,
  activeDocument,
  isInstitutional = true,
  notebookId,
  documentId,
  onSaveAudioOverview,
  onSaveSummary
}) {
  const [isPlaying, setIsPlaying] = useState(false);
  const [isPaused, setIsPaused] = useState(false);
  const [playbackSpeed, setPlaybackSpeed] = useState(1);
  const [errorMsg, setErrorMsg] = useState(null);
  const [charProgress, setCharProgress] = useState(0);
  const [copied, setCopied] = useState(false);
  const [copiedTurnIdx, setCopiedTurnIdx] = useState(null);
  const [activeSpeakingTurn, setActiveSpeakingTurn] = useState(null);
  const [isSynthesizing, setIsSynthesizing] = useState(false);

  const utteranceRef = useRef(null);
  const hasSpeechSynthesis = typeof window !== 'undefined' && 'speechSynthesis' in window;

  useEffect(() => {
    return () => {
      if (hasSpeechSynthesis) {
        window.speechSynthesis.cancel();
      }
    };
  }, [hasSpeechSynthesis]);

  const effectiveTitle = documentTitle || notebookTitle || 'Study Session';

  // Compute detailed audio script
  const effectiveAudio = (audioOverview && audioOverview.script && audioOverview.isDetailed) ? audioOverview : (() => {
    const script = buildDetailedDialogueScript({
      docName: documentTitle,
      nbTitle: notebookTitle,
      sumObj: summary,
      isInstitutional,
      activeDoc: activeDocument
    });
    const words = script.split(/\s+/).length;
    const estMinutes = Math.max(4, Math.ceil(words / 140));

    return {
      title: `Audio Overview: ${effectiveTitle}`,
      duration: `${estMinutes}:00`,
      speaker: isInstitutional ? "Dr. Alok Verma & AI Host Priya" : "Academic Copilot & AI Host",
      script,
      isDetailed: true
    };
  })();

  // Parse script into structured dialog turns
  const dialogueTurns = (effectiveAudio.script || '')
    .split(/\n\s*\n/)
    .map((chunk, idx) => {
      const match = chunk.match(/^\[([^\]]+)\]:\s*([\s\S]*)$/);
      if (match) {
        const rawSpeaker = match[1].trim();
        const isHost = /Priya|Host/i.test(rawSpeaker);
        let role = isHost ? 'Student Reviewer' : 'CET Academic Faculty';
        let avatar = isHost ? '🎙️' : '🏛️';
        if (!isInstitutional) {
          role = isHost ? 'Study Host' : 'Concept Analyst';
          avatar = isHost ? '🎙️' : '🎓';
        }
        return {
          id: `turn-${idx}`,
          speaker: rawSpeaker,
          role,
          isHost,
          avatar,
          text: match[2].trim()
        };
      }
      return {
        id: `turn-${idx}`,
        speaker: isInstitutional ? 'Academic Mentor' : 'Study Copilot',
        role: isInstitutional ? 'CET Faculty' : 'Concept Analyst',
        isHost: true,
        avatar: isInstitutional ? '🎙️' : '🎓',
        text: chunk.trim()
      };
    })
    .filter(t => t.text.length > 0);

  // Pre-clean dialogue script for natural speech delivery
  const cleanSpeechText = effectiveAudio.script
    .replace(/\[(?:Host|Guest|Speaker|Priya|Dr\. Alok Verma|Arjun|AI Host|Academic Copilot)[^\]]*\]:?/gi, '')
    .replace(/[#*`_~]/g, '')
    .trim();

  const startSpeakingFromText = (textToSpeak, speed = playbackSpeed, turnIndex = null) => {
    if (!hasSpeechSynthesis) {
      setErrorMsg("Web Speech API is not supported in this browser. Please use Chrome, Edge, or Safari.");
      return;
    }

    try {
      window.speechSynthesis.cancel();
      setErrorMsg(null);
      setActiveSpeakingTurn(turnIndex);

      const utterance = new SpeechSynthesisUtterance(textToSpeak);
      utterance.rate = speed;
      utterance.pitch = 1.0;

      const voices = window.speechSynthesis.getVoices();
      const preferredVoice = voices.find(v => 
        (v.lang.startsWith('en') && (v.name.includes('Natural') || v.name.includes('Google') || v.name.includes('Neural') || v.name.includes('Samantha') || v.name.includes('Daniel')))
      ) || voices.find(v => v.lang.startsWith('en'));

      if (preferredVoice) {
        utterance.voice = preferredVoice;
      }

      const utteranceLen = textToSpeak.length || 1;
      utterance.onboundary = (e) => {
        if (e.charIndex !== undefined && utteranceLen > 0) {
          setCharProgress(Math.min(100, Math.round((e.charIndex / utteranceLen) * 100)));
        }
      };

      utterance.onend = () => {
        setIsPlaying(false);
        setIsPaused(false);
        setActiveSpeakingTurn(null);
        setCharProgress(100);
      };

      utterance.onerror = (e) => {
        if (e.error !== 'canceled' && e.error !== 'interrupted') {
          console.warn("Speech synthesis error:", e);
          setErrorMsg(`Playback issue: ${e.error || 'Speech failed'}`);
        }
        setIsPlaying(false);
        setIsPaused(false);
        setActiveSpeakingTurn(null);
      };

      utteranceRef.current = utterance;
      window.speechSynthesis.speak(utterance);
      setIsPlaying(true);
      setIsPaused(false);
    } catch (err) {
      console.error("Speech invocation failed:", err);
      setErrorMsg("Failed to start speech synthesis engine.");
      setIsPlaying(false);
      setIsPaused(false);
      setActiveSpeakingTurn(null);
    }
  };

  const handleTogglePlay = () => {
    if (!hasSpeechSynthesis) {
      setErrorMsg("Speech synthesis is unavailable in your browser.");
      return;
    }

    if (isPlaying && !isPaused) {
      window.speechSynthesis.pause();
      setIsPaused(true);
      setIsPlaying(false);
    } else if (isPaused) {
      window.speechSynthesis.resume();
      setIsPaused(false);
      setIsPlaying(true);
    } else {
      startSpeakingFromText(cleanSpeechText, playbackSpeed, null);
    }
  };

  const handleStop = () => {
    if (hasSpeechSynthesis) {
      window.speechSynthesis.cancel();
    }
    setIsPlaying(false);
    setIsPaused(false);
    setCharProgress(0);
    setActiveSpeakingTurn(null);
  };

  const handleSetSpecificSpeed = (newSpeed) => {
    setPlaybackSpeed(newSpeed);
    if (isPlaying && !isPaused) {
      startSpeakingFromText(cleanSpeechText, newSpeed, activeSpeakingTurn);
    }
  };

  const handleSynthesizeAudio = async () => {
    handleStop();
    setIsSynthesizing(true);
    setErrorMsg(null);

    try {
      let currentSummary = summary;
      // If summary is missing, generate detailed summary via AI API
      if ((!currentSummary || !currentSummary.executiveSummary) && notebookId) {
        try {
          const freshSummary = await generateDocumentSummary(notebookId, documentId, 'detailed');
          if (freshSummary && freshSummary.executiveSummary) {
            currentSummary = freshSummary;
            if (onSaveSummary) {
              onSaveSummary(freshSummary);
            }
          }
        } catch (apiErr) {
          console.warn("Could not auto-generate detailed summary from API, using extracted document fallback:", apiErr);
        }
      }

      const newScript = buildDetailedDialogueScript({
        docName: documentTitle,
        nbTitle: notebookTitle,
        sumObj: currentSummary,
        isInstitutional,
        activeDoc: activeDocument
      });

      const wordCount = newScript.split(/\s+/).length;
      const estMinutes = Math.max(4, Math.ceil(wordCount / 140));

      const updatedAudio = {
        title: `Audio Overview: ${effectiveTitle}`,
        duration: `${estMinutes}:00`,
        speaker: isInstitutional ? "Dr. Alok Verma & AI Host Priya" : "Academic Copilot & AI Host",
        script: newScript,
        documentTitle: effectiveTitle,
        isDetailed: true
      };

      if (onSaveAudioOverview) {
        onSaveAudioOverview(updatedAudio);
      }
    } catch (err) {
      console.error("Audio synthesis error:", err);
      setErrorMsg("Failed to synthesize detailed audio overview.");
    } finally {
      setIsSynthesizing(false);
    }
  };

  const handleCopyScript = () => {
    if (!effectiveAudio.script) return;
    navigator.clipboard?.writeText(effectiveAudio.script);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const handleDownloadScript = () => {
    if (!effectiveAudio.script) return;
    const markdown = `# ${effectiveAudio.title || 'CET AI Spoken Audio Deep-Dive'}
Source: ${effectiveTitle}
Speakers: ${effectiveAudio.speaker || (isInstitutional ? 'Dr. Alok Verma & AI Host Priya' : 'Academic Copilot & AI Host')}

---

${effectiveAudio.script}
`;
    const blob = new Blob([markdown], { type: 'text/markdown' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${effectiveTitle.replace(/[^a-zA-Z0-9]/g, '_')}_Audio_Script.md`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const handlePlayTurn = (turn, idx) => {
    const cleaned = turn.text.replace(/[#*`_~]/g, '').trim();
    startSpeakingFromText(cleaned, playbackSpeed, idx);
  };

  const handleCopyTurn = (turn, idx) => {
    navigator.clipboard?.writeText(`[${turn.speaker}]: ${turn.text}`);
    setCopiedTurnIdx(idx);
    setTimeout(() => setCopiedTurnIdx(null), 2000);
  };

  return (
    <div className="audio-overview-container animate-fade-in">
      {/* Sleek Action Toolbar */}
      <div className="audio-overview-header card">
        <div className="audio-header-left">
          <span className="audio-header-pill">
            <Sparkles size={13} className="text-gold" />
            <span>Spoken Capsule</span>
          </span>
          <span className="audio-header-source font-mono" title={effectiveTitle}>
            {effectiveTitle}
          </span>
        </div>

        <div className="audio-header-actions">
          <button 
            type="button"
            className="btn btn-gold btn-xs"
            onClick={handleSynthesizeAudio}
            disabled={isSynthesizing}
            title="Re-synthesize detailed audio podcast dialogue using latest summary & notes"
          >
            {isSynthesizing ? (
              <>
                <Loader2 size={12} className="animate-spin" />
                <span>Synthesizing...</span>
              </>
            ) : (
              <>
                <RefreshCw size={12} />
                <span>{audioOverview?.script ? 'Re-Synthesize' : 'Synthesize'}</span>
              </>
            )}
          </button>

          <button 
            type="button"
            className="btn btn-secondary btn-xs"
            onClick={handleCopyScript}
            title="Copy entire dialogue transcript"
          >
            {copied ? <Check size={12} className="text-success" /> : <Copy size={12} />}
            <span>{copied ? 'Copied' : 'Copy'}</span>
          </button>

          <button 
            type="button"
            className="btn btn-ghost btn-xs text-muted"
            onClick={handleDownloadScript}
            title="Download script as markdown file"
          >
            <Download size={13} />
          </button>
        </div>
      </div>

      {/* Main Glassmorphic Podcast Player Card */}
      <div className="audio-player-card">
        {/* Top Status & Equalizer Bar */}
        <div className="player-top-row">
          <div className="player-status-tag">
            {/* Animated Equalizer Bars */}
            <div className={`soundwave-container ${isPlaying ? 'soundwave-playing' : ''}`}>
              <div className="soundwave-bar"></div>
              <div className="soundwave-bar"></div>
              <div className="soundwave-bar"></div>
              <div className="soundwave-bar"></div>
              <div className="soundwave-bar"></div>
              <div className="soundwave-bar"></div>
              <div className="soundwave-bar"></div>
              <div className="soundwave-bar"></div>
              <div className="soundwave-bar"></div>
              <div className="soundwave-bar"></div>
            </div>
            <span>
              {isPlaying ? 'Synthesizing Spoken Dialogue...' : isPaused ? 'Audio Paused' : 'Interactive Audio Capsule'}
            </span>
          </div>

          <span className="persona-chip font-mono">
            {hasSpeechSynthesis ? 'Web Speech Engine' : 'Audio Unavailable'}
          </span>
        </div>

        {/* Title */}
        <h3 className="player-title">{effectiveAudio.title || effectiveTitle}</h3>

        {/* Speaker Persona Badges (Displayed ONLY for verified institutional records; removed for user-uploaded documents) */}
        {isInstitutional && (
          <div className="player-persona-row animate-fade-in">
            <span className="persona-chip">
              <span>🎙️</span>
              <strong>Priya</strong> (Student Host)
            </span>
            <span className="persona-chip">
              <span>🏛️</span>
              <strong>Dr. Alok Verma</strong> (CET Academic Mentor)
            </span>
          </div>
        )}

        {/* Error Notification */}
        {errorMsg && (
          <div className="audio-error-banner" style={{ background: '#7f1d1d', color: '#fecaca', padding: '6px 10px', borderRadius: '4px', fontSize: '0.75rem', marginBottom: '12px', display: 'flex', alignItems: 'center', gap: '6px' }}>
            <AlertCircle size={14} />
            <span>{errorMsg}</span>
          </div>
        )}

        {/* Interactive Timeline & Progress */}
        <div className="player-scrub-section">
          <div 
            className="player-progress-bar-bg" 
            onClick={(e) => {
              const rect = e.currentTarget.getBoundingClientRect();
              const clickX = e.clientX - rect.left;
              const ratio = Math.max(0, Math.min(1, clickX / rect.width));
              const nextPct = Math.round(ratio * 100);
              setCharProgress(nextPct);
              if (isPlaying && !isPaused && hasSpeechSynthesis) {
                const rawOffset = Math.floor(ratio * cleanSpeechText.length);
                const wordBoundary = rawOffset > 0 ? cleanSpeechText.indexOf(' ', rawOffset) : 0;
                const startIdx = wordBoundary === -1 ? 0 : Math.min(wordBoundary + 1, cleanSpeechText.length - 1);
                startSpeakingFromText(cleanSpeechText.slice(startIdx), playbackSpeed, null);
              }
            }}
            title={`Speech progress: ${charProgress}% (click to seek)`}
          >
            <div 
              className="player-progress-bar-fill" 
              style={{ width: `${charProgress}%` }}
            />
          </div>
          <div className="player-time-row">
            <span>{charProgress}% spoken</span>
            <span>Est. ~{effectiveAudio.duration || '5:30'} min</span>
          </div>
        </div>

        {/* Speed Selector Pill Row & Main Deck Controls */}
        <div className="player-deck-container">
          <div className="speed-pills-row" title="Select narration playback speed">
            <span className="speed-selector-label">
              <Gauge size={12} />
              <span>Speed:</span>
            </span>
            {[0.75, 1, 1.25, 1.5, 2].map(speed => (
              <button
                key={speed}
                type="button"
                className={`speed-pill-btn ${playbackSpeed === speed ? 'active' : ''}`}
                onClick={() => handleSetSpecificSpeed(speed)}
                title={`Play dialogue at ${speed}x speed`}
              >
                {speed}x
              </button>
            ))}
          </div>

          <div className="player-controls-row">
            <button 
              type="button"
              className="control-icon-btn"
              onClick={() => { handleStop(); startSpeakingFromText(cleanSpeechText, playbackSpeed, null); }}
              title="Restart dialogue from the beginning"
              aria-label="Restart audio"
            >
              <RotateCcw size={16} />
            </button>

            <button 
              type="button"
              className={`player-play-btn ${isPlaying ? 'btn-active-pulse' : ''}`}
              onClick={handleTogglePlay}
              aria-label={isPlaying ? 'Pause spoken audio' : 'Play spoken overview'}
              title={isPlaying ? 'Pause' : isPaused ? 'Resume' : 'Play Spoken Overview'}
            >
              {isPlaying ? <Pause size={24} /> : <Play size={24} style={{ marginLeft: '3px' }} />}
            </button>

            <button 
              type="button"
              className="control-icon-btn"
              onClick={handleStop}
              title="Stop audio playback"
              aria-label="Stop audio"
            >
              <Square size={16} />
            </button>
          </div>
        </div>
      </div>

      {/* Structured Synced Dialogue Transcript Card */}
      <div className="transcript-card card">
        <div className="transcript-header-row">
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <Headphones size={16} className="text-navy" />
            <h4 style={{ margin: 0, fontSize: '0.95rem', fontWeight: 700 }}>
              Spoken Dialogue Transcript
            </h4>
          </div>
          <span className="badge badge-navy font-mono text-xs">
            {dialogueTurns.length} Turns
          </span>
        </div>

        <div className="transcript-dialogue-list">
          {dialogueTurns.map((turn, idx) => {
            const isSpeakingThisTurn = activeSpeakingTurn === idx;
            return (
              <div 
                key={turn.id} 
                className={`transcript-turn ${turn.isHost ? 'turn-host' : 'turn-guest'} ${isSpeakingThisTurn ? 'turn-speaking-active' : ''}`}
              >
                <div className="turn-avatar-box">
                  {turn.avatar}
                </div>
                
                <div className="turn-content">
                  <div className="turn-speaker-row">
                    <div>
                      <span className="turn-speaker-name">{turn.speaker}</span>
                      <span className="turn-role-tag"> • {turn.role}</span>
                    </div>

                    <div className="turn-actions">
                      <button 
                        type="button"
                        className="turn-play-btn"
                        onClick={() => handlePlayTurn(turn, idx)}
                        title="Listen to this line"
                      >
                        <Play size={11} />
                        <span>Listen</span>
                      </button>
                      <button 
                        type="button"
                        className="turn-play-btn"
                        onClick={() => handleCopyTurn(turn, idx)}
                        title="Copy this line"
                      >
                        {copiedTurnIdx === idx ? <Check size={11} className="text-success" /> : <Copy size={11} />}
                      </button>
                    </div>
                  </div>

                  <p className="turn-text">{turn.text}</p>
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}
