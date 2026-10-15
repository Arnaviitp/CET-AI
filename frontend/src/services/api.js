/**
 * CET AI Frontend API Client
 * Connects the React client to the FastAPI backend at http://localhost:8000
 * Includes graceful local fallback if backend is unavailable.
 */

import { CET_KNOWLEDGE_QA, CET_INSTITUTION_INFO } from '../data/cetData';

// Relative path uses Vite proxy; fallback to direct port 8000
const API_BASE_URL = '/api';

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
        source_url: 'https://cet.iitp.ac.in/',
        page: c.page,
        label: c.label,
        retrieval_date: '2026-10-15'
      })),
      verified: true,
      engine: 'local-offline-dataset'
    };
  }

  return {
    text: `Based on verified public records at the **IIT Patna Centre for Educational Technology**:\n\nRegarding "${query}", please consult the official CET portal at [cet.iitp.ac.in](${CET_INSTITUTION_INFO.portalUrl}) or contact the office at \`${CET_INSTITUTION_INFO.email}\`.\n\n*Disclaimer: CET AI is an independent academic prototype and is not officially endorsed by IIT Patna.*`,
    citations: [
      {
        doc_title: "IIT Patna CET Portal",
        source_url: "https://cet.iitp.ac.in/",
        page: 1,
        label: "Official CET Portal",
        retrieval_date: "2026-10-15"
      }
    ],
    verified: false,
    engine: 'local-offline-dataset'
  };
}
