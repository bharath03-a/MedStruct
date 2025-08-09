import collections
import dataclasses
import json
from typing import Any, TypedDict

import langextract as lx
import langextract.data

import examples
import constants as CNST
import utils

class FrontendIntervalDict(TypedDict):
    """Character interval for frontend with startPos and endPos."""
    startPos: int
    endPos: int

class MedicationDict(TypedDict):
    """A dictionary representing a single structured medication."""
    drug_name: str | None
    attributes: dict[str, list[str]]
    raw_text: str
    intervals: list[FrontendIntervalDict]

class ResponseDict(TypedDict):
    """Complete response dictionary structure."""
    medications: list[MedicationDict]
    raw_extractions: list[dict]
    text: str
    raw_prompt: str

class ReportStructurer:
    """Structures medication lists using LangExtract and LLMs."""

    def __init__(self, api_key: str | None = None, model_id: str = "gemini-1.5-flash", temperature: float = 0.0):
        self.api_key = api_key
        self.model_id = model_id
        self.temperature = temperature
        self.examples = examples.get_examples_for_model()

    def predict(self, medication_text: str) -> ResponseDict:
        """Processes a medication list text into a structured format."""
        if not medication_text.strip():
            raise ValueError("Medication text cannot be empty")
        
        try:
            # The core LangExtract call
            result = lx.extract(
                text_or_documents=medication_text,
                prompt_description=CNST.PROMPT_INSTRUCTIONS,
                examples=self.examples,
                model_id=self.model_id,
                api_key=self.api_key,
                temperature=self.temperature,
            )
            
            return self._build_response(result, medication_text)
        except Exception as e:
            # Return empty response on error
            return ResponseDict(
                medications=[],
                raw_extractions=[],
                text=medication_text,
                raw_prompt=self._get_raw_prompt(medication_text)
            )

    def _build_response(self, result: lx.data.AnnotatedDocument, medication_text: str) -> ResponseDict:
        """Builds the final response dictionary from LangExtract results."""
        # Pass the original text to the structuring method
        structured_meds = self._structure_medications_from_extractions(result.extractions, medication_text)
        
        raw_extractions = []
        for extr in result.extractions:
            try:
                raw_extractions.append(self._serialize_extraction(extr))
            except Exception:
                # Fallback serialization
                raw_extractions.append({
                    "extraction_text": getattr(extr, 'extraction_text', None),
                    "extraction_class": getattr(extr, 'extraction_class', None),
                    "attributes": getattr(extr, 'attributes', None),
                })

        return ResponseDict(
            medications=structured_meds,
            raw_extractions=raw_extractions,
            text=medication_text,
            raw_prompt=self._get_raw_prompt(medication_text)
        )

    def _serialize_extraction(self, extraction: lx.data.Extraction) -> dict:
        """Safely serialize an extraction object."""
        return {
            "extraction_text": getattr(extraction, 'extraction_text', None),
            "extraction_class": getattr(extraction, 'extraction_class', None),
            "attributes": getattr(extraction, 'attributes', None),
            "char_interval": self._get_char_interval_dict(extraction),
        }

    def _get_char_interval_dict(self, extraction: lx.data.Extraction) -> dict | None:
        """Extract character interval as dictionary."""
        if not hasattr(extraction, 'char_interval') or extraction.char_interval is None:
            return None
        
        char_interval = extraction.char_interval
        return {
            "start_pos": getattr(char_interval, 'start_pos', None),
            "end_pos": getattr(char_interval, 'end_pos', None),
        }

    def _structure_medications_from_extractions(self, extractions: list[lx.data.Extraction], original_text: str) -> list[MedicationDict]:
        """
        Groups a flat list of entity extractions into a list of structured medications.
        Groups entities that appear on the same line.
        """
        if not extractions:
            return []

        # Filter extractions that have valid character intervals
        valid_extractions = [
            e for e in extractions 
            if hasattr(e, 'char_interval') and e.char_interval is not None
            and hasattr(e.char_interval, 'start_pos') and hasattr(e.char_interval, 'end_pos')
        ]

        if not valid_extractions:
            return []

        # Group extractions by the line they appear on
        line_to_extractions = collections.defaultdict(list)
        for extraction in valid_extractions:
            # Count newlines before the extraction to get line number
            line_num = original_text[:extraction.char_interval.start_pos].count('\n')
            line_to_extractions[line_num].append(extraction)

        structured_medications: list[MedicationDict] = []
        for line_num, line_extractions in sorted(line_to_extractions.items()):
            # Find drug name extraction
            drug_name_extraction = next(
                (e for e in line_extractions if e.extraction_class == 'drug_name'), 
                None
            )
            
            # Get the span of text for this medication line
            start_pos = min(e.char_interval.start_pos for e in line_extractions)
            end_pos = max(e.char_interval.end_pos for e in line_extractions)
            raw_text = original_text[start_pos:end_pos]
            
            # Consolidate attributes (exclude drug_name from attributes)
            attributes = collections.defaultdict(list)
            for extr in line_extractions:
                if extr.extraction_class != 'drug_name':
                    if extr.extraction_text and extr.extraction_text.strip():
                        attributes[extr.extraction_class].append(extr.extraction_text.strip())
            
            medication_entry: MedicationDict = {
                "drug_name": drug_name_extraction.extraction_text.strip() if drug_name_extraction else None,
                "attributes": dict(attributes),
                "raw_text": raw_text.strip(),
                "intervals": [FrontendIntervalDict(startPos=start_pos, endPos=end_pos)],
            }
            structured_medications.append(medication_entry)

        return structured_medications

    def _get_raw_prompt(self, medication_text: str) -> str:
        """Get the raw prompt, with fallback if utils.generate_markdown_prompt is not available."""
        try:
            return utils.generate_markdown_prompt(self.examples, medication_text)
        except (AttributeError, NameError):
            # Simple fallback if the utility function is not available
            return f"Processing medication text: {medication_text[:100]}..."