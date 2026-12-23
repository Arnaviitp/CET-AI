import React, { useState, useEffect, useCallback, useRef } from 'react';
import { 
  BookOpen, 
  Sparkles, 
  Search, 
  Check, 
  Copy, 
  Bookmark, 
  ExternalLink, 
  AlertCircle, 
  GraduationCap, 
  Layers, 
  RefreshCw,
  Library,
  Compass
} from 'lucide-react';
import { 
  fetchBookRecommendations, 
  fetchSupportedCourses, 
  fetchNotebookBookRecommendations 
} from '../../services/api';

export default function BookRecommenderView({ 
  initialCourse = 'CSDA',
  notebookId = null,
  notebookTitle = null,
  onSaveToNotebook = null,
  embedded = false
}) {
  const [selectedCourse, setSelectedCourse] = useState(initialCourse || 'CSDA');
  const [customCourseInput, setCustomCourseInput] = useState('');
  const [coursesList, setCoursesList] = useState([]);
  const [recommendations, setRecommendations] = useState(null);
  const [resolvedCourse, setResolvedCourse] = useState('');
  const [loading, setLoading] = useState(false);
  const [errorMessage, setErrorMessage] = useState(null);
  const [supportedPrograms, setSupportedPrograms] = useState([]);
  const [copiedIndex, setCopiedIndex] = useState(null);
  const [copiedAll, setCopiedAll] = useState(false);
  const [activeEngine, setActiveEngine] = useState('gemini-2.5-flash');
  const [bookCount, setBookCount] = useState(6);
  const bookCountRef = useRef(6);
  const onSaveRef = useRef(onSaveToNotebook);
  useEffect(() => {
    onSaveRef.current = onSaveToNotebook;
  }, [onSaveToNotebook]);
  useEffect(() => {
    bookCountRef.current = bookCount;
  }, [bookCount]);

  const popularChips = [
    { label: 'BSc CSDA', value: 'CSDA' },
    { label: 'BSc AICS', value: 'AICS' },
    { label: 'BBA', value: 'BBA' },
    { label: 'MS', value: 'MS' },
    { label: 'MBA', value: 'MBA' },
    { label: 'MCA (Joint)', value: 'MCA' },
    { label: 'BBA-MBA', value: 'BBA-MBA' },
    { label: 'MTech AI & DS', value: 'MTech AI' },
    { label: 'MTech CSE', value: 'MTech CSE' },
    { label: 'PhD', value: 'PhD' }
  ];

  // Load supported courses list on mount
  useEffect(() => {
    let isMounted = true;
    async function loadCourses() {
      const resp = await fetchSupportedCourses();
      if (isMounted && resp?.courses?.length > 0) {
        setCoursesList(resp.courses);
      }
    }
    loadCourses();
    return () => { isMounted = false; };
  }, []);

  // Fetch recommendations for an explicit course string
  const handleGetRecommendations = useCallback(async (courseToQuery, options = {}) => {
    const { saveToNotebook = true, count = bookCountRef.current, refresh = false } = options;
    const courseQuery = (courseToQuery || '').trim();
    if (!courseQuery) return;

    setLoading(true);
    setErrorMessage(null);

    try {
      const res = await fetchBookRecommendations(courseQuery, notebookId, count, refresh);
      if (res.status === 'success') {
        setRecommendations(res.data);
        setResolvedCourse(res.course);
        setActiveEngine(res.source || 'gemini-2.5-flash');
        setErrorMessage(null);

        // Notify parent only on explicit fetch/regeneration to avoid loops
        if (saveToNotebook && onSaveRef.current && res.data) {
          onSaveRef.current({
            course: res.course,
            books: res.data,
            source: res.source
          });
        }
      } else {
        setErrorMessage(res.message || 'Course validation failed.');
        setSupportedPrograms(res.supportedPrograms || []);
        setRecommendations(null);
      }
    } catch (err) {
      setErrorMessage(`Failed to fetch recommendations: ${err.message}`);
      setRecommendations(null);
    } finally {
      setLoading(false);
    }
  }, [notebookId]);

  // Initial load / sync when notebookId or initialCourse changes (never on keystroke or inline callback identity change)
  useEffect(() => {
    let isMounted = true;
    const targetCourse = initialCourse || 'CSDA';

    async function checkSavedOrFetch() {
      if (notebookId) {
        const saved = await fetchNotebookBookRecommendations(notebookId);
        if (isMounted && saved?.status === 'success' && saved?.content?.books) {
          setRecommendations(saved.content.books);
          setResolvedCourse(saved.content.course || targetCourse);
          setActiveEngine(saved.content.source || 'saved-notebook-artifact');
          setErrorMessage(null);
          return;
        }
      }
      if (isMounted && targetCourse) {
        handleGetRecommendations(targetCourse, { saveToNotebook: false });
      }
    }
    checkSavedOrFetch();
    return () => { isMounted = false; };
  }, [notebookId, initialCourse, handleGetRecommendations]);

  const handleChipClick = (val) => {
    setSelectedCourse(val);
    setCustomCourseInput('');
    handleGetRecommendations(val, { saveToNotebook: true });
  };

  const handleFormSubmit = (e) => {
    e.preventDefault();
    const query = customCourseInput.trim() || selectedCourse;
    handleGetRecommendations(query, { saveToNotebook: true });
  };

  const copyBookDetails = (book, idx) => {
    const text = `📖 ${book.title}\n✍️ Author: ${book.author}\n📊 Difficulty: ${book.difficulty_level}\n💡 Curricular Justification: ${book.justification_for_course}\n🏛️ Course: ${resolvedCourse} | IIT Patna CET`;
    navigator.clipboard?.writeText(text);
    setCopiedIndex(idx);
    setTimeout(() => setCopiedIndex(null), 2500);
  };

  const copyAll = () => {
    if (!recommendations) return;
    const allText = `IIT PATNA CENTRE FOR EDUCATIONAL TECHNOLOGY (CET)\nCore Recommended Textbooks for ${resolvedCourse}\n${'='.repeat(60)}\n\n` +
      recommendations.map((b, i) => (
        `[${i + 1}] ${b.title}\nAuthor: ${b.author}\nDifficulty: ${b.difficulty_level}\nJustification: ${b.justification_for_course}\n`
      )).join('\n');
    navigator.clipboard?.writeText(allText);
    setCopiedAll(true);
    setTimeout(() => setCopiedAll(false), 2500);
  };

  const getDifficultyColorClass = (level) => {
    const l = (level || '').toLowerCase();
    if (l.includes('beginner')) return 'difficulty-beginner';
    if (l.includes('intermediate')) return 'difficulty-intermediate';
    if (l.includes('advanced')) return 'difficulty-advanced';
    return 'difficulty-intermediate';
  };

  return (
    <div className={`book-recommender-container ${embedded ? 'book-recommender-embedded' : ''}`}>
      {/* Header Banner */}
      {!embedded && (
        <div className="book-recommender-hero card glass-panel">
          <div className="hero-content-wrapper">
            <div className="hero-badge-row">
              <span className="badge badge-gold">
                <GraduationCap size={13} /> IIT Patna CET Curriculum Advisor
              </span>
              <span className="badge badge-navy font-mono">
                <Sparkles size={11} /> Gemini 2.5 Flash
              </span>
            </div>
            <h1 className="hero-main-title">
              Course-Wise Academic Book Recommendations
            </h1>
            <p className="hero-desc-text">
              Curated core textbooks recommended by Google Gemini for students enrolled in IIT Patna's 
              Centre for Educational Technology programs. Features foundational literature, difficulty tiers, 
              and syllabus-aligned academic justifications.
            </p>
          </div>
        </div>
      )}

      {/* Program Selector Toolbar */}
      {embedded ? (
        <div className="book-search-toolbar-compact card">
          <div className="compact-toolbar-left">
            <Library size={15} className="text-gold flex-shrink-0" />
            <span className="font-bold text-xs text-navy">Program:</span>
            <select
              className="course-select-compact font-mono"
              value={selectedCourse}
              onChange={(e) => {
                setSelectedCourse(e.target.value);
                setCustomCourseInput('');
                handleGetRecommendations(e.target.value);
              }}
            >
              {coursesList.map((c) => (
                <option key={c.name} value={c.name}>
                  {c.name} ({c.level})
                </option>
              ))}
            </select>
          </div>

          <button
            type="button"
            className="btn btn-gold btn-xs"
            onClick={() => handleGetRecommendations(selectedCourse, { saveToNotebook: true, count: bookCount, refresh: true })}
            disabled={loading}
            title="Refresh recommendations for this program"
          >
            {loading ? (
              <>
                <RefreshCw size={12} className="animate-spin" />
                <span>Curating...</span>
              </>
            ) : (
              <>
                <Sparkles size={12} />
                <span>Refresh</span>
              </>
            )}
          </button>
        </div>
      ) : (
        <div className="book-search-toolbar card">
          <div className="toolbar-top-row">
            <div className="toolbar-label-group">
              <Library size={18} className="text-gold" />
              <span className="font-bold text-sm">Select or Search CET Degree Program:</span>
            </div>
            {notebookTitle && (
              <span className="badge badge-subtle text-xs">
                Workspace: <strong>{notebookTitle}</strong>
              </span>
            )}
          </div>

          {/* Quick Acronym Chips */}
          <div className="course-chips-scroll">
            {popularChips.map((chip) => {
              const isSelected = selectedCourse.toUpperCase() === chip.value.toUpperCase() && !customCourseInput;
              return (
                <button
                  key={chip.value}
                  type="button"
                  className={`course-chip-btn ${isSelected ? 'active-chip' : ''}`}
                  onClick={() => handleChipClick(chip.value)}
                >
                  <span>{chip.label}</span>
                </button>
              );
            })}
          </div>

          {/* Search / Dropdown Input Bar */}
          <form onSubmit={handleFormSubmit} className="course-input-form">
            <div className="search-input-group">
              <Search size={18} className="search-icon-inside" />
              <input
                type="text"
                className="course-text-input"
                placeholder="Type program code or acronym (e.g. CSDA, AICS, BBA, MBA, MTech AI, PhD)..."
                value={customCourseInput}
                onChange={(e) => setCustomCourseInput(e.target.value)}
              />
              {customCourseInput && (
                <button 
                  type="button" 
                  className="clear-input-btn"
                  onClick={() => setCustomCourseInput('')}
                >
                  ✕
                </button>
              )}
            </div>

            <div className="select-dropdown-wrapper">
              <select
                className="course-select-dropdown font-mono"
                value={selectedCourse}
                onChange={(e) => {
                  setSelectedCourse(e.target.value);
                  setCustomCourseInput('');
                  handleGetRecommendations(e.target.value);
                }}
              >
                <option value="">-- Choose From Active CET Programs --</option>
                {coursesList.map((c) => (
                  <option key={c.name} value={c.name}>
                    {c.name} ({c.level})
                  </option>
                ))}
              </select>
            </div>

            <button
              type="submit"
              className="btn btn-gold btn-recommend"
              disabled={loading}
            >
              {loading ? (
                <>
                  <RefreshCw size={16} className="animate-spin" />
                  <span>Curating...</span>
                </>
              ) : (
                <>
                  <Sparkles size={16} />
                  <span>Get Recommendations</span>
                </>
              )}
            </button>
          </form>
        </div>
      )}

      {/* Error / Unsupported Program State */}
      {errorMessage && (
        <div className="book-error-banner card animate-fade-in">
          <div className="error-banner-content">
            <AlertCircle size={22} className="text-danger flex-shrink-0" />
            <div>
              <h4 className="font-bold text-sm text-danger mb-1">Program Not Found or Unsupported</h4>
              <p className="text-xs text-muted leading-relaxed mb-3">{errorMessage}</p>
              
              {supportedPrograms && supportedPrograms.length > 0 && (
                <div className="supported-suggestions">
                  <span className="text-xs font-bold text-secondary block mb-1">
                    Select a verified CET IIT Patna degree program:
                  </span>
                  <div className="suggestions-grid">
                    {supportedPrograms.map((p) => (
                      <button
                        key={p}
                        className="suggestion-pill-btn"
                        onClick={() => handleChipClick(p)}
                      >
                        <Compass size={12} />
                        <span>{p}</span>
                      </button>
                    ))}
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>
      )}

      {/* Loading Skeleton */}
      {loading && (
        <div className="recommendations-loading-grid">
          {Array.from({ length: Math.min(bookCount, 6) }, (_, idx) => idx + 1).map((n) => (
            <div key={n} className="book-skeleton-card card animate-pulse">
              <div className="skeleton-line skeleton-title"></div>
              <div className="skeleton-line skeleton-author"></div>
              <div className="skeleton-badge"></div>
              <div className="skeleton-line skeleton-body"></div>
              <div className="skeleton-line skeleton-body short"></div>
            </div>
          ))}
        </div>
      )}

      {/* Recommendations Result View */}
      {!loading && recommendations && recommendations.length > 0 && (
        <div className="recommendations-result-container animate-fade-in">
          {/* Result Header & Actions */}
          <div className="result-header-bar">
            <div className="result-course-meta">
              <div className="verified-course-pill">
                <Check size={13} className="text-success" />
                <span>Program:</span>
                <strong>{resolvedCourse}</strong>
              </div>
              <span className="source-tag">{recommendations.length} Textbooks</span>
              <span className="source-tag">{activeEngine.replace('gemini-', 'Gemini ')}</span>
            </div>

            <div className="result-action-buttons">
              <select
                className="course-select-compact font-mono"
                value={bookCount}
                onChange={(e) => {
                  const nextCount = Number(e.target.value);
                  setBookCount(nextCount);
                  const activeQuery = customCourseInput.trim() || resolvedCourse || selectedCourse;
                  handleGetRecommendations(activeQuery, { saveToNotebook: true, count: nextCount });
                }}
                title="Number of book recommendations"
                aria-label="Number of book recommendations"
                style={{ width: 'auto', minWidth: '92px' }}
              >
                <option value={6}>6 Books</option>
                <option value={9}>9 Books</option>
                <option value={12}>12 Books</option>
              </select>

              <button
                type="button"
                className="btn btn-secondary btn-xs"
                onClick={copyAll}
                title={`Copy all ${recommendations.length} book recommendations formatted as citation list`}
              >
                {copiedAll ? <Check size={12} className="text-success" /> : <Copy size={12} />}
                <span>{copiedAll ? 'Copied' : 'Copy All'}</span>
              </button>

              <button
                type="button"
                className="btn btn-outline-gold btn-xs"
                onClick={() => {
                  const activeQuery = customCourseInput.trim() || resolvedCourse || selectedCourse;
                  handleGetRecommendations(activeQuery, { saveToNotebook: true, count: bookCount, refresh: true });
                }}
                title="Refresh recommendations with Gemini"
              >
                <RefreshCw size={12} />
                <span>Regenerate</span>
              </button>
            </div>
          </div>

          {/* Recommended Books Grid */}
          <div className="books-cards-grid">
            {recommendations.map((book, idx) => (
              <div key={idx} className="book-card card">
                {/* Book Card Top Banner */}
                <div className="book-card-top">
                  <div className="book-number-badge">#{idx + 1}</div>
                  <div className={`difficulty-badge ${getDifficultyColorClass(book.difficulty_level)}`}>
                    <Layers size={11} />
                    <span>{book.difficulty_level ? book.difficulty_level.replace(/\s+level$/i, '') : 'Core'}</span>
                  </div>
                </div>

                {/* Book Title & Author */}
                <div className="book-header-section">
                  <div className="book-icon-wrapper">
                    <BookOpen size={22} className="book-header-icon" />
                  </div>
                  <div className="book-title-meta">
                    <h3 className="book-title-text" title={book.title}>
                      {book.title}
                    </h3>
                    <p className="book-author-text">
                      <span className="author-label">Author(s):</span> {book.author}
                    </p>
                  </div>
                </div>

                {/* Academic Justification Callout */}
                <div className="book-justification-box">
                  <div className="justification-heading">
                    <GraduationCap size={13} />
                    <span>IIT Patna Curricular Justification:</span>
                  </div>
                  <p className="justification-text">
                    {book.justification_for_course}
                  </p>
                </div>

                {/* Book Card Actions Footer */}
                <div className="book-card-footer">
                  <a
                    href={`https://www.google.com/search?tbm=bks&q=${encodeURIComponent(`${book.title} ${book.author}`)}`}
                    target="_blank"
                    rel="noreferrer"
                    className="book-search-link"
                    title="Find on Google Books or Library Repositories"
                  >
                    <span>Find Online / Library</span>
                    <ExternalLink size={12} />
                  </a>

                  <button
                    type="button"
                    className="btn-icon-copy"
                    onClick={() => copyBookDetails(book, idx)}
                    title="Copy book details to clipboard"
                  >
                    {copiedIndex === idx ? (
                      <>
                        <Check size={13} className="text-success" />
                        <span className="text-xs font-bold text-success">Copied</span>
                      </>
                    ) : (
                      <>
                        <Copy size={13} />
                        <span className="text-xs">Copy</span>
                      </>
                    )}
                  </button>
                </div>
              </div>
            ))}
          </div>

          {/* Bottom Information Tip */}
          <div className="book-info-tip-box card">
            <Bookmark size={16} className="text-gold flex-shrink-0" />
            <div className="text-xs text-muted leading-relaxed">
              <strong>IIT Patna Central Library Notice:</strong> Hard copies and digital e-textbook editions for these core titles are accessible via the 
              IIT Patna Central Library catalogue (<a href="https://www.iitp.ac.in/index.php/campus-facilities/central-library" target="_blank" rel="noreferrer" className="text-gold underline">library.iitp.ac.in</a>) 
              or through Institute Institutional Access credentials on SpringerLink, IEEE Xplore, and ScienceDirect.
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
