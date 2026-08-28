"""
PDF Generator — Convert travel plan text to professional PDF.

Uses fpdf2 to generate well-formatted PDF documents from
the travel plan content.
"""

import re
import io
from typing import Optional


def generate_travel_plan_pdf(
    plan_text: str,
    title: str = "AI Travel Plan",
) -> bytes:
    """
    Generate a PDF from the travel plan text.

    Returns PDF bytes that can be downloaded via Streamlit.
    """
    from fpdf import FPDF

    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=20)

    # Add a Unicode font that supports common characters
    # fpdf2 supports built-in fonts; we use Helvetica which handles ASCII well
    pdf.add_page()

    # Title
    pdf.set_font("Helvetica", "B", 20)
    pdf.set_text_color(30, 60, 120)
    pdf.cell(0, 12, title, new_x="LMARGIN", new_y="NEXT", align="C")
    pdf.ln(4)

    # Divider line
    pdf.set_draw_color(30, 60, 120)
    pdf.set_line_width(0.5)
    pdf.line(20, pdf.get_y(), 190, pdf.get_y())
    pdf.ln(6)

    # Process the plan text line by line
    lines = plan_text.split("\n")

    for line in lines:
        stripped = line.strip()

        # Skip empty lines but add spacing
        if not stripped:
            pdf.ln(3)
            continue

        # Detect section headers (lines starting with emoji + text, or ALL CAPS)
        is_section_header = False
        is_sub_header = False

        # Pattern: emoji header like "📋 TRIP SUMMARY" or "═══...═══"
        if re.match(r"^[^\w\s]", stripped) and len(stripped) > 3:
            # Check if it's a divider line (═══ or ───)
            if re.match(r"^[═─━]{3,}", stripped):
                pdf.set_draw_color(180, 200, 220)
                pdf.set_line_width(0.3)
                pdf.line(20, pdf.get_y(), 190, pdf.get_y())
                pdf.ln(3)
                continue
            is_section_header = True

        # Pattern: "Day N — Title" or "DAY N"
        if re.match(r"^Day\s+\d+", stripped, re.IGNORECASE):
            is_section_header = True

        # Pattern: lines that are mostly uppercase (section titles)
        if stripped.isupper() and len(stripped) > 5 and not stripped.startswith("="):
            is_section_header = True

        # Pattern: lines starting with ##
        if stripped.startswith("##"):
            is_sub_header = True
            stripped = stripped.lstrip("#").strip()

        # Pattern: lines starting with #
        if stripped.startswith("# ") and not stripped.startswith("##"):
            is_section_header = True
            stripped = stripped.lstrip("#").strip()

        # Pattern: bullet points
        is_bullet = False
        if re.match(r"^[-•▪▸►→]\s", stripped):
            is_bullet = True
            stripped = re.sub(r"^[-•▪▸►→]\s*", "", stripped)

        # Pattern: numbered lists
        is_numbered = False
        num_match = re.match(r"^(\d+)[.)]\s*(.+)", stripped)
        if num_match:
            is_numbered = True
            num = num_match.group(1)
            stripped = num_match.group(2)

        # Pattern: checkbox items
        is_checkbox = False
        if re.match(r"^[□■✓✔☑]\s", stripped):
            is_checkbox = True
            stripped = re.sub(r"^[□■✓✔☑]\s*", "", stripped)

        # Pattern: key-value pairs like "**Key:** Value"
        kv_match = re.match(r"^\*\*(.+?)\*\*[:\s]*(.+)?$", stripped)
        if kv_match:
            key = kv_match.group(1)
            val = kv_match.group(2) or ""
            # Render as bold key + normal value
            pdf.set_font("Helvetica", "B", 10)
            pdf.set_text_color(30, 60, 120)
            pdf.cell(0, 6, f"{key}:", new_x="LMARGIN", new_y="NEXT")
            if val:
                pdf.set_font("Helvetica", "", 10)
                pdf.set_text_color(50, 50, 50)
                pdf.multi_cell(0, 5, f"  {val}")
            pdf.ln(1)
            continue

        # Pattern: lines with **bold** text mixed in
        has_bold = "**" in stripped

        if is_section_header:
            pdf.ln(4)
            # Clean emoji and formatting
            clean = re.sub(r"^[^\w\s]*\s*", "", stripped)
            clean = re.sub(r"[═─━]+$", "", clean).strip()
            if clean:
                pdf.set_font("Helvetica", "B", 13)
                pdf.set_text_color(20, 50, 100)
                # Escape special PDF characters
                clean = _sanitize_for_pdf(clean)
                pdf.multi_cell(0, 7, clean)
                pdf.ln(2)
            continue

        if is_sub_header:
            pdf.ln(2)
            clean = _sanitize_for_pdf(stripped)
            pdf.set_font("Helvetica", "B", 11)
            pdf.set_text_color(40, 70, 130)
            pdf.multi_cell(0, 6, clean)
            pdf.ln(1)
            continue

        if is_bullet:
            pdf.set_font("Helvetica", "", 10)
            pdf.set_text_color(50, 50, 50)
            x = pdf.get_x()
            pdf.cell(8, 5, chr(8226))  # bullet character
            clean = _sanitize_for_pdf(stripped)
            pdf.multi_cell(0, 5, clean)
            pdf.ln(1)
            continue

        if is_numbered:
            pdf.set_font("Helvetica", "", 10)
            pdf.set_text_color(50, 50, 50)
            pdf.cell(8, 5, f"{num}.")
            clean = _sanitize_for_pdf(stripped)
            pdf.multi_cell(0, 5, clean)
            pdf.ln(1)
            continue

        if is_checkbox:
            pdf.set_font("Helvetica", "", 10)
            pdf.set_text_color(50, 50, 50)
            pdf.cell(8, 5, chr(9744))  # checkbox character
            clean = _sanitize_for_pdf(stripped)
            pdf.multi_cell(0, 5, clean)
            pdf.ln(1)
            continue

        # Regular text — handle bold markers
        if has_bold:
            # Split by ** markers and render bold/normal alternately
            parts = re.split(r"\*\*", stripped)
            pdf.set_text_color(50, 50, 50)
            for i, part in enumerate(parts):
                if not part:
                    continue
                clean = _sanitize_for_pdf(part)
                if i % 2 == 1:  # odd indices are bold
                    pdf.set_font("Helvetica", "B", 10)
                else:
                    pdf.set_font("Helvetica", "", 10)
                pdf.cell(0, 5, clean, new_x="LMARGIN", new_y="NEXT")
            pdf.ln(1)
        else:
            # Plain text
            pdf.set_font("Helvetica", "", 10)
            pdf.set_text_color(50, 50, 50)
            clean = _sanitize_for_pdf(stripped)
            pdf.multi_cell(0, 5, clean)
            pdf.ln(1)

    # Footer
    pdf.ln(10)
    pdf.set_font("Helvetica", "I", 8)
    pdf.set_text_color(150, 150, 150)
    footer_text = _sanitize_for_pdf("Generated by AI Travel Planner -- Estimates only, verify before booking")
    pdf.cell(
        0, 5,
        footer_text,
        new_x="LMARGIN", new_y="NEXT", align="C",
    )

    # Output as bytes
    output = io.BytesIO()
    pdf_bytes = pdf.output()
    if isinstance(pdf_bytes, str):
        pdf_bytes = pdf_bytes.encode("latin-1")
    output.write(pdf_bytes)
    output.seek(0)
    return output.read()


def _sanitize_for_pdf(text: str) -> str:
    """
    Sanitize text for PDF output.
    Removes characters that fpdf2 cannot encode in built-in fonts.
    """
    if not text:
        return ""

    # Replace common problematic characters
    replacements = {
        "\u2014": "--",   # em dash
        "\u2013": "-",    # en dash
        "\u2018": "'",    # left single quote
        "\u2019": "'",    # right single quote
        "\u201c": '"',    # left double quote
        "\u201d": '"',    # right double quote
        "\u2026": "...",  # ellipsis
        "\u2022": "*",    # bullet
        "\u25ba": ">",    # right pointer
        "\u25b6": ">",    # black right-pointing triangle
        "\u2713": "v",    # check mark
        "\u2714": "V",    # heavy check mark
        "\u2610": "[ ]",  # ballot box
        "\u2611": "[x]",  # ballot box with check
        "\u2612": "[x]",  # ballot box with x
        "\u2714": "V",    # check mark
        "\u2794": "->",   # heavy arrow
        "\u2b05": "<-",   # left arrow
        "\u27a1": "->",   # right arrow
        "\u2191": "^",    # up arrow
        "\u2193": "v",    # down arrow
        "\u00e9": "e",    # e-acute
        "\u00e8": "e",    # e-grave
        "\u00f1": "n",    # n-tilde
        "\u00f6": "o",    # o-umlaut
        "\u00fc": "u",    # u-umlaut
        "\u00e4": "a",    # a-umlaut
        "\u00e0": "a",    # a-grave
        "\u00c9": "E",    # E-acute
    }

    for old, new in replacements.items():
        text = text.replace(old, new)

    # Remove any remaining non-latin-1 characters (emojis, etc.)
    result = []
    for ch in text:
        try:
            ch.encode("latin-1")
            result.append(ch)
        except UnicodeEncodeError:
            # Skip emoji and unsupported characters entirely
            pass

    return "".join(result)
