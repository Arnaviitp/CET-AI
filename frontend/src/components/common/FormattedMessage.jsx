import React from 'react';
import { ExternalLink, FileText } from 'lucide-react';

/**
 * Validates that a URL uses a safe protocol before placing it in an href attribute.
 */
function sanitizeUrl(rawUrl) {
  if (!rawUrl) return null;
  const trimmed = rawUrl.trim();
  if (/^(https?:\/\/|mailto:|\/)/i.test(trimmed)) {
    return trimmed;
  }
  return null;
}

/**
 * Splits a markdown table row into trimmed cell strings, respecting escaped pipes (\|).
 */
function splitTableRow(line) {
  let str = line.trim();
  if (str.startsWith('|')) str = str.slice(1);
  if (str.endsWith('|') && !str.endsWith('\\|')) str = str.slice(0, -1);

  const cells = [];
  let current = '';
  for (let i = 0; i < str.length; i++) {
    if (str[i] === '\\' && str[i + 1] === '|') {
      current += '|';
      i++;
    } else if (str[i] === '|') {
      cells.push(current.trim());
      current = '';
    } else {
      current += str[i];
    }
  }
  cells.push(current.trim());
  return cells;
}

/**
 * Checks if a line is a GFM table separator row (e.g., | --- | :---: | ---: |).
 */
function isSeparatorRow(line) {
  if (!line || !line.includes('-')) return false;
  const cells = splitTableRow(line);
  return cells.length > 0 && cells.every((c) => /^:?-{2,}:?$/.test(c));
}

/**
 * Extracts column alignments from a GFM separator row.
 */
function parseAlignments(line) {
  return splitTableRow(line).map((cell) => {
    if (cell.startsWith(':') && cell.endsWith(':')) return 'center';
    if (cell.endsWith(':')) return 'right';
    return 'left';
  });
}

/**
 * Determines whether a line starts or continues a markdown table.
 */
function isPipeTableLine(line, nextLine = '') {
  const trimmed = line.trim();
  if (!trimmed || trimmed.startsWith('>') || trimmed.startsWith('```')) return false;

  // Explicit pipe-delimited row (e.g., "| Col 1 | Col 2 |" or streaming "| Col 1 | Col 2")
  if (trimmed.startsWith('|') && trimmed.indexOf('|', 1) !== -1) {
    return true;
  }

  // Standard GFM table without outer pipes (e.g., "Col 1 | Col 2" followed by "--- | ---")
  if (trimmed.includes('|') && nextLine && isSeparatorRow(nextLine)) {
    return true;
  }

  return false;
}

/**
 * Shared rich Markdown-to-React renderer for assistant and study copilot messages.
 * Supports:
 *   - GFM tables and pipe-delimited rows (with responsive horizontal scroll)
 *   - HTML <br> / <br/> / <br /> tags inside paragraphs and table cells
 *   - Nested inline formatting: **[Link](url)**, [**Link**](url), **bold**, *italic*, `code`
 *   - Auto-linked bare URLs
 *   - Optional interactive [Document, Page X] citation buttons (for ChatPanel)
 *   - Headings, blockquotes, ordered & unordered lists, fenced code blocks, and dividers
 */
export default function FormattedMessage({
  text,
  citations = [],
  onCitationClick = null,
  activeDocName = 'Document.pdf'
}) {
  if (!text) return null;

  const parseInline = (str, keyPrefix = 'in', depth = 0) => {
    if (!str) return str;
    // Guard against pathological recursion depth
    if (depth > 6) return str;

    // Order matters:
    // 1. <br> / <br/> / <br />
    // 2. Inline `code` (no recursion inside)
    // 3. Markdown link [label](url)
    // 4. Bold **text** (recursive, so **[label](url)** works)
    // 5. Italic *text* (recursive)
    // 6. Optional interactive [Citation] badge (only when onCitationClick is provided)
    // 7. Bare URLs https://...
    const regex = onCitationClick
      ? /(<br\s*\/?>|`([^`]+)`|\[([^\]]+)\]\(([^)\s]+)\)|\*\*([\s\S]+?)\*\*|\*([^*\n]+?)\*|\[([^\]\n]+)\]|(https?:\/\/[^\s<>"]+))/gi
      : /(<br\s*\/?>|`([^`]+)`|\[([^\]]+)\]\(([^)\s]+)\)|\*\*([\s\S]+?)\*\*|\*([^*\n]+?)\*|(https?:\/\/[^\s<>"]+))/gi;

    const parts = [];
    let lastIndex = 0;
    let match;
    let partIdx = 0;

    while ((match = regex.exec(str)) !== null) {
      if (match.index > lastIndex) {
        parts.push(str.substring(lastIndex, match.index));
      }

      const key = `${keyPrefix}-${partIdx++}`;
      const fullMatch = match[0];

      if (/^<br\s*\/?>$/i.test(fullMatch)) {
        parts.push(<br key={key} />);
      } else if (match[2] !== undefined) {
        // `code`
        parts.push(
          <code key={key} className="msg-code">
            {match[2]}
          </code>
        );
      } else if (match[3] !== undefined && match[4] !== undefined) {
        // [label](url)
        const safeHref = sanitizeUrl(match[4]);
        if (safeHref) {
          parts.push(
            <a
              key={key}
              href={safeHref}
              target="_blank"
              rel="noopener noreferrer"
              className="msg-inline-link"
            >
              <span>{parseInline(match[3], `${key}-a`, depth + 1)}</span>
              <ExternalLink size={10} style={{ opacity: 0.8, flexShrink: 0 }} />
            </a>
          );
        } else {
          parts.push(parseInline(match[3], `${key}-t`, depth + 1));
        }
      } else if (match[5] !== undefined) {
        // **bold**
        parts.push(
          <strong key={key}>
            {parseInline(match[5], `${key}-b`, depth + 1)}
          </strong>
        );
      } else if (match[6] !== undefined) {
        // *italic*
        parts.push(
          <em key={key}>
            {parseInline(match[6], `${key}-i`, depth + 1)}
          </em>
        );
      } else if (onCitationClick && match[7] !== undefined) {
        // [Document, Page X] interactive citation badge
        const citationLabel = match[7];
        const pageMatch = citationLabel.match(/Page\s*(\d+)/i);
        const pageNum = pageMatch ? parseInt(pageMatch[1], 10) : 1;
        const matchingCitation =
          citations.find((c) => c.label === citationLabel) || {
            docName: activeDocName,
            page: pageNum,
            label: citationLabel
          };

        parts.push(
          <button
            key={key}
            type="button"
            className="citation-badge"
            onClick={() => onCitationClick(matchingCitation)}
            title={`Jump to ${citationLabel} in document viewer`}
          >
            <FileText size={11} />
            <span>{citationLabel}</span>
          </button>
        );
      } else {
        // Bare URL (group 8 when onCitationClick is set, group 7 otherwise)
        const rawUrl = onCitationClick ? match[8] : match[7];
        if (rawUrl) {
          // Strip trailing punctuation that is usually part of surrounding prose
          let url = rawUrl;
          let trailing = '';
          while (/[.,;:!?)]$/.test(url)) {
            if (url.endsWith(')') && (url.match(/\(/g) || []).length >= (url.match(/\)/g) || []).length) {
              break;
            }
            trailing = url.slice(-1) + trailing;
            url = url.slice(0, -1);
          }

          const safeHref = sanitizeUrl(url);
          if (safeHref) {
            parts.push(
              <a
                key={key}
                href={safeHref}
                target="_blank"
                rel="noopener noreferrer"
                className="msg-inline-link"
              >
                <span>{url}</span>
                <ExternalLink size={10} style={{ opacity: 0.8, flexShrink: 0 }} />
              </a>
            );
            if (trailing) parts.push(trailing);
          } else {
            parts.push(rawUrl);
          }
        } else {
          parts.push(fullMatch);
        }
      }

      lastIndex = regex.lastIndex;
    }

    if (lastIndex < str.length) {
      parts.push(str.substring(lastIndex));
    }

    return parts.length > 0 ? parts : str;
  };

  const lines = text.replace(/\r\n/g, '\n').split('\n');
  const elements = [];
  let currentList = [];
  let currentListType = null; // 'ul' | 'ol'
  let blockKey = 0;

  const flushList = () => {
    if (currentList.length > 0) {
      const ListTag = currentListType === 'ol' ? 'ol' : 'ul';
      const listClass = currentListType === 'ol' ? 'msg-list msg-list-ordered' : 'msg-list';
      const listId = `list-${blockKey++}`;
      elements.push(
        <ListTag key={listId} className={listClass}>
          {currentList.map((item, idx) => (
            <li key={`${listId}-${idx}`}>{parseInline(item, `${listId}-${idx}`)}</li>
          ))}
        </ListTag>
      );
      currentList = [];
      currentListType = null;
    }
  };

  for (let i = 0; i < lines.length; i++) {
    const rawLine = lines[i];
    const trimmed = rawLine.trim();

    // Empty line
    if (!trimmed) {
      flushList();
      continue;
    }

    // Fenced code block ```
    if (trimmed.startsWith('```')) {
      flushList();
      const codeLines = [];
      i++;
      while (i < lines.length && !lines[i].trim().startsWith('```')) {
        codeLines.push(lines[i]);
        i++;
      }
      elements.push(
        <pre key={`code-${blockKey++}`} className="msg-code-block">
          <code>{codeLines.join('\n')}</code>
        </pre>
      );
      continue;
    }

    // Markdown table block (GFM or pipe-delimited rows)
    const nextLine = i + 1 < lines.length ? lines[i + 1] : '';
    if (isPipeTableLine(rawLine, nextLine)) {
      flushList();
      const tableLines = [rawLine];
      while (i + 1 < lines.length) {
        const candidate = lines[i + 1].trim();
        if (!candidate) break;
        if (candidate.includes('|') && !candidate.startsWith('>') && !candidate.startsWith('```')) {
          tableLines.push(lines[i + 1]);
          i++;
        } else {
          break;
        }
      }

      const tableId = `table-${blockKey++}`;
      const hasHeader = tableLines.length >= 2 && isSeparatorRow(tableLines[1]);
      const alignments = hasHeader ? parseAlignments(tableLines[1]) : [];
      const headerCells = hasHeader ? splitTableRow(tableLines[0]) : null;
      const bodyRows = (hasHeader ? tableLines.slice(2) : tableLines)
        .filter((r) => !isSeparatorRow(r))
        .map((r) => splitTableRow(r));

      elements.push(
        <div key={tableId} className="msg-table-wrapper">
          <table className="msg-table">
            {headerCells && (
              <thead>
                <tr>
                  {headerCells.map((cell, cIdx) => (
                    <th key={`${tableId}-h-${cIdx}`} style={{ textAlign: alignments[cIdx] || 'left' }}>
                      {parseInline(cell, `${tableId}-h-${cIdx}`)}
                    </th>
                  ))}
                </tr>
              </thead>
            )}
            {bodyRows.length > 0 && (
              <tbody>
                {bodyRows.map((row, rIdx) => (
                  <tr key={`${tableId}-r-${rIdx}`}>
                    {row.map((cell, cIdx) => (
                      <td key={`${tableId}-r-${rIdx}-c-${cIdx}`} style={{ textAlign: alignments[cIdx] || 'left' }}>
                        {parseInline(cell, `${tableId}-r-${rIdx}-c-${cIdx}`)}
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            )}
          </table>
        </div>
      );
      continue;
    }

    // Horizontal divider ---, ***, ___
    if (/^(-{3,}|\*{3,}|_{3,})$/.test(trimmed)) {
      flushList();
      elements.push(<hr key={`hr-${blockKey++}`} className="msg-divider" />);
      continue;
    }

    // Blockquote >
    if (trimmed.startsWith('>')) {
      flushList();
      const quoteText = trimmed.replace(/^>\s*/, '');
      const quoteId = `quote-${blockKey++}`;
      elements.push(
        <blockquote key={quoteId} className="msg-quote">
          {parseInline(quoteText, quoteId)}
        </blockquote>
      );
      continue;
    }

    // Heading #, ##, ###, ####
    if (/^#{1,4}\s+/.test(trimmed)) {
      flushList();
      const headingText = trimmed.replace(/^#{1,4}\s+/, '');
      const hId = `h-${blockKey++}`;
      elements.push(
        <h4 key={hId} className="msg-h4">
          {parseInline(headingText, hId)}
        </h4>
      );
      continue;
    }

    // Ordered list item: 1. ...
    if (/^\d+\.\s+/.test(trimmed)) {
      if (currentListType && currentListType !== 'ol') {
        flushList();
      }
      currentListType = 'ol';
      currentList.push(trimmed.replace(/^\d+\.\s+/, ''));
      continue;
    }

    // Unordered bullet list item: •, -, *
    if (/^[•\-*]\s+/.test(trimmed)) {
      if (currentListType && currentListType !== 'ul') {
        flushList();
      }
      currentListType = 'ul';
      currentList.push(trimmed.replace(/^[•\-*]\s+/, ''));
      continue;
    }

    // Regular paragraph
    flushList();
    const pId = `p-${blockKey++}`;
    elements.push(
      <p key={pId} className="msg-p">
        {parseInline(trimmed, pId)}
      </p>
    );
  }

  flushList();

  return <div className="formatted-msg-container">{elements}</div>;
}
