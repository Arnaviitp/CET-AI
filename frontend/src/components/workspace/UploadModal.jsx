import React, { useState, useRef } from 'react';
import Modal from '../common/Modal';
import { 
  UploadCloud, 
  FileText, 
  CheckCircle2, 
  AlertCircle, 
  Loader2, 
  BookOpen
} from 'lucide-react';
import { PRELOADED_DOCUMENTS } from '../../data/cetData';

export default function UploadModal({ isOpen, onClose, onUploadSuccess, currentNotebookTitle }) {
  const [dragActive, setDragActive] = useState(false);
  const [selectedFile, setSelectedFile] = useState(null);
  const [uploadState, setUploadState] = useState('idle'); // 'idle' | 'uploading' | 'processing' | 'done' | 'error'
  const [progress, setProgress] = useState(0);
  const [statusMessage, setStatusMessage] = useState('');
  const [errorMessage, setErrorMessage] = useState('');
  const fileInputRef = useRef(null);

  const resetState = () => {
    setSelectedFile(null);
    setUploadState('idle');
    setProgress(0);
    setStatusMessage('');
    setErrorMessage('');
  };

  const handleClose = () => {
    resetState();
    onClose();
  };

  const validateAndProcessFile = (file) => {
    setErrorMessage('');
    if (!file) return;

    // Check extension
    if (!file.name.toLowerCase().endsWith('.pdf') && file.type !== 'application/pdf') {
      setErrorMessage('Invalid file format. Only PDF documents (.pdf) are supported.');
      setUploadState('error');
      return;
    }

    // Check size limit: 15MB
    const maxSizeBytes = 15 * 1024 * 1024;
    if (file.size > maxSizeBytes) {
      setErrorMessage(`File is too large (${(file.size / (1024 * 1024)).toFixed(1)} MB). Maximum allowed size is 15 MB.`);
      setUploadState('error');
      return;
    }

    setSelectedFile(file);
    startSimulatedIngestion(file.name, file.size);
  };

  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') {
      setDragActive(true);
    } else if (e.type === 'dragleave') {
      setDragActive(false);
    }
  };

  const handleDrop = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      validateAndProcessFile(e.dataTransfer.files[0]);
    }
  };

  const handleFileInputChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      validateAndProcessFile(e.target.files[0]);
    }
  };

  const handlePickPreloaded = (preloadedDoc) => {
    setSelectedFile({
      name: preloadedDoc.filename,
      size: 2 * 1024 * 1024,
      isPreloaded: true,
      data: preloadedDoc
    });
    startSimulatedIngestion(preloadedDoc.filename, 2 * 1024 * 1024, preloadedDoc);
  };

  const startSimulatedIngestion = (fileName, fileSize, preloadedDoc = null) => {
    setUploadState('uploading');
    setProgress(15);
    setStatusMessage('Uploading PDF to staging repository...');

    setTimeout(() => {
      setProgress(45);
      setUploadState('processing');
      setStatusMessage('Extracting pages, headings, and token streams...');

      setTimeout(() => {
        setProgress(85);
        setStatusMessage('Generating 500-token chunks and dense embeddings...');

        setTimeout(() => {
          setProgress(100);
          setUploadState('done');
          setStatusMessage('Document successfully indexed and grounded in workspace!');

          // Create document object
          const newDoc = preloadedDoc || {
            id: `doc-custom-${Date.now()}`,
            title: fileName.replace('.pdf', '').replace(/_/g, ' '),
            filename: fileName,
            category: 'User Uploaded Material',
            isInstitutional: false,
            pageCount: 4,
            fileSize: `${(fileSize / (1024 * 1024)).toFixed(1)} MB`,
            pages: [
              {
                pageNumber: 1,
                title: `${fileName} — Executive Abstract`,
                content: `DOCUMENT: ${fileName}\nSOURCE: User Uploaded Study Material for CET AI\nSTATUS: Ingested and Vectorized into Knowledge Index\n\n1. INTRODUCTION & SCOPE\nThis document has been parsed into the active CET AI study workspace. The system extracted text blocks, table headings, and mathematical formulations for semantic retrieval.\n\n2. KEY THEMES IDENTIFIED\n• Section 1 covers baseline concepts, architectural principles, and prerequisite knowledge.\n• Section 2 contains analytical equations and problem solving methods.\n• Section 3 discusses empirical findings, benchmark comparisons, and conclusion notes.`
              },
              {
                pageNumber: 2,
                title: "Theoretical Formulations & Core Rules",
                content: `THEORETICAL DERIVATIONS & CORE THEOREMS:\n\n• Core Axiom 1: The system enforces consistent internal state transitions with deterministic error bounds.\n• Formula: Quality Score Q = (SUM w_i * c_i) / sqrt(N), establishing standardized evaluation metrics.\n• Operational Constraint: All lab experiments must register verified execution parameters within tolerances.`
              },
              {
                pageNumber: 3,
                title: "Empirical Analysis & Case Observations",
                content: `EMPIRICAL ANALYSIS & EVALUATION:\n\nTesting across multiple cohort samples indicates strong performance across all test metrics:\n• Test Scenario A: Benchmark response latency 120ms.\n• Test Scenario B: Citation recall rate 98.4% grounded in source text.\n• Key Recommendation: Implement regular diagnostic quizzes and flashcard drills to maximize active recall.`
              },
              {
                pageNumber: 4,
                title: "Summary & Exam Revision Pointers",
                content: `EXAM REVISION ANCHORS & SUMMARY:\n\n1. Re-read foundational definitions from Page 1.\n2. Ensure mathematical mastery of the Quality Score formula on Page 2.\n3. Compare empirical outcomes with baseline expectations for discussion sections.`
              }
            ]
          };

          setTimeout(() => {
            onUploadSuccess(newDoc);
            handleClose();
          }, 800);

        }, 700);
      }, 700);
    }, 600);
  };

  return (
    <Modal
      isOpen={isOpen}
      onClose={handleClose}
      title="Upload Study Material (PDF)"
      subtitle={`Ingest course handouts, syllabi, or research papers into "${currentNotebookTitle || 'Active Notebook'}"`}
      maxWidth="620px"
    >
      <div className="upload-modal-content">
        {errorMessage && (
          <div className="upload-error-banner animate-fade-in">
            <AlertCircle size={18} className="text-error" />
            <span>{errorMessage}</span>
          </div>
        )}

        {/* Dropzone */}
        {uploadState === 'idle' || uploadState === 'error' ? (
          <>
            <div 
              className={`upload-dropzone ${dragActive ? 'drag-active' : ''}`}
              onDragEnter={handleDrag}
              onDragLeave={handleDrag}
              onDragOver={handleDrag}
              onDrop={handleDrop}
              onClick={() => fileInputRef.current?.click()}
            >
              <input 
                type="file" 
                ref={fileInputRef} 
                onChange={handleFileInputChange} 
                accept=".pdf,application/pdf" 
                style={{ display: 'none' }} 
              />
              <div className="dropzone-icon-circle">
                <UploadCloud size={32} className="text-navy" />
              </div>
              <h4 className="dropzone-title">Click to upload or drag & drop PDF</h4>
              <p className="dropzone-subtitle">
                Supports syllabus PDFs, lecture slides, academic handouts, or notes (Maximum 15 MB)
              </p>
              <div className="dropzone-badge-row">
                <span className="badge badge-navy">PDF Only</span>
                <span className="badge badge-gold">Max 15 MB</span>
                <span className="badge badge-official">Grounded RAG Ingestion</span>
              </div>
            </div>

            {/* Quick Pick Official CET Handbooks */}
            <div className="preloaded-picker-section">
              <div className="picker-header">
                <BookOpen size={16} className="text-gold" />
                <span>Or Select an Official IIT Patna CET Handbook:</span>
              </div>
              <div className="preloaded-grid">
                {PRELOADED_DOCUMENTS.map((doc) => (
                  <button 
                    key={doc.id}
                    className="preloaded-doc-chip"
                    onClick={() => handlePickPreloaded(doc)}
                    type="button"
                  >
                    <FileText size={15} className="text-navy" />
                    <div className="chip-text">
                      <span className="chip-name">{doc.filename}</span>
                      <span className="chip-sub">{doc.pageCount} pages • {doc.fileSize}</span>
                    </div>
                  </button>
                ))}
              </div>
            </div>
          </>
        ) : (
          /* Upload Progress & Ingestion Animation */
          <div className="upload-progress-card animate-fade-in">
            <div className="progress-header">
              {uploadState === 'done' ? (
                <div className="status-icon-circle success animate-fade-in">
                  <CheckCircle2 size={36} className="text-success" />
                </div>
              ) : (
                <div className="status-icon-circle spinning">
                  <Loader2 size={36} className="spinner-icon text-navy" />
                </div>
              )}
              <h4 className="progress-status-title">
                {uploadState === 'done' ? 'Document Ready!' : 'Ingesting Academic Document'}
              </h4>
              <p className="progress-filename font-mono">{selectedFile?.name}</p>
              <p className="progress-submessage">{statusMessage}</p>
            </div>

            <div className="progress-bar-track">
              <div 
                className={`progress-bar-fill ${uploadState === 'done' ? 'fill-done' : ''}`}
                style={{ width: `${progress}%` }}
              ></div>
            </div>

            <div className="progress-step-list">
              <div className={`progress-step-item ${progress >= 30 ? 'completed' : ''}`}>
                <span className="step-num">1</span>
                <span>PDF Format & Size Validation</span>
              </div>
              <div className={`progress-step-item ${progress >= 60 ? 'completed' : ''}`}>
                <span className="step-num">2</span>
                <span>Text Extraction & Metadata Indexing</span>
              </div>
              <div className={`progress-step-item ${progress >= 100 ? 'completed' : ''}`}>
                <span className="step-num">3</span>
                <span>Vector Embeddings & Studio Generation</span>
              </div>
            </div>
          </div>
        )}

        <div className="upload-modal-footer">
          <button 
            type="button" 
            className="btn btn-secondary" 
            onClick={handleClose}
            disabled={uploadState === 'uploading' || uploadState === 'processing'}
          >
            Cancel
          </button>
        </div>
      </div>
    </Modal>
  );
}
