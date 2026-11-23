import React, { useState, useMemo } from 'react';
import {
  Network,
  Sparkles,
  Loader2,
  AlertCircle,
  RefreshCw,
  FileText,
  Search,
  ZoomIn,
  ZoomOut,
  Maximize2,
  BookOpen,
  Layers,
  Award,
  Info
} from 'lucide-react';
import { generateConceptMindMap } from '../../services/api';

export default function ConceptMindMapView({
  notebookId,
  documentId,
  documentTitle,
  onCitationClick
}) {
  const [mindmapData, setMindmapData] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [errorMsg, setErrorMsg] = useState(null);
  const [selectedNode, setSelectedNode] = useState(null);
  const [filterQuery, setFilterQuery] = useState('');
  const [zoomLevel, setZoomLevel] = useState(1);

  const fetchMindMap = async () => {
    if (!notebookId) return;
    setIsLoading(true);
    setErrorMsg(null);
    try {
      const res = await generateConceptMindMap(notebookId, documentId);
      setMindmapData(res);
      if (res.nodes && res.nodes.length > 0) {
        setSelectedNode(res.nodes[0]);
      }
    } catch (err) {
      setErrorMsg(err.message || 'Failed to generate concept mind map.');
    } finally {
      setIsLoading(false);
    }
  };

  // Group nodes by category
  const categorizedNodes = useMemo(() => {
    if (!mindmapData || !Array.isArray(mindmapData.nodes)) return {};
    const groups = {
      root: [],
      module: [],
      concept: [],
      theorem: []
    };
    mindmapData.nodes.forEach(node => {
      const cat = groups[node.category] ? node.category : 'concept';
      groups[cat].push(node);
    });
    return groups;
  }, [mindmapData]);

  // Filter nodes matching search query
  const matchingNodeIds = useMemo(() => {
    if (!filterQuery.trim() || !mindmapData?.nodes) return null;
    const q = filterQuery.toLowerCase();
    const set = new Set();
    mindmapData.nodes.forEach(n => {
      if (n.label.toLowerCase().includes(q) || (n.details && n.details.toLowerCase().includes(q))) {
        set.add(n.id);
      }
    });
    return set;
  }, [filterQuery, mindmapData]);

  // Find connections for the selected node
  const selectedNodeConnections = useMemo(() => {
    if (!selectedNode || !mindmapData?.links) return { incoming: [], outgoing: [] };
    const incoming = [];
    const outgoing = [];

    mindmapData.links.forEach(l => {
      if (l.target === selectedNode.id) {
        const srcNode = mindmapData.nodes.find(n => n.id === l.source);
        if (srcNode) incoming.push({ node: srcNode, rel: l.relationship });
      }
      if (l.source === selectedNode.id) {
        const tgtNode = mindmapData.nodes.find(n => n.id === l.target);
        if (tgtNode) outgoing.push({ node: tgtNode, rel: l.relationship });
      }
    });

    return { incoming, outgoing };
  }, [selectedNode, mindmapData]);

  const getCategoryColor = (cat) => {
    switch (cat) {
      case 'root':
        return { bg: 'rgba(10, 25, 47, 0.08)', border: 'var(--color-navy)', badge: 'badge-navy', text: 'var(--color-navy)' };
      case 'module':
        return { bg: 'rgba(59, 130, 246, 0.08)', border: '#3b82f6', badge: 'badge-blue', text: '#1d4ed8' };
      case 'theorem':
        return { bg: 'rgba(217, 119, 6, 0.08)', border: '#d97706', badge: 'badge-gold', text: '#b45309' };
      default:
        return { bg: 'rgba(16, 185, 129, 0.08)', border: '#10b981', badge: 'badge-success', text: '#059669' };
    }
  };

  return (
    <div className="mindmap-container animate-fade-in">
      {/* Top Toolbar */}
      <div className="summary-actions-toolbar card" style={{ marginBottom: '16px', padding: '12px 16px' }}>
        <div className="toolbar-left" style={{ display: 'flex', alignItems: 'center', gap: '10px', flexWrap: 'wrap' }}>
          <span className="badge badge-gold">
            <Network size={13} /> Concept Mind Map
          </span>
          <span className="doc-source-label text-muted font-mono text-xs">
            Source: <strong>{documentTitle || 'Notebook Syllabus'}</strong>
          </span>

          {mindmapData && (
            <div className="mindmap-search-bar" style={{ display: 'flex', alignItems: 'center', background: 'rgba(0,0,0,0.04)', borderRadius: '6px', padding: '2px 8px', gap: '6px' }}>
              <Search size={12} className="text-muted" />
              <input
                type="text"
                placeholder="Filter concepts..."
                value={filterQuery}
                onChange={(e) => setFilterQuery(e.target.value)}
                style={{ border: 'none', background: 'transparent', fontSize: '0.75rem', outline: 'none', width: '110px' }}
              />
            </div>
          )}
        </div>

        <div className="toolbar-right" style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          {mindmapData && (
            <div className="zoom-controls" style={{ display: 'flex', alignItems: 'center', gap: '4px', background: 'rgba(0,0,0,0.04)', borderRadius: '6px', padding: '2px' }}>
              <button 
                className="btn btn-ghost btn-xs" 
                onClick={() => setZoomLevel(prev => Math.max(0.7, prev - 0.15))}
                title="Zoom Out"
              >
                <ZoomOut size={13} />
              </button>
              <span className="font-mono text-xs" style={{ minWidth: '36px', textAlign: 'center' }}>
                {Math.round(zoomLevel * 100)}%
              </span>
              <button 
                className="btn btn-ghost btn-xs" 
                onClick={() => setZoomLevel(prev => Math.min(1.4, prev + 0.15))}
                title="Zoom In"
              >
                <ZoomIn size={13} />
              </button>
              <button 
                className="btn btn-ghost btn-xs" 
                onClick={() => setZoomLevel(1)}
                title="Reset Zoom"
              >
                <Maximize2 size={12} />
              </button>
            </div>
          )}

          <button
            className="btn btn-gold btn-sm"
            onClick={fetchMindMap}
            disabled={isLoading}
            title="Extract and render concept knowledge graph"
          >
            {isLoading ? <Loader2 size={14} className="animate-spin" /> : <RefreshCw size={14} />}
            <span>{isLoading ? 'Synthesizing...' : mindmapData ? 'Re-map' : 'Build Mind Map'}</span>
          </button>
        </div>
      </div>

      {/* Error Message */}
      {errorMsg && (
        <div className="card animate-fade-in" style={{ background: '#fef2f2', border: '1px solid #fecaca', color: '#991b1b', padding: '12px 16px', marginBottom: '16px', display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '12px' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <AlertCircle size={18} className="text-error" />
            <span style={{ fontSize: '0.85rem' }}>{errorMsg}</span>
          </div>
          <button className="btn btn-secondary btn-xs" onClick={fetchMindMap}>
            Retry
          </button>
        </div>
      )}

      {/* Empty State */}
      {!mindmapData && !isLoading && !errorMsg && (
        <div className="studio-empty-state card" style={{ padding: '44px 20px', textAlign: 'center' }}>
          <div style={{ width: '64px', height: '64px', borderRadius: '50%', background: 'linear-gradient(135deg, rgba(10,25,47,0.1), rgba(212,175,55,0.2))', display: 'flex', alignItems: 'center', justifyContent: 'center', margin: '0 auto 16px auto' }}>
            <Network size={32} className="text-gold" />
          </div>
          <h3 style={{ fontSize: '1.2rem', fontWeight: 700, color: 'var(--color-navy)' }}>
            Interactive Concept Knowledge Graph
          </h3>
          <p className="text-muted text-sm" style={{ maxWidth: '460px', margin: '8px auto 20px auto' }}>
            Synthesize an academic concept graph for <strong>{documentTitle || 'your document'}</strong>. Explore syllabus modules, algorithms, and theorems mapped with citations.
          </p>
          <button className="btn btn-gold btn-lg" onClick={fetchMindMap}>
            <Sparkles size={16} />
            <span>Generate Concept Mind Map</span>
          </button>
        </div>
      )}

      {/* Loading State */}
      {isLoading && (
        <div className="studio-empty-state card animate-fade-in" style={{ padding: '44px 20px', textAlign: 'center' }}>
          <Loader2 size={36} className="text-gold animate-spin" style={{ margin: '0 auto 12px auto' }} />
          <h4 style={{ fontWeight: 600, color: 'var(--color-navy)' }}>Extracting Concept Topology...</h4>
          <p className="text-muted text-sm" style={{ maxWidth: '420px', margin: '4px auto 0 auto' }}>
            Constructing hierarchical knowledge graph of foundational principles, units, and theorems in <strong>{documentTitle || 'your material'}</strong>.
          </p>
        </div>
      )}

      {/* Mind Map Canvas and Inspector View */}
      {mindmapData && !isLoading && (
        <div className="mindmap-viewport-split" style={{ display: 'grid', gridTemplateColumns: selectedNode ? '1fr 300px' : '1fr', gap: '16px' }}>
          {/* Main Visual Topology Area */}
          <div className="card mindmap-canvas-card" style={{ padding: '20px', overflow: 'hidden', minHeight: '440px', display: 'flex', flexDirection: 'column' }}>
            {/* Category Legend Bar */}
            <div className="mindmap-legend-row" style={{ display: 'flex', gap: '8px', flexWrap: 'wrap', paddingBottom: '12px', marginBottom: '14px', borderBottom: '1px solid rgba(0,0,0,0.06)' }}>
              <span style={{ fontSize: '0.72rem', fontWeight: 600, color: 'var(--color-text-muted)', display: 'flex', alignItems: 'center', gap: '4px' }}>
                <Layers size={11} /> Levels:
              </span>
              <span className="badge badge-navy text-xs">Domain Core</span>
              <span className="badge badge-blue text-xs">Curriculum Modules</span>
              <span className="badge badge-success text-xs">Concepts / Algorithms</span>
              <span className="badge badge-gold text-xs">Theorems &amp; Bounds</span>
            </div>

            {/* Scaled Visual Grid */}
            <div 
              className="mindmap-graph-flow"
              style={{
                transform: `scale(${zoomLevel})`,
                transformOrigin: 'top left',
                transition: 'transform 0.15s ease-out',
                display: 'flex',
                flexDirection: 'column',
                gap: '20px',
                padding: '4px'
              }}
            >
              {/* Level 0: Root Subject */}
              {categorizedNodes.root && categorizedNodes.root.length > 0 && (
                <div className="mindmap-level level-root" style={{ display: 'flex', justifyContent: 'center' }}>
                  {categorizedNodes.root.map(node => {
                    const isSelected = selectedNode?.id === node.id;
                    const isMatched = matchingNodeIds ? matchingNodeIds.has(node.id) : true;
                    return (
                      <div
                        key={node.id}
                        className={`mindmap-node root-node ${isSelected ? 'selected' : ''} ${!isMatched ? 'dimmed' : ''}`}
                        onClick={() => setSelectedNode(node)}
                        style={{
                          background: 'var(--color-navy)',
                          color: '#fff',
                          borderRadius: '10px',
                          padding: '12px 20px',
                          cursor: 'pointer',
                          fontWeight: 700,
                          fontSize: '0.95rem',
                          textAlign: 'center',
                          boxShadow: isSelected ? '0 0 0 3px var(--color-gold)' : '0 2px 6px rgba(0,0,0,0.15)',
                          maxWidth: '480px'
                        }}
                      >
                        <BookOpen size={16} style={{ display: 'inline', marginRight: '6px', verticalAlign: '-2px' }} />
                        {node.label}
                      </div>
                    );
                  })}
                </div>
              )}

              {/* Level 1: Modules / Units */}
              {categorizedNodes.module && categorizedNodes.module.length > 0 && (
                <div className="mindmap-level level-modules" style={{ display: 'flex', gap: '12px', justifyContent: 'center', flexWrap: 'wrap' }}>
                  {categorizedNodes.module.map(node => {
                    const isSelected = selectedNode?.id === node.id;
                    const isMatched = matchingNodeIds ? matchingNodeIds.has(node.id) : true;
                    const colors = getCategoryColor('module');
                    return (
                      <div
                        key={node.id}
                        className={`mindmap-node module-node ${isSelected ? 'selected' : ''} ${!isMatched ? 'dimmed' : ''}`}
                        onClick={() => setSelectedNode(node)}
                        style={{
                          background: colors.bg,
                          border: `1.5px solid ${isSelected ? 'var(--color-navy)' : colors.border}`,
                          color: colors.text,
                          borderRadius: '8px',
                          padding: '10px 14px',
                          cursor: 'pointer',
                          fontWeight: 600,
                          fontSize: '0.85rem',
                          boxShadow: isSelected ? '0 0 0 2px var(--color-navy)' : 'none',
                          maxWidth: '220px'
                        }}
                      >
                        <div style={{ fontSize: '0.7rem', textTransform: 'uppercase', opacity: 0.8 }}>Unit Module</div>
                        {node.label}
                      </div>
                    );
                  })}
                </div>
              )}

              {/* Level 2: Specific Concepts */}
              {categorizedNodes.concept && categorizedNodes.concept.length > 0 && (
                <div className="mindmap-level level-concepts" style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(180px, 1fr))', gap: '10px' }}>
                  {categorizedNodes.concept.map(node => {
                    const isSelected = selectedNode?.id === node.id;
                    const isMatched = matchingNodeIds ? matchingNodeIds.has(node.id) : true;
                    const colors = getCategoryColor('concept');
                    return (
                      <div
                        key={node.id}
                        className={`mindmap-node concept-node ${isSelected ? 'selected' : ''} ${!isMatched ? 'dimmed' : ''}`}
                        onClick={() => setSelectedNode(node)}
                        style={{
                          background: colors.bg,
                          border: `1px solid ${isSelected ? colors.border : 'rgba(0,0,0,0.1)'}`,
                          color: 'var(--color-navy)',
                          borderRadius: '6px',
                          padding: '8px 10px',
                          cursor: 'pointer',
                          fontSize: '0.82rem',
                          fontWeight: 500,
                          boxShadow: isSelected ? `0 0 0 2px ${colors.border}` : 'none'
                        }}
                      >
                        <div style={{ fontSize: '0.68rem', color: colors.text, fontWeight: 700 }}>Concept</div>
                        {node.label}
                      </div>
                    );
                  })}
                </div>
              )}

              {/* Level 3: Theorems & Key Formulations */}
              {categorizedNodes.theorem && categorizedNodes.theorem.length > 0 && (
                <div className="mindmap-level level-theorems" style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(180px, 1fr))', gap: '10px' }}>
                  {categorizedNodes.theorem.map(node => {
                    const isSelected = selectedNode?.id === node.id;
                    const isMatched = matchingNodeIds ? matchingNodeIds.has(node.id) : true;
                    const colors = getCategoryColor('theorem');
                    return (
                      <div
                        key={node.id}
                        className={`mindmap-node theorem-node ${isSelected ? 'selected' : ''} ${!isMatched ? 'dimmed' : ''}`}
                        onClick={() => setSelectedNode(node)}
                        style={{
                          background: colors.bg,
                          border: `1px solid ${isSelected ? colors.border : 'rgba(217,119,6,0.2)'}`,
                          color: '#92400e',
                          borderRadius: '6px',
                          padding: '8px 10px',
                          cursor: 'pointer',
                          fontSize: '0.82rem',
                          fontWeight: 500,
                          boxShadow: isSelected ? `0 0 0 2px ${colors.border}` : 'none'
                        }}
                      >
                        <div style={{ fontSize: '0.68rem', color: colors.text, fontWeight: 700, display: 'flex', alignItems: 'center', gap: '3px' }}>
                          <Award size={10} /> Theorem / Bound
                        </div>
                        {node.label}
                      </div>
                    );
                  })}
                </div>
              )}
            </div>
          </div>

          {/* Node Inspector Side Panel */}
          {selectedNode && (
            <div className="card node-inspector-card animate-fade-in" style={{ padding: '16px', display: 'flex', flexDirection: 'column', gap: '14px', background: '#fafbfc' }}>
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', borderBottom: '1px solid rgba(0,0,0,0.06)', paddingBottom: '8px' }}>
                <span className={`badge ${getCategoryColor(selectedNode.category).badge}`} style={{ fontSize: '0.72rem', textTransform: 'uppercase' }}>
                  {selectedNode.category}
                </span>
                {selectedNode.page && (
                  <span className="text-muted text-xs font-mono">
                    Page {selectedNode.page}
                  </span>
                )}
              </div>

              <div>
                <h4 style={{ margin: '0 0 6px 0', fontSize: '0.95rem', fontWeight: 700, color: 'var(--color-navy)' }}>
                  {selectedNode.label}
                </h4>
                <p style={{ margin: 0, fontSize: '0.84rem', lineHeight: '1.5', color: 'var(--color-text-secondary)' }}>
                  {selectedNode.details || 'Conceptual component extracted from course syllabus.'}
                </p>
              </div>

              {selectedNode.page && (
                <div style={{ marginTop: '4px' }}>
                  <button
                    className="btn btn-secondary btn-xs"
                    onClick={() => onCitationClick?.({
                      docName: documentTitle,
                      page: selectedNode.page,
                      label: `${documentTitle}, Page ${selectedNode.page}`
                    })}
                    style={{ width: '100%', display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '6px' }}
                  >
                    <FileText size={12} />
                    <span>View Page {selectedNode.page} in Document</span>
                  </button>
                </div>
              )}

              {/* Connections Breakdown */}
              <div style={{ borderTop: '1px solid rgba(0,0,0,0.06)', paddingTop: '10px' }}>
                <span style={{ fontSize: '0.72rem', fontWeight: 700, textTransform: 'uppercase', color: 'var(--color-text-muted)', display: 'flex', alignItems: 'center', gap: '4px', marginBottom: '8px' }}>
                  <Info size={11} /> Topology Links
                </span>

                {selectedNodeConnections.incoming.length > 0 && (
                  <div style={{ marginBottom: '8px' }}>
                    <div style={{ fontSize: '0.7rem', color: 'var(--color-text-muted)' }}>Incoming:</div>
                    {selectedNodeConnections.incoming.map((inc, i) => (
                      <div
                        key={i}
                        onClick={() => setSelectedNode(inc.node)}
                        style={{ cursor: 'pointer', fontSize: '0.78rem', color: 'var(--color-navy)', fontWeight: 600, padding: '2px 0' }}
                      >
                        ← {inc.node.label} <span style={{ fontSize: '0.68rem', color: 'var(--color-text-muted)' }}>({inc.rel})</span>
                      </div>
                    ))}
                  </div>
                )}

                {selectedNodeConnections.outgoing.length > 0 && (
                  <div>
                    <div style={{ fontSize: '0.7rem', color: 'var(--color-text-muted)' }}>Outgoing:</div>
                    {selectedNodeConnections.outgoing.map((out, i) => (
                      <div
                        key={i}
                        onClick={() => setSelectedNode(out.node)}
                        style={{ cursor: 'pointer', fontSize: '0.78rem', color: 'var(--color-navy)', fontWeight: 600, padding: '2px 0' }}
                      >
                        → {out.node.label} <span style={{ fontSize: '0.68rem', color: 'var(--color-text-muted)' }}>({out.rel})</span>
                      </div>
                    ))}
                  </div>
                )}

                {selectedNodeConnections.incoming.length === 0 && selectedNodeConnections.outgoing.length === 0 && (
                  <span className="text-muted text-xs">No direct adjacent links in current view.</span>
                )}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
