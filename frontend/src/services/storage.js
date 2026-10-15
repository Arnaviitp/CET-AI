import { INITIAL_NOTEBOOKS, PRELOADED_DOCUMENTS } from '../data/cetData';

const STORAGE_KEY_NOTEBOOKS = 'cet_ai_notebooks_v1';
const STORAGE_KEY_DOCS = 'cet_ai_documents_v1';
const STORAGE_KEY_ACTIVE_NB = 'cet_ai_active_notebook_v1';

export const StorageService = {
  getNotebooks: () => {
    try {
      const stored = localStorage.getItem(STORAGE_KEY_NOTEBOOKS);
      if (stored) {
        return JSON.parse(stored);
      }
    } catch (e) {
      console.warn("Storage access failed, using memory:", e);
    }
    // Default fallback
    return INITIAL_NOTEBOOKS;
  },

  saveNotebooks: (notebooks) => {
    try {
      localStorage.setItem(STORAGE_KEY_NOTEBOOKS, JSON.stringify(notebooks));
    } catch (e) {
      console.warn("Failed to save notebooks:", e);
    }
  },

  getDocuments: () => {
    try {
      const stored = localStorage.getItem(STORAGE_KEY_DOCS);
      if (stored) {
        const customDocs = JSON.parse(stored);
        // Combine preloaded and custom
        return [...PRELOADED_DOCUMENTS, ...customDocs];
      }
    } catch (e) {
      console.warn("Storage access failed for docs:", e);
    }
    return PRELOADED_DOCUMENTS;
  },

  saveCustomDocument: (newDoc) => {
    try {
      const stored = localStorage.getItem(STORAGE_KEY_DOCS);
      const customDocs = stored ? JSON.parse(stored) : [];
      customDocs.unshift(newDoc);
      localStorage.setItem(STORAGE_KEY_DOCS, JSON.stringify(customDocs));
      return [...PRELOADED_DOCUMENTS, ...customDocs];
    } catch (e) {
      console.warn("Failed to save custom doc:", e);
      return PRELOADED_DOCUMENTS;
    }
  },

  getActiveNotebookId: () => {
    try {
      return localStorage.getItem(STORAGE_KEY_ACTIVE_NB) || "nb-aics-dsa";
    } catch {
      return "nb-aics-dsa";
    }
  },

  setActiveNotebookId: (id) => {
    try {
      localStorage.setItem(STORAGE_KEY_ACTIVE_NB, id);
    } catch (e) {
      console.warn("Failed to set active notebook id:", e);
    }
  },

  resetToDefaults: () => {
    try {
      localStorage.removeItem(STORAGE_KEY_NOTEBOOKS);
      localStorage.removeItem(STORAGE_KEY_DOCS);
      localStorage.removeItem(STORAGE_KEY_ACTIVE_NB);
    } catch (e) {
      console.warn("Failed to reset storage:", e);
    }
    return {
      notebooks: INITIAL_NOTEBOOKS,
      documents: PRELOADED_DOCUMENTS,
      activeNotebookId: "nb-aics-dsa"
    };
  }
};
