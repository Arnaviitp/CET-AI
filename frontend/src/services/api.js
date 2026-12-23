/**
 * IITP CET AI — Frontend API Client (services/api.js)
 * ---------------------------------------------------
 * This module connects the React frontend to the FastAPI backend (/api routes).
 *
 * Core Subsystems Covered:
 *   1. Institutional Chatbot (/api/chat): Sends student questions about CET policies to verified RAG backend.
 *   2. Notebook Lifecycle (/api/notebooks): Fetches, creates, renames, and deletes notebooks.
 *   3. Document Ingestion (/api/notebooks/{id}/documents):
 *      - Uploads multipart PDF files for PyMuPDF extraction and FAISS vector indexing.
 *      - Fetches extracted pages for in-app reading.
 *   4. Grounded Document QA (/api/notebooks/{id}/chat): Sends student questions grounded in notebook PDFs.
 *   5. AI Study Tools (/api/notebooks/{id}/study/*):
 *      - Summaries, diagnostic quizzes, 3D flashcards, and exam study guides.
 *   6. Artifact Persistence (/api/notebooks/{id}/artifacts): Saves generated study materials to SQLite.
 *   7. Offline Fallback: If backend is temporarily offline, provides verified local responses.
 */

import { CET_KNOWLEDGE_QA, CET_INSTITUTION_INFO } from '../data/cetData';

// Uses VITE_API_URL in split deployments; defaults to relative '/api' for Vite proxy and same-origin deployments
const API_ORIGIN = (import.meta.env.VITE_API_URL || '').trim().replace(/\/+$/, '');
const API_BASE_URL = API_ORIGIN
  ? (API_ORIGIN.endsWith('/api') ? API_ORIGIN : `${API_ORIGIN}/api`)
  : '/api';

/**
 * Sends a query to the CET AI Chatbot backend.
 * @param {string} query The student or applicant question
 * @param {string} sessionId Active session ID
 * @param {string} documentId Optional specific document context
 * @returns {Promise<{text: string, citations: Array, verified: boolean, engine: string}>}
 */
export async function sendChatMessage(query, sessionId = null, documentId = null) {
  try {
    const res = await fetch(`${API_BASE_URL}/chat`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        query: query.trim(),
        session_id: sessionId,
        document_id: documentId,
      }),
    });

    if (res.ok) {
      const data = await res.json();
      return {
        success: true,
        text: data.response,
        citations: data.citations || [],
        verified: data.verified,
        confidence: data.confidence,
        engine: data.engine,
        sessionId: data.session_id,
        retrievalCount: data.retrieval_count,
        disclaimer: data.disclaimer
      };
    } else {
      const errData = await res.json().catch(() => ({}));
      const errorMsg = errData.detail || `Server returned status ${res.status}`;
      return {
        success: false,
        error: errorMsg,
        ...localFallback(query)
      };
    }
  } catch (err) {
    console.warn("Backend API unreachable, using local fallback dataset:", err);
    return {
      success: false,
      isOfflineFallback: true,
      ...localFallback(query)
    };
  }
}

/**
 * Checks backend health status and active LLM configuration.
 */
export async function checkBackendHealth() {
  try {
    const res = await fetch(`${API_BASE_URL}/health`, { signal: AbortSignal.timeout(3000) });
    if (res.ok) {
      return await res.json();
    }
    return { status: 'offline' };
  } catch (err) {
    return { status: 'offline', error: err.message };
  }
}

/**
 * Fetches the indexed verified documents catalog.
 */
export async function fetchKnowledgeCatalog() {
  try {
    const res = await fetch(`${API_BASE_URL}/knowledge`);
    if (res.ok) {
      return await res.json();
    }
    return null;
  } catch (err) {
    console.warn("Could not fetch knowledge catalog:", err);
    return null;
  }
}

/**
 * Offline fallback generator using embedded verified knowledge dataset.
 */
function localFallback(query) {
  const qLower = query.toLowerCase();
  const matched = CET_KNOWLEDGE_QA.find(item => 
    item.keywords.some(k => qLower.includes(k))
  );

  if (matched) {
    return {
      text: matched.answer,
      citations: matched.citations.map(c => ({
        doc_title: c.docName,
        source_url: CET_INSTITUTION_INFO.portalUrl,
        page: c.page,
        label: c.label,
        retrieval_date: '2026-12-09'
      })),
      verified: true,
      engine: 'local-offline-dataset'
    };
  }

  return {
    text: `Based on verified public records at the **IIT Patna Centre for Educational Technology**:\n\nRegarding "${query}", please consult the official IIT Patna Hybrid Programs portal at [iitp-cep.in](${CET_INSTITUTION_INFO.portalUrl}) (or UG portal [cet.iitp.ac.in](${CET_INSTITUTION_INFO.ugPortalUrl})) or contact \`${CET_INSTITUTION_INFO.email}\`.\n\n*Disclaimer: CET AI is an independent academic prototype and is not officially endorsed by IIT Patna.*`,
    citations: [
      {
        doc_title: "IIT Patna Hybrid & CET Portal",
        source_url: CET_INSTITUTION_INFO.portalUrl,
        page: 1,
        label: "Official iitp-cep.in Portal",
        retrieval_date: "2026-12-09"
      }
    ],
    verified: false,
    engine: 'local-offline-dataset'
  };
}

/**
 * Uploads a PDF document to a notebook for PyMuPDF extraction & FAISS vectorization.
 */
export async function uploadNotebookDocument(notebookId, file) {
  const formData = new FormData();
  formData.append('file', file);

  const res = await fetch(`${API_BASE_URL}/notebooks/${notebookId}/documents/upload`, {
    method: 'POST',
    body: formData,
  });

  if (!res.ok) {
    const errData = await res.json().catch(() => ({}));
    throw new Error(errData.detail || `Upload failed with status ${res.status}`);
  }

  return await res.json();
}

/**
 * Fetches all documents attached to a notebook.
 */
export async function fetchNotebookDocuments(notebookId) {
  try {
    const res = await fetch(`${API_BASE_URL}/notebooks/${notebookId}/documents`);
    if (res.ok) {
      return await res.json();
    }
    return [];
  } catch (err) {
    console.warn("Failed to fetch notebook documents from backend:", err);
    return [];
  }
}

/**
 * Fetches extracted pages for an active document to view in the DocumentPanel.
 */
export async function fetchNotebookDocumentPages(notebookId, documentId) {
  try {
    const res = await fetch(`${API_BASE_URL}/notebooks/${notebookId}/documents/${documentId}/pages`);
    if (res.ok) {
      return await res.json();
    }
    return [];
  } catch (err) {
    console.warn("Failed to fetch document pages from backend:", err);
    return [];
  }
}

/**
 * Deletes a document from a notebook and rebuilds its vector index.
 */
export async function deleteNotebookDocument(notebookId, documentId) {
  const res = await fetch(`${API_BASE_URL}/notebooks/${notebookId}/documents/${documentId}`, {
    method: 'DELETE',
  });

  if (!res.ok) {
    const errData = await res.json().catch(() => ({}));
    throw new Error(errData.detail || `Delete failed with status ${res.status}`);
  }

  return await res.json();
}

/**
 * Sends a student query grounded in the notebook's uploaded study materials.
 */
export async function sendNotebookChatMessage(notebookId, query, sessionId = null, history = [], documentId = null) {
  try {
    const res = await fetch(`${API_BASE_URL}/notebooks/${notebookId}/chat`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        query: query.trim(),
        session_id: sessionId,
        chat_history: history.map(h => ({ sender: h.sender, text: h.text })),
        document_id: documentId
      }),
    });

    if (res.ok) {
      const data = await res.json();
      return {
        success: true,
        text: data.response,
        citations: data.citations || [],
        verified: data.verified,
        confidence: data.confidence,
        engine: data.engine,
        sessionId: data.session_id,
        retrievalCount: data.retrieval_count,
      };
    } else {
      const errData = await res.json().catch(() => ({}));
      return {
        success: false,
        error: errData.detail || `Server returned error ${res.status}`,
        text: errData.detail || "Error connecting to study copilot."
      };
    }
  } catch (err) {
    console.warn("Backend notebook chat unreachable:", err);
    return {
      success: false,
      error: err.message,
      text: "Unable to contact the backend QA service. Please check your server connection."
    };
  }
}

/**
 * Notebook CRUD
 */
export async function fetchAllNotebooks() {
  try {
    const res = await fetch(`${API_BASE_URL}/notebooks`);
    if (res.ok) {
      return await res.json();
    }
    return null;
  } catch {
    return null;
  }
}

export async function createBackendNotebook(title, description = '', programTag = 'General') {
  const res = await fetch(`${API_BASE_URL}/notebooks`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ title, description, program_tag: programTag }),
  });
  if (!res.ok) {
    const errData = await res.json().catch(() => ({}));
    throw new Error(errData.detail || `Failed to create notebook (HTTP ${res.status})`);
  }
  return await res.json();
}

export async function updateBackendNotebookTitle(notebookId, newTitle) {
  try {
    const res = await fetch(`${API_BASE_URL}/notebooks/${notebookId}`, {
      method: 'PATCH',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ title: newTitle }),
    });
    if (res.ok) {
      return await res.json();
    }
  } catch (err) {
    console.warn("Could not sync notebook title to backend:", err);
  }
  return null;
}

export async function deleteBackendNotebook(notebookId) {
  try {
    await fetch(`${API_BASE_URL}/notebooks/${notebookId}`, { method: 'DELETE' });
  } catch (err) {
    console.warn("Could not sync notebook deletion to backend:", err);
  }
}

/**
 * Phase 4: AI Study Tools APIs
 */
export async function generateDocumentSummary(notebookId, documentId = null, length = 'medium') {
  const res = await fetch(`${API_BASE_URL}/notebooks/${notebookId}/study/summary`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ document_id: documentId, length }),
  });

  if (!res.ok) {
    const errData = await res.json().catch(() => ({}));
    throw new Error(errData.detail || `Summary generation failed with status ${res.status}`);
  }

  return await res.json();
}

export async function generateDiagnosticQuiz(notebookId, documentId = null, numQuestions = 5) {
  const res = await fetch(`${API_BASE_URL}/notebooks/${notebookId}/study/quiz`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ document_id: documentId, num_questions: numQuestions }),
  });

  if (!res.ok) {
    const errData = await res.json().catch(() => ({}));
    throw new Error(errData.detail || `Quiz generation failed with status ${res.status}`);
  }

  return await res.json();
}

export async function generateRevisionFlashcards(notebookId, documentId = null, numCards = 8) {
  const res = await fetch(`${API_BASE_URL}/notebooks/${notebookId}/study/flashcards`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ document_id: documentId, num_cards: numCards }),
  });

  if (!res.ok) {
    const errData = await res.json().catch(() => ({}));
    throw new Error(errData.detail || `Flashcard generation failed with status ${res.status}`);
  }

  return await res.json();
}

export async function generateComprehensiveStudyGuide(notebookId, documentId = null, targetExam = 'Semester Examination') {
  const res = await fetch(`${API_BASE_URL}/notebooks/${notebookId}/study/guide`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ document_id: documentId, target_exam: targetExam }),
  });

  if (!res.ok) {
    const errData = await res.json().catch(() => ({}));
    throw new Error(errData.detail || `Study guide generation failed with status ${res.status}`);
  }

  return await res.json();
}

export async function fetchNotebookArtifacts(notebookId, artifactType = null) {
  try {
    const url = artifactType 
      ? `${API_BASE_URL}/notebooks/${notebookId}/artifacts?artifact_type=${artifactType}`
      : `${API_BASE_URL}/notebooks/${notebookId}/artifacts`;
    const res = await fetch(url);
    if (res.ok) {
      return await res.json();
    }
  } catch (err) {
    console.warn("Failed to fetch notebook artifacts:", err);
  }
  return [];
}

export async function saveNotebookArtifact(notebookId, artifactType, content, documentId = null) {
  try {
    const res = await fetch(`${API_BASE_URL}/notebooks/${notebookId}/artifacts`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        artifact_type: artifactType,
        content: content,
        document_id: documentId
      })
    });
    if (res.ok) {
      return await res.json();
    }
  } catch (err) {
    console.warn("Failed to save artifact to backend:", err);
  }
  return null;
}

// =========================================================================
// Real-Time Server-Sent Events (SSE) Streaming Client (Feature 1)
// =========================================================================

/**
 * Consumes Server-Sent Events from a fetch ReadableStream.
 */
async function consumeSseStream(response, { onToken, onSources, onDone, onError }) {
  if (!response.body) {
    throw new Error("ReadableStream not supported by this browser.");
  }
  const reader = response.body.getReader();
  const decoder = new TextDecoder('utf-8');
  let buffer = '';
  let currentEvent = null;
  let currentData = [];

  const dispatchEvent = () => {
    if (currentEvent && currentData.length > 0) {
      const dataStr = currentData.join('\n');
      let parsed = null;
      try {
        parsed = JSON.parse(dataStr);
      } catch {
        parsed = dataStr;
      }

      if (currentEvent === 'token' && onToken) {
        onToken(parsed?.text ?? parsed);
      } else if (currentEvent === 'sources' && onSources) {
        onSources(parsed?.citations ?? parsed);
      } else if (currentEvent === 'done' && onDone) {
        onDone(parsed);
      } else if (currentEvent === 'error' && onError) {
        onError(parsed?.detail ?? parsed);
      }
    }
    currentEvent = null;
    currentData = [];
  };

  const processLine = (line) => {
    const trimmed = line.trim();
    if (!trimmed) {
      dispatchEvent();
      return;
    }
    if (trimmed.startsWith('event:')) {
      currentEvent = trimmed.substring(6).trim();
    } else if (trimmed.startsWith('data:')) {
      currentData.push(trimmed.substring(5).trim());
    }
  };

  try {
    while (true) {
      const { value, done } = await reader.read();
      if (done) break;

      buffer += decoder.decode(value, { stream: true });
      const lines = buffer.split(/\r?\n/);
      buffer = lines.pop(); // Keep incomplete line in buffer

      for (const line of lines) {
        processLine(line);
      }
    }

    // Flush decoder and any trailing buffered event when stream closes without trailing blank line
    buffer += decoder.decode();
    if (buffer.trim()) {
      for (const line of buffer.split(/\r?\n/)) {
        processLine(line);
      }
    }
    dispatchEvent();
  } finally {
    reader.releaseLock();
  }
}

/**
 * Streams an institutional chatbot answer in real-time using SSE.
 */
export async function streamChatMessage(
  query,
  sessionId = null,
  documentId = null,
  callbacks = {},
  signal = null
) {
  const { onToken, onSources, onDone, onError } = callbacks;
  try {
    const res = await fetch(`${API_BASE_URL}/chat/stream`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        query: query.trim(),
        session_id: sessionId,
        document_id: documentId,
      }),
      signal,
    });

    if (!res.ok) {
      const errData = await res.json().catch(() => ({}));
      throw new Error(errData.detail || `Server returned status ${res.status}`);
    }

    const isCacheHit = res.headers.get('x-cache') === 'HIT';

    await consumeSseStream(res, {
      onToken,
      onSources,
      onDone: (doneData) => {
        if (onDone) {
          onDone({
            ...doneData,
            cached: isCacheHit || Boolean(doneData?.cached)
          });
        }
      },
      onError
    });
  } catch (err) {
    if (err.name === 'AbortError') {
      console.log('Chat response stream aborted by user.');
      return;
    }
    console.error('Error in streamChatMessage:', err);
    if (onError) onError(err.message || 'Stream connection failed.');
    throw err;
  }
}

/**
 * Streams a notebook RAG QA answer in real-time using SSE.
 */
export async function streamNotebookChatMessage(
  notebookId,
  query,
  sessionId = null,
  history = [],
  documentId = null,
  callbacks = {},
  signal = null
) {
  const { onToken, onSources, onDone, onError } = callbacks;
  try {
    const formattedHistory = (history || []).map(h => ({
      sender: h.sender === 'user' ? 'user' : 'assistant',
      text: h.text || h.content || ''
    }));

    const res = await fetch(`${API_BASE_URL}/notebooks/${notebookId}/chat/stream`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        query: query.trim(),
        session_id: sessionId,
        document_id: documentId,
        chat_history: formattedHistory
      }),
      signal,
    });

    if (!res.ok) {
      const errData = await res.json().catch(() => ({}));
      throw new Error(errData.detail || `Server returned status ${res.status}`);
    }

    await consumeSseStream(res, {
      onToken,
      onSources,
      onDone,
      onError
    });
  } catch (err) {
    if (err.name === 'AbortError') {
      console.log('Notebook stream aborted by user.');
      return;
    }
    console.error('Error in streamNotebookChatMessage:', err);
    if (onError) onError(err.message || 'Stream connection failed.');
    throw err;
  }
}

// =========================================================================
// Anki Flashcard Package Export (Feature 3)
// =========================================================================

/**
 * Triggers Anki .apkg package export and browser file download.
 * @param {string} notebookId
 * @param {Array} flashcards
 * @param {string} documentId
 * @param {string} deckName
 */
export async function exportFlashcardsToAnki(notebookId, flashcards = null, documentId = null, deckName = null) {
  try {
    const res = await fetch(`${API_BASE_URL}/notebooks/${notebookId}/study/flashcards/export`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        flashcards: flashcards && flashcards.length > 0 ? flashcards : undefined,
        document_id: documentId || undefined,
        deck_name: deckName || undefined,
      }),
    });

    if (!res.ok) {
      const errData = await res.json().catch(() => ({}));
      throw new Error(errData.detail || `Export failed with HTTP ${res.status}`);
    }

    const blob = await res.blob();
    const disposition = res.headers.get('Content-Disposition') || '';
    const match = disposition.match(/filename="?([^"]+)"?/);
    const filename = match ? match[1] : `${deckName || 'flashcards'}_anki.apkg`;

    // Trigger browser file download
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    window.URL.revokeObjectURL(url);

    return { success: true, filename };
  } catch (err) {
    console.error('Failed to export Anki flashcards:', err);
    throw err;
  }
}

/**
 * Fetches verified CET IIT Patna programs supported by the book recommendation engine.
 */
export async function fetchSupportedCourses() {
  try {
    const res = await fetch(`${API_BASE_URL}/books/courses`);
    if (res.ok) {
      return await res.json();
    }
    return { total: 0, courses: [] };
  } catch (err) {
    console.warn("Could not fetch supported courses from backend:", err);
    return {
      total: 12,
      courses: [
        { name: "BSc Computer Science and Data Analytics (CSDA)", acronym: "CSDA", level: "UG / Bachelor of Science" },
        { name: "BSc Artificial Intelligence and Cyber Security (AICS)", acronym: "AICS", level: "UG / Bachelor of Science" },
        { name: "Bachelor of Business Administration (BBA)", acronym: "BBA", level: "UG / Management" },
        { name: "BBA - MBA (Integrated)", acronym: "BBA-MBA", level: "Integrated / Dual Degree" },
        { name: "BS - MS in Artificial Intelligence (AICS)", acronym: "BS-MS", level: "Integrated / AI Dual Degree" },
        { name: "Master of Science (MS)", acronym: "MS", level: "PG / Master of Science" },
        { name: "Master of Business Administration (MBA)", acronym: "MBA", level: "PG / Master of Business" },
        { name: "MBA Gen AI & Project Management", acronym: "MBA GenAI", level: "PG / Executive & Tech" },
        { name: "Master of Computer Applications (MCA) - Joint IIIT Ranchi & IIT Patna", acronym: "MCA (Joint)", level: "PG / Joint IIIT Ranchi & IIT Patna" },
        { name: "MTech Artificial Intelligence and Data Science Engineering", acronym: "MTech AI", level: "PG / Master of Technology" },
        { name: "MTech Computer Science and Engineering", acronym: "MTech CSE", level: "PG / Master of Technology" },
        { name: "PhD", acronym: "PhD", level: "Doctoral / Advanced Research" }
      ]
    };
  }
}

/**
 * Requests AI-curated core textbook recommendations for a given CET program.
 * @param {string} course Program name, acronym, or query string (e.g. 'CSDA')
 * @param {string} notebookId Optional notebook ID to associate
 * @param {number} count Number of recommendations to request (3-12, default 6)
 * @param {boolean} refresh Whether to bypass server cache and regenerate
 */
export async function fetchBookRecommendations(course, notebookId = null, count = 6, refresh = false) {
  try {
    const res = await fetch(`${API_BASE_URL}/books/recommend`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        course: course.trim(),
        notebook_id: notebookId || null,
        count,
        refresh
      })
    });

    if (res.ok) {
      const data = await res.json();
      return {
        status: data.status,
        course: data.course,
        data: data.data || [],
        message: data.message,
        source: data.source,
        supportedPrograms: data.supported_programs
      };
    } else {
      const err = await res.json().catch(() => ({}));
      return {
        status: 'error',
        message: err.detail || `Server returned error status ${res.status}`
      };
    }
  } catch (err) {
    console.error("Failed to fetch book recommendations:", err);
    return {
      status: 'error',
      message: `Failed to connect to recommendation server: ${err.message}`
    };
  }
}

/**
 * Fetches cached book recommendations associated with a specific notebook.
 * @param {string} notebookId
 */
export async function fetchNotebookBookRecommendations(notebookId) {
  try {
    const res = await fetch(`${API_BASE_URL}/books/notebook/${notebookId}`);
    if (res.ok) {
      return await res.json();
    }
    return { status: 'none', data: null };
  } catch (err) {
    console.warn(`Could not load saved book recommendations for notebook ${notebookId}:`, err);
    return { status: 'none', data: null };
  }
}

/**
 * Mock Viva Voce & Oral Defense
 */
export async function generateVivaQuestion(notebookId, documentId, previousTurns = []) {
  const res = await fetch(`${API_BASE_URL}/notebooks/${notebookId}/study/viva/question`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      document_id: documentId,
      previous_turns: previousTurns
    })
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || 'Failed to generate viva question.');
  }
  return await res.json();
}

export async function evaluateVivaAnswer(notebookId, documentId, question, studentAnswer, targetPoints = [], turnNumber = 1) {
  const res = await fetch(`${API_BASE_URL}/notebooks/${notebookId}/study/viva/evaluate`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      document_id: documentId,
      question,
      student_answer: studentAnswer,
      target_points: targetPoints,
      turn_number: turnNumber
    })
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || 'Failed to evaluate viva answer.');
  }
  return await res.json();
}

/**
 * Concept Mind Map Graph
 */
export async function generateConceptMindMap(notebookId, documentId) {
  const res = await fetch(`${API_BASE_URL}/notebooks/${notebookId}/study/mindmap`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      document_id: documentId
    })
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || 'Failed to generate concept mind map.');
  }
  return await res.json();
}

/**
 * Bloom's Taxonomy Cognitive Radar & Exam Readiness Cockpit
 */
export async function fetchExamReadinessAudit(notebookId, documentId) {
  const res = await fetch(`${API_BASE_URL}/notebooks/${notebookId}/study/readiness`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      document_id: documentId
    })
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || 'Failed to generate exam readiness audit.');
  }
  return await res.json();
}




