/**
 * Academic Text Formatter & Parser for CET AI
 * Normalizes PDF extraction artifacts and parses raw academic text
 * into beautiful, structured visual components (headings, lists, feature pills, code blocks).
 */

export function cleanRawAcademicText(rawText) {
  if (!rawText) return '';

  let text = String(rawText);

  // 1. Normalize unicode spaces & smart quotes
  text = text.replace(/[\u2002\u2003\u00a0]/g, ' ');
  text = text.replace(/[\u2018\u2019]/g, "'").replace(/[\u201c\u201d]/g, '"');

  // 2. Fix broken question-mark apostrophes (e.g., 70?s -> 70's, it?s -> it's, 0 ? 9 -> 0 – 9)
  text = text.replace(/\b(\d{2,4})\?s\b/g, "$1's");
  text = text.replace(/\b([a-zA-Z]+)\?([sStTdDmMrRvVeE])\b/g, "$1'$2");
  text = text.replace(/(\b\d+)\s*\?\s*(\d+\b)/g, '$1 – $2');

  // 3. Fix symbol font bullet glyphs (Wingdings/Symbol font mapped to 'y', 'v', '§', '·')
  text = text.replace(/(?:^|\n)[ \t]*[yv§·\u2022\uf0b7\uf0a7][ \t]*\n[ \t]*/g, '\n• ');
  text = text.replace(/(?:^|\n)[ \t]*[yv§·\u2022\uf0b7\uf0a7][ \t]+/g, '\n• ');
  text = text.replace(/(\n•\s*)+/g, '\n• ');

  // 4. Unwrap single-line wraps where sentences were cut mid-stream
  const rawLines = text.split('\n');
  const stitched = [];

  for (let i = 0; i < rawLines.length; i++) {
    const line = rawLines[i].trim();
    if (!line) {
      stitched.push('');
      continue;
    }

    const prev = stitched.length > 0 ? stitched[stitched.length - 1] : '';

    // Check if previous line ended without terminal punctuation
    const isPrevTerminated = prev && /[.:;!?•\-]/.test(prev.slice(-1)) && !prev.endsWith('etc.');
    const isCurrentSpecial = /^([•\-]|\d+\.|\d+\)|\d+\.\d+|Fig\.|Chapter)/i.test(line);
    const isCurrentHeading = line.endsWith(':') || (line.length < 25 && /^[A-Z\s]{4,}$/.test(line));

    // Stitched if continuation of sentence or bullet
    if (prev && !isPrevTerminated && !isCurrentSpecial && !isCurrentHeading) {
      stitched[stitched.length - 1] = `${prev} ${line}`;
    } else {
      stitched.push(line);
    }
  }

  return stitched.join('\n').replace(/\n{3,}/g, '\n\n').trim();
}

/**
 * Parses cleaned academic text into semantic visual blocks
 */
export function parseAcademicBlocks(text) {
  const cleaned = cleanRawAcademicText(text);
  if (!cleaned) return [];

  const rawLines = cleaned.split('\n');
  const blocks = [];
  let currentBullets = [];

  const flushBullets = () => {
    if (currentBullets.length > 0) {
      blocks.push({
        type: 'bullet_list',
        items: [...currentBullets]
      });
      currentBullets = [];
    }
  };

  for (let i = 0; i < rawLines.length; i++) {
    const line = rawLines[i].trim();
    if (!line) {
      // Don't flush bullets on a single blank line between bullet items
      continue;
    }

    // Check 1: Bullet list item
    if (line.startsWith('• ') || line.startsWith('- ')) {
      currentBullets.push(line.replace(/^[•\-]\s*/, ''));
      continue;
    }

    // Not a bullet, flush any accumulated bullets
    flushBullets();

    // Check 2: Chapter or Primary Heading (e.g., "Chapter 1", "1) C-PROGRAMMING", "1.1) Basics of c-programming")
    if (/^(Chapter\s+\d+|[0-9]+[.)]\s+[A-Z\s-]+|[0-9]+\.[0-9]+[.)]\s+.+)/i.test(line)) {
      blocks.push({
        type: 'heading',
        text: line
      });
      continue;
    }

    // Check 3: Lead Section Heading (e.g., "Introduction:", "C-character set:")
    if (line.endsWith(':') && line.length <= 50) {
      blocks.push({
        type: 'lead_title',
        text: line.replace(/:$/, '')
      });
      continue;
    }

    // Check 4: Figure or Diagram Caption (e.g., "Fig. 1.1 Features of C", "Fig. 1.2")
    if (/^Fig\.\s*\d+(\.\d+)?/i.test(line) || /^Figure\s+\d+/i.test(line)) {
      blocks.push({
        type: 'figure',
        text: line
      });
      continue;
    }

    // Check 5: Dense Symbol/Code Set
    const specialCharMatches = line.match(/[!@#$%^&*()_+\-=\[\]{};':"\\|,.<>\/?~`]/g);
    if (specialCharMatches && specialCharMatches.length >= 8 && line.length < 160) {
      blocks.push({
        type: 'code_symbols',
        text: line
      });
      continue;
    }

    // Check 6: Features Keyword Cloud
    if (line.includes('Portability') || line.includes('Platform dependent') || line.includes('Features of C') || line.includes('Case sensitive')) {
      const words = line
        .replace(/Features of C/gi, '')
        .split(/\s{2,}|\t|\s+(?=[A-Z])/)
        .map(w => w.trim())
        .filter(w => w.length > 2 && w.length < 30);

      if (words.length >= 3) {
        blocks.push({
          type: 'feature_grid',
          title: 'Key Architectural Features',
          items: words
        });
        continue;
      }
    }

    // Check 7: Default Paragraph
    blocks.push({
      type: 'paragraph',
      text: line
    });
  }

  flushBullets();
  return blocks;
}
