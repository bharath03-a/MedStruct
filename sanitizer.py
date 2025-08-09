from __future__ import annotations

import re
from lxml import etree
import ftfy

def extract_text_from_ccda(xml_content: str | bytes) -> str:
    """
    Parses a C-CDA XML document and extracts header and section narratives
    into a clean, markdown-style text format.

    Args:
        xml_content: The C-CDA document as a string or bytes.

    Returns:
        A single string with the document's content in a readable format.
    """
    if isinstance(xml_content, str):
        xml_content = xml_content.encode('utf-8')

    root = etree.fromstring(xml_content)
    ns = {'hl7': 'urn:hl7-org:v3'}
    
    output_lines = []

    title = root.findtext('.//hl7:title', namespaces=ns)
    patient_name_elem = root.find('.//hl7:recordTarget/hl7:patientRole/hl7:patient/hl7:name', namespaces=ns)
    patient_name = ' '.join(patient_name_elem.xpath('.//text()', namespaces=ns)) if patient_name_elem is not None else "Unknown Patient"
    
    output_lines.append(f"# {title if title else 'Clinical Document'}")
    output_lines.append(f"**Patient:** {patient_name}\n")

    sections = root.xpath('//hl7:structuredBody/hl7:component/hl7:section', namespaces=ns)
    for section in sections:
        section_title = section.findtext('.//hl7:title', namespaces=ns)
        narrative_text_elem = section.find('.//hl7:text', namespaces=ns)
        
        if section_title and narrative_text_elem is not None:
            output_lines.append(f"## {section_title.strip()}")
            text_content = ' '.join(narrative_text_elem.xpath('.//text()')).strip()
            if text_content:
                output_lines.append(text_content)
            output_lines.append("")

    return "\n".join(output_lines)


_TRANSLATE_CLINICAL = str.maketrans(
    {
        0x2022: "*",         # Bullet (•)
        0x25CF: "*",         # Black Circle (●)
        0x2010: "-",         # Hyphen
        0x2013: "-",         # En Dash
        0x2014: "-",         # Em Dash
        0x00A0: " ",         # Non-breaking space
    }
)

_WS = re.compile(r"[ \t]+")
_BLANKS = re.compile(r"\n\s*\n\s*\n+")

def sanitize_text(text: str) -> str:
    """Same sanitization, just using the clinical translation map."""
    out = ftfy.fix_text(text, remove_control_chars=True, normalization="NFC")
    out = out.translate(_TRANSLATE_CLINICAL)
    out = _WS.sub(" ", out)
    out = out.replace("\r\n", "\n").replace("\r", "\n")
    out = _BLANKS.sub("\n\n", out)
    return out.strip()


_LINE_BREAK_FIX = re.compile(r"([a-z])\n([A-Z])") # Fixes unwanted line breaks
_BULLET_HDR = re.compile(r"^[ \t]*[\*\u2022\u25CF-]+\s*", re.M)
_ENUM = re.compile(r"^[ \t]*(\d+)[\)\.][ \t]+", re.M)

def normalize_structure(text: str) -> str:
    """Normalizes structure for the text extracted from clinical documents."""
    # Fix sentence breaks that were split across lines during text extraction
    text = _LINE_BREAK_FIX.sub(r"\1 \2", text)
    
    # Standardize bulleted and numbered lists, which are common in notes
    text = _BULLET_HDR.sub("* ", text)
    text = _ENUM.sub(lambda m: f"{m.group(1)}. ", text)
    
    return text.strip()


def preprocess_ccda_xml(xml_content: str | bytes) -> str:
    """
    Main function for the new workflow:
    1. Extracts narrative text from C-CDA XML into a markdown-style string.
    2. Sanitizes and normalizes the extracted text for downstream processing.
    """
    extracted_text = extract_text_from_ccda(xml_content)
    
    return normalize_structure(sanitize_text(extracted_text))


if __name__ == "__main__":
    sample_ccda_xml = open("data/continuity_care.xml", "r").read()
    
    print("--- 1. RAW C-CDA XML INPUT (Snippet) ---")
    print(sample_ccda_xml.strip()[:500] + "...")

    print("\n--- 2. EXTRACTED & FORMATTED TEXT (Before cleaning) ---")
    readable_text = extract_text_from_ccda(sample_ccda_xml)
    print(readable_text)

    print("\n--- 3. FINAL PREPROCESSED TEXT (Ready for next step) ---")
    final_clean_text = preprocess_ccda_xml(sample_ccda_xml)
    print(final_clean_text)