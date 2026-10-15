import React, { useState } from 'react';
import Navbar from './components/common/Navbar';
import Footer from './components/common/Footer';
import Toast from './components/common/Toast';
import LandingPage from './components/landing/LandingPage';
import DashboardView from './components/dashboard/DashboardView';
import WorkspaceView from './components/workspace/WorkspaceView';
import InstitutionalAssistantView from './components/assistant/InstitutionalAssistantView';
import StudyToolsHubView from './components/tools/StudyToolsHubView';
import AboutView from './components/about/AboutView';
import CreateNotebookModal from './components/dashboard/CreateNotebookModal';
import UploadModal from './components/workspace/UploadModal';
import { StorageService } from './services/storage';
import './App.css';

export default function App() {
  const [activeRoute, setActiveRoute] = useState('home'); // 'home' | 'assistant' | 'dashboard' | 'workspace' | 'tools' | 'about'
  const [notebooks, setNotebooks] = useState(() => StorageService.getNotebooks());
  const [documents, setDocuments] = useState(() => StorageService.getDocuments());
  const [activeNotebookId, setActiveNotebookId] = useState(() => StorageService.getActiveNotebookId());
  
  const [workspaceInitialTab, setWorkspaceInitialTab] = useState('summary');
  const [assistantInitialQuery, setAssistantInitialQuery] = useState('');

  const [isCreateModalOpen, setIsCreateModalOpen] = useState(false);
  const [isUploadModalOpen, setIsUploadModalOpen] = useState(false);
  const [toasts, setToasts] = useState([]);

  // Toast Helper
  const addToast = (type, title, message) => {
    const id = `toast-${Date.now()}-${Math.random()}`;
    const newToast = { id, type, title, message };
    setToasts(prev => [...prev, newToast]);

    setTimeout(() => {
      setToasts(prev => prev.filter(t => t.id !== id));
    }, 4500);
  };

  const dismissToast = (id) => {
    setToasts(prev => prev.filter(t => t.id !== id));
  };

  // Sync notebooks to storage
  const updateNotebooksAndSave = (updatedList) => {
    setNotebooks(updatedList);
    StorageService.saveNotebooks(updatedList);
  };

  const handleNavigate = (route, options = {}) => {
    setActiveRoute(route);
    if (options.initialTab) {
      setWorkspaceInitialTab(options.initialTab);
    }
    if (options.initialQuery) {
      setAssistantInitialQuery(options.initialQuery);
    }
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const handleSelectNotebook = (id, tab = 'summary') => {
    setActiveNotebookId(id);
    StorageService.setActiveNotebookId(id);
    setWorkspaceInitialTab(tab);
    setActiveRoute('workspace');
    window.scrollTo({ top: 0, behavior: 'smooth' });
  };

  const handleCreateNotebook = (newNotebook) => {
    const updated = [newNotebook, ...notebooks];
    updateNotebooksAndSave(updated);
    setActiveNotebookId(newNotebook.id);
    StorageService.setActiveNotebookId(newNotebook.id);
    setActiveRoute('workspace');
    addToast('success', 'Notebook Created!', `"${newNotebook.title}" has been launched in the workspace.`);
  };

  const handleDeleteNotebook = (id) => {
    const target = notebooks.find(n => n.id === id);
    const updated = notebooks.filter(n => n.id !== id);
    updateNotebooksAndSave(updated);

    if (activeNotebookId === id && updated.length > 0) {
      setActiveNotebookId(updated[0].id);
      StorageService.setActiveNotebookId(updated[0].id);
    }
    addToast('info', 'Notebook Deleted', `"${target?.title || 'Notebook'}" was removed.`);
  };

  const handleResetDefaults = () => {
    const defaults = StorageService.resetToDefaults();
    setNotebooks(defaults.notebooks);
    setDocuments(defaults.documents);
    setActiveNotebookId(defaults.activeNotebookId);
    addToast('info', 'Defaults Restored', 'Official sample notebooks and curriculums have been reset.');
  };

  const handleUploadSuccess = (newDoc) => {
    const updatedDocs = StorageService.saveCustomDocument(newDoc);
    setDocuments(updatedDocs);

    // Attach to current active notebook
    const activeNb = notebooks.find(n => n.id === activeNotebookId);
    if (activeNb) {
      const updatedNotebooks = notebooks.map(nb => {
        if (nb.id === activeNotebookId) {
          return {
            ...nb,
            documentId: newDoc.id,
            documentTitle: newDoc.filename,
            documentCount: (nb.documentCount || 1) + 1,
            lastModified: 'Just now'
          };
        }
        return nb;
      });
      updateNotebooksAndSave(updatedNotebooks);
    }

    addToast('success', 'Document Ingested!', `"${newDoc.filename}" (${newDoc.pageCount} pages) is now attached to your workspace.`);
  };

  const handleUpdateNotebookTitle = (notebookId, newTitle) => {
    const updated = notebooks.map(nb => {
      if (nb.id === notebookId) {
        return { ...nb, title: newTitle };
      }
      return nb;
    });
    updateNotebooksAndSave(updated);
    addToast('info', 'Title Updated', `Notebook renamed to "${newTitle}".`);
  };

  const handleSwitchDocument = (notebookId, docId) => {
    const selectedDoc = documents.find(d => d.id === docId);
    const updated = notebooks.map(nb => {
      if (nb.id === notebookId) {
        return { 
          ...nb, 
          documentId: docId, 
          documentTitle: selectedDoc?.filename || nb.documentTitle 
        };
      }
      return nb;
    });
    updateNotebooksAndSave(updated);
    addToast('info', 'Document Switched', `Active source changed to "${selectedDoc?.filename}".`);
  };

  const handleAddChatMessage = (notebookId, message) => {
    const updated = notebooks.map(nb => {
      if (nb.id === notebookId) {
        return {
          ...nb,
          chatHistory: [...(nb.chatHistory || []), message],
          lastModified: 'Just now'
        };
      }
      return nb;
    });
    updateNotebooksAndSave(updated);
  };

  const handleClearChatHistory = (notebookId) => {
    const updated = notebooks.map(nb => {
      if (nb.id === notebookId) {
        return {
          ...nb,
          chatHistory: []
        };
      }
      return nb;
    });
    updateNotebooksAndSave(updated);
    addToast('info', 'Chat Cleared', 'Conversation history has been reset for this notebook.');
  };

  const handleSelectQuickQuery = (query) => {
    setAssistantInitialQuery(query);
    setActiveRoute('assistant');
  };

  const currentNotebook = notebooks.find(n => n.id === activeNotebookId) || notebooks[0];

  return (
    <div className="app-root">
      {/* Universal Navbar */}
      <Navbar
        activeRoute={activeRoute}
        onNavigate={handleNavigate}
        onOpenCreateModal={() => setIsCreateModalOpen(true)}
      />

      {/* Main Content Area */}
      <main className="main-content-wrapper">
        {activeRoute === 'home' && (
          <LandingPage
            onNavigate={handleNavigate}
            onSelectQuickQuery={handleSelectQuickQuery}
            onOpenCreateModal={() => setIsCreateModalOpen(true)}
          />
        )}

        {activeRoute === 'dashboard' && (
          <DashboardView
            notebooks={notebooks}
            onSelectNotebook={handleSelectNotebook}
            onOpenCreateModal={() => setIsCreateModalOpen(true)}
            onOpenUploadModal={() => setIsUploadModalOpen(true)}
            onDeleteNotebook={handleDeleteNotebook}
            onResetDefaults={handleResetDefaults}
            onNavigate={handleNavigate}
          />
        )}

        {activeRoute === 'workspace' && (
          <WorkspaceView
            notebook={currentNotebook}
            allDocuments={documents}
            onBackToDashboard={() => handleNavigate('dashboard')}
            onUpdateNotebookTitle={handleUpdateNotebookTitle}
            onSwitchDocument={handleSwitchDocument}
            onOpenUploadModal={() => setIsUploadModalOpen(true)}
            onAddChatMessage={handleAddChatMessage}
            onClearChatHistory={handleClearChatHistory}
            initialStudioTab={workspaceInitialTab}
          />
        )}

        {activeRoute === 'assistant' && (
          <InstitutionalAssistantView
            initialQuery={assistantInitialQuery}
            onOpenNotebook={handleSelectNotebook}
          />
        )}

        {activeRoute === 'tools' && (
          <StudyToolsHubView
            notebooks={notebooks}
            activeNotebookId={activeNotebookId}
            onSelectNotebook={setActiveNotebookId}
            onOpenWorkspace={handleSelectNotebook}
          />
        )}

        {activeRoute === 'about' && (
          <AboutView />
        )}
      </main>

      {/* Universal Footer */}
      <Footer onNavigate={handleNavigate} />

      {/* Modals & Overlays */}
      <CreateNotebookModal
        isOpen={isCreateModalOpen}
        onClose={() => setIsCreateModalOpen(false)}
        onCreate={handleCreateNotebook}
        availableDocuments={documents}
      />

      <UploadModal
        isOpen={isUploadModalOpen}
        onClose={() => setIsUploadModalOpen(false)}
        onUploadSuccess={handleUploadSuccess}
        currentNotebookTitle={currentNotebook?.title}
      />

      {/* Toast Notification Container */}
      <Toast toasts={toasts} onDismiss={dismissToast} />
    </div>
  );
}
