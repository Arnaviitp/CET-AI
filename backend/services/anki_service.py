"""
IITP CET AI — Anki Flashcard (.apkg) Export Service
---------------------------------------------------
Converts active recall flashcard decks into standard Anki (.apkg) packages
for offline spaced repetition studying in Anki Desktop, AnkiMobile, and AnkiDroid.

Features:
  1. Professional IIT Patna themed styling (Navy #002147 & Gold #d4af37 accents).
  2. Multi-field notes: Front cue, Back explanation, Topic category, and Source reference.
  3. Safe temporary file handling with guaranteed cleanup via try...finally.
  4. Deterministic deck & model IDs derived from stable identifiers.
  5. HTML sanitization and safe newline preservation.
"""

import os
import re
import html
import tempfile
import hashlib
import logging
from typing import List, Dict, Any, Optional
import genanki

logger = logging.getLogger(__name__)

# Deterministic Model ID for IITP CET AI Flashcard Decks
ANKI_MODEL_ID = 1607392319

# Custom Anki Card Styling matching the web application's academic theme
ANKI_CARD_CSS = """
.card {
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    font-size: 16px;
    text-align: center;
    color: #0f172a;
    background-color: #ffffff;
    padding: 24px;
    max-width: 600px;
    margin: 0 auto;
}
.badge-category {
    display: inline-block;
    font-size: 11px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: #92400e;
    background-color: #fef3c7;
    border: 1px solid #fde68a;
    padding: 3px 10px;
    border-radius: 9999px;
    margin-bottom: 16px;
}
.front-text {
    font-size: 20px;
    font-weight: 600;
    color: #002147;
    line-height: 1.45;
    margin-bottom: 8px;
}
.back-container {
    text-align: left;
    background-color: #f8fafc;
    border: 1px solid #e2e8f0;
    border-left: 4px solid #d4af37;
    border-radius: 8px;
    padding: 16px;
    margin-top: 16px;
    font-size: 15px;
    line-height: 1.6;
    color: #1e293b;
}
.divider {
    border: 0;
    border-top: 1px dashed #cbd5e1;
    margin: 18px 0;
}
.source-footer {
    font-size: 11px;
    color: #64748b;
    margin-top: 14px;
    text-align: right;
    font-style: italic;
}
"""

ANKI_FRONT_TEMPLATE = """
<div class="card">
    <div class="badge-category">{{Category}}</div>
    <div class="front-text">{{Front}}</div>
</div>
"""

ANKI_BACK_TEMPLATE = """
<div class="card">
    <div class="badge-category">{{Category}}</div>
    <div class="front-text">{{Front}}</div>
    <hr class="divider">
    <div class="back-container">{{Back}}</div>
    {{#Source}}
    <div class="source-footer">Source: {{Source}}</div>
    {{/Source}}
</div>
"""

# Register genanki Model
cet_anki_model = genanki.Model(
    ANKI_MODEL_ID,
    'IITP CET AI Active Recall Flashcard',
    fields=[
        {'name': 'Front'},
        {'name': 'Back'},
        {'name': 'Category'},
        {'name': 'Source'},
    ],
    templates=[
        {
            'name': 'Active Recall Card',
            'qfmt': ANKI_FRONT_TEMPLATE,
            'afmt': ANKI_BACK_TEMPLATE,
        },
    ],
    css=ANKI_CARD_CSS
)


def _sanitize_for_anki(text: str) -> str:
    """Escapes raw text and converts newlines to HTML <br> tags."""
    if not text:
        return ""
    # Escape HTML special characters first so <T>, a < b, <vector> render literally in Anki
    formatted = html.escape(str(text).strip())
    formatted = formatted.replace("\r\n", "\n").replace("\r", "\n")
    # Convert double newlines to paragraph spacing
    formatted = formatted.replace("\n\n", "<br><br>").replace("\n", "<br>")
    return formatted


def generate_deck_id(seed_name: str) -> int:
    """Generates a stable 31-bit integer deck ID from a string seed."""
    digest = hashlib.sha256(seed_name.encode("utf-8")).hexdigest()
    # 31-bit positive integer suitable for Anki deck IDs
    return int(digest[:8], 16) & 0x7FFFFFFF


def create_anki_deck_package(
    deck_name: str,
    cards: List[Dict[str, Any]],
    deck_id_seed: Optional[str] = None
) -> bytes:
    """
    Constructs an Anki .apkg deck from a list of card dictionaries.
    
    Args:
        deck_name: Human-readable deck name (e.g. "IITP CET AI :: DSA Revision")
        cards: List of dicts, each with at least 'front' and 'back', and optional 'category', 'source'
        deck_id_seed: Optional stable seed for deck ID generation
        
    Returns:
        Raw bytes of the generated .apkg file
    """
    if not cards:
        raise ValueError("Cannot create Anki deck from an empty card list.")

    seed = deck_id_seed or deck_name
    deck_id = generate_deck_id(seed)
    deck = genanki.Deck(deck_id, deck_name)

    for card in cards:
        front_raw = card.get("front", "").strip()
        back_raw = card.get("back", "").strip()
        cat_raw = card.get("category", "Academic Concept").strip() or "Academic Concept"
        source_raw = card.get("source", "").strip()

        if not front_raw or not back_raw:
            continue

        front_html = _sanitize_for_anki(front_raw)
        back_html = _sanitize_for_anki(back_raw)
        cat_html = _sanitize_for_anki(cat_raw)
        source_html = _sanitize_for_anki(source_raw)

        note = genanki.Note(
            model=cet_anki_model,
            fields=[front_html, back_html, cat_html, source_html]
        )
        deck.add_note(note)

    if len(deck.notes) == 0:
        raise ValueError("No valid flashcards found with non-empty front and back.")

    package = genanki.Package(deck)

    # Use a secure temporary file with guaranteed cleanup
    tmp_fd, tmp_path = tempfile.mkstemp(suffix=".apkg")
    os.close(tmp_fd)

    try:
        package.write_to_file(tmp_path)
        with open(tmp_path, "rb") as f:
            apkg_bytes = f.read()
        logger.info(f"Successfully generated Anki .apkg deck '{deck_name}' ({len(deck.notes)} cards, {len(apkg_bytes)} bytes)")
        return apkg_bytes
    finally:
        if os.path.exists(tmp_path):
            try:
                os.unlink(tmp_path)
            except Exception as e:
                logger.warning(f"Could not delete temporary anki file {tmp_path}: {e}")
