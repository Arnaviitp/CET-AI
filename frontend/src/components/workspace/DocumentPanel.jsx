import React, { useState, useEffect } from 'react';
import { 
  FileText, 
  ChevronLeft, 
  ChevronRight, 
  ZoomIn, 
  ZoomOut, 
  Upload, 
  ShieldCheck
} from 'lucide-react';

export default function DocumentPanel({ 
  document, 
  allDocuments = [], 
  onSwitchDocument, 
  onOpenUpload,
  highlightedPage = null,
  highlightedText = null 
}) {
  const [currentPage, setCurrentPage] = useState(1);
  const [zoomLevel, setZoomLevel] = useState(100);

  // If a citation is clicked from chat, jump to that page
  useEffect(() => {
    if (highlightedPage && highlightedPage <= (document?.pages?.length || 1)) {
      setCurrentPage(highlightedPage);
    }
  }, [highlightedPage, document?.pages?.length]);

  if (!document) {
    return (
      <div className="doc-panel-empty card">
        <FileText size={40} className="text-muted" />
        <p>No document attached to this notebook.</p>
        <button className="btn btn-primary btn-sm" onClick={onOpenUpload}>
          <Upload size={14} />
          <span>Upload PDF</span>
        </button>
      </div>
    );
  }

  const totalPages = document.pages?.length || 1;
  const activePageData = document.pages?.[currentPage - 1] || {
    pageNumber: currentPage,
    title: document.title,
    content: "Content loading or document empty."
  };

  const handlePrevPage = () => {
    if (currentPage > 1) setCurrentPage(currentPage - 1);
  };

  const handleNextPage = () => {
    if (currentPage < totalPages) setCurrentPage(currentPage + 1);
  };

  const handleZoomIn = () => {
    if (zoomLevel < 150) setZoomLevel(zoomLevel + 15);
  };

  const handleZoomOut = () => {
    if (zoomLevel > 85) setZoomLevel(zoomLevel - 15);
  };

  return (
    <div className="document-panel-container">
      {/* Document Panel Header */}
      <div className="doc-panel-header">
        <div className="doc-header-top">
          <div className="doc-title-row">
            <FileText size={18} className="text-gold" />
            <select
              className="doc-switcher-select font-mono"
              value={document.id}
              onChange={(e) => onSwitchDocument(e.target.value)}
              title="Switch active document"
            >
              {allDocuments.map((doc) => (
                <option key={doc.id} value={doc.id}>
                  {doc.filename} {doc.isInstitutional ? '★ [Official]' : ''}
                </option>
              ))}
            </select>
          </div>
          <button 
            className="btn btn-secondary btn-sm" 
            onClick={onOpenUpload}
            title="Upload another PDF"
          >
            <Upload size={13} />
            <span className="hide-on-mobile">Add PDF</span>
          </button>
        </div>

        {/* Page & Zoom Toolbar */}
        <div className="doc-toolbar">
          <div className="page-nav-controls">
            <button 
              className="doc-tool-btn" 
              onClick={handlePrevPage} 
              disabled={currentPage <= 1}
              aria-label="Previous page"
            >
              <ChevronLeft size={16} />
            </button>
            <span className="page-indicator font-mono">
              Page <strong>{currentPage}</strong> of {totalPages}
            </span>
            <button 
              className="doc-tool-btn" 
              onClick={handleNextPage} 
              disabled={currentPage >= totalPages}
              aria-label="Next page"
            >
              <ChevronRight size={16} />
            </button>
          </div>

          <div className="zoom-controls">
            <button className="doc-tool-btn" onClick={handleZoomOut} title="Zoom out">
              <ZoomOut size={15} />
            </button>
            <span className="zoom-level-text font-mono">{zoomLevel}%</span>
            <button className="doc-tool-btn" onClick={handleZoomIn} title="Zoom in">
              <ZoomIn size={15} />
            </button>
          </div>
        </div>
      </div>

      {/* PDF Canvas Simulation */}
      <div className="doc-canvas-viewport">
        <div 
          className="doc-page-sheet animate-fade-in"
          style={{ transform: `scale(${zoomLevel / 100})`, transformOrigin: 'top center' }}
        >
          {/* Sheet Header */}
          <div className="sheet-header">
            <div className="sheet-watermark">
              {document.isInstitutional ? (
                <span className="badge badge-official">
                  <ShieldCheck size={11} /> Verified Official CET Record
                </span>
              ) : (
                <span className="badge badge-sample">
                  User Ingested Study Material
                </span>
              )}
            </div>
            <span className="sheet-page-stamp font-mono">Page {currentPage}</span>
          </div>

          <h3 className="sheet-title">{activePageData.title}</h3>

          {/* Formatted Content */}
          <div className="sheet-body-text">
            {activePageData.content.split('\n\n').map((paragraph, pIdx) => {
              const isHighlightTarget = highlightedPage === currentPage && (
                highlightedText ? paragraph.toLowerCase().includes(highlightedText.toLowerCase()) : pIdx === 0
              );

              return (
                <p 
                  key={pIdx} 
                  className={`sheet-paragraph ${isHighlightTarget ? 'citation-active-glow' : ''}`}
                >
                  {paragraph}
                </p>
              );
            })}
          </div>

          {/* Sheet Footer */}
          <div className="sheet-footer font-mono text-xs text-muted">
            <span>IIT Patna CET AI Knowledge Engine</span>
            <span>{document.filename}</span>
          </div>
        </div>
      </div>

      {/* Page Thumbnails Jump Bar */}
      <div className="doc-thumbnails-bar">
        {document.pages?.map((page) => (
          <button
            key={page.pageNumber}
            className={`thumb-jump-pill ${currentPage === page.pageNumber ? 'active' : ''}`}
            onClick={() => setCurrentPage(page.pageNumber)}
          >
            <span>P.{page.pageNumber}</span>
          </button>
        ))}
      </div>
    </div>
  );
}
