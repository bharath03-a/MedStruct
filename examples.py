import textwrap
from enum import Enum

import langextract as lx


class MedicationEntityType(Enum):
    """Defines the clinically precise entities for medication orders."""
    DRUG_NAME = "drug_name"
    STRENGTH = "strength"      # Concentration of the drug, e.g., "500 mg", "1%"
    FORM = "form"            # e.g., "tablet", "cream"
    DOSAGE = "dosage"          # The amount taken at one time, e.g., "one tablet", "2 puffs"
    ROUTE = "route"          # e.g., "by mouth", "PO"
    FREQUENCY = "frequency"    # e.g., "daily", "BID"
    DURATION = "duration"      # e.g., "for 10 days"
    INDICATION = "indication"    # e.g., "for pain"
    PRN = "prn"              # "Pro re nata" or "as needed"
    NOTE = "note"            # Additional instructions or context


def get_examples_for_model() -> list[lx.data.ExampleData]:
    """
    Provides comprehensive examples for structuring medication orders with a
    distinction between Strength and Dosage.
    """
    return [
        # Example 1: Standard adult patient, now with Dosage separated from Strength.
        lx.data.ExampleData(
            text=textwrap.dedent("""\
                Discharge Medications:
                1. Atorvastatin 40 mg tablet, take one tablet PO at bedtime.
                2. Metoprolol Succinate ER 50 mg tab, 1 tab daily for HTN.
                3. Eliquis 5mg - take 1 tablet by mouth twice daily for A-Fib.
                4. Tylenol 650mg, 1-2 tabs every 6 hours as needed for pain.
                """),
            extractions=[
                # Atorvastatin
                lx.data.Extraction(extraction_text="Atorvastatin", extraction_class=MedicationEntityType.DRUG_NAME.value),
                lx.data.Extraction(extraction_text="40 mg", extraction_class=MedicationEntityType.STRENGTH.value, attributes={"value": 40, "unit": "mg"}),
                lx.data.Extraction(extraction_text="tablet", extraction_class=MedicationEntityType.FORM.value),
                lx.data.Extraction(extraction_text="one tablet", extraction_class=MedicationEntityType.DOSAGE.value, attributes={"value": 1, "unit": "tablet", "calculated_dose_mg": 40}),
                lx.data.Extraction(extraction_text="PO", extraction_class=MedicationEntityType.ROUTE.value, attributes={"normalized": "Oral"}),
                lx.data.Extraction(extraction_text="at bedtime", extraction_class=MedicationEntityType.FREQUENCY.value, attributes={"normalized_per_day": 1}),
                # Metoprolol
                lx.data.Extraction(extraction_text="Metoprolol Succinate ER", extraction_class=MedicationEntityType.DRUG_NAME.value),
                lx.data.Extraction(extraction_text="50 mg", extraction_class=MedicationEntityType.STRENGTH.value, attributes={"value": 50, "unit": "mg"}),
                lx.data.Extraction(extraction_text="1 tab", extraction_class=MedicationEntityType.DOSAGE.value, attributes={"value": 1, "unit": "tab", "calculated_dose_mg": 50}),
                lx.data.Extraction(extraction_text="daily", extraction_class=MedicationEntityType.FREQUENCY.value, attributes={"normalized_per_day": 1}),
                lx.data.Extraction(extraction_text="for HTN", extraction_class=MedicationEntityType.INDICATION.value, attributes={"normalized": "Hypertension"}),
                # Tylenol with a variable dosage
                lx.data.Extraction(extraction_text="Tylenol", extraction_class=MedicationEntityType.DRUG_NAME.value),
                lx.data.Extraction(extraction_text="650mg", extraction_class=MedicationEntityType.STRENGTH.value, attributes={"value": 650, "unit": "mg"}),
                lx.data.Extraction(extraction_text="1-2 tabs", extraction_class=MedicationEntityType.DOSAGE.value, attributes={"min_value": 1, "max_value": 2, "unit": "tabs", "calculated_min_mg": 650, "calculated_max_mg": 1300}),
                lx.data.Extraction(extraction_text="as needed", extraction_class=MedicationEntityType.PRN.value, attributes={"is_prn": True}),
                lx.data.Extraction(extraction_text="for pain", extraction_class=MedicationEntityType.INDICATION.value, attributes={"normalized": "Pain"}),
            ],
        ),
        
        # Example 2: Pediatric patient with liquid medication, highlighting calculated dose.
        lx.data.ExampleData(
            text=textwrap.dedent("""\
                Prescriptions:
                1) Amoxicillin 250mg/5mL oral suspension. Give 5 mL by mouth twice a day for 10 days for otitis media.
                2) Children's Motrin oral suspension, give 5 mL (100 mg) every 6-8 hours as needed for fever.
                """),
            extractions=[
                # Amoxicillin
                lx.data.Extraction(extraction_text="Amoxicillin", extraction_class=MedicationEntityType.DRUG_NAME.value),
                lx.data.Extraction(extraction_text="250mg/5mL", extraction_class=MedicationEntityType.STRENGTH.value, attributes={"value": 250, "unit": "mg", "volume": 5, "volume_unit": "mL"}),
                lx.data.Extraction(extraction_text="oral suspension", extraction_class=MedicationEntityType.FORM.value),
                lx.data.Extraction(extraction_text="5 mL", extraction_class=MedicationEntityType.DOSAGE.value, attributes={"value": 5, "unit": "mL", "calculated_dose_mg": 250}),
                lx.data.Extraction(extraction_text="by mouth", extraction_class=MedicationEntityType.ROUTE.value, attributes={"normalized": "Oral"}),
                lx.data.Extraction(extraction_text="twice a day", extraction_class=MedicationEntityType.FREQUENCY.value, attributes={"normalized_per_day": 2}),
                lx.data.Extraction(extraction_text="for 10 days", extraction_class=MedicationEntityType.DURATION.value, attributes={"days": 10}),
                lx.data.Extraction(extraction_text="for otitis media", extraction_class=MedicationEntityType.INDICATION.value),
                # Motrin
                lx.data.Extraction(extraction_text="Children's Motrin", extraction_class=MedicationEntityType.DRUG_NAME.value),
                lx.data.Extraction(extraction_text="5 mL (100 mg)", extraction_class=MedicationEntityType.DOSAGE.value, attributes={"value": 5, "unit": "mL", "calculated_dose_mg": 100}),
                lx.data.Extraction(extraction_text="every 6-8 hours", extraction_class=MedicationEntityType.FREQUENCY.value),
                lx.data.Extraction(extraction_text="as needed", extraction_class=MedicationEntityType.PRN.value, attributes={"is_prn": True}),
                lx.data.Extraction(extraction_text="for fever", extraction_class=MedicationEntityType.INDICATION.value),
            ]
        ),

        # Example 3: A complex taper schedule.
        lx.data.ExampleData(
            text=textwrap.dedent("""\
                Patient is to start a prednisone taper.
                - Prednisone 10mg tablets:
                - Take 4 tablets daily for 3 days
                - Then, take 2 tablets daily for 3 days
                - Then, take 1 tablet daily for 3 days, then stop.
                """),
            extractions=[
                lx.data.Extraction(extraction_text="prednisone", extraction_class=MedicationEntityType.DRUG_NAME.value),
                lx.data.Extraction(extraction_text="10mg", extraction_class=MedicationEntityType.STRENGTH.value, attributes={"value": 10, "unit": "mg"}),
                lx.data.Extraction(extraction_text="tablets", extraction_class=MedicationEntityType.FORM.value),
                lx.data.Extraction(extraction_text="Take 4 tablets daily for 3 days", extraction_class=MedicationEntityType.NOTE.value, attributes={"step": 1, "dosage": "4 tablets", "calculated_dose_mg": 40, "frequency": "daily", "duration": "3 days"}),
                lx.data.Extraction(extraction_text="take 2 tablets daily for 3 days", extraction_class=MedicationEntityType.NOTE.value, attributes={"step": 2, "dosage": "2 tablets", "calculated_dose_mg": 20, "frequency": "daily", "duration": "3 days"}),
                lx.data.Extraction(extraction_text="take 1 tablet daily for 3 days", extraction_class=MedicationEntityType.NOTE.value, attributes={"step": 3, "dosage": "1 tablet", "calculated_dose_mg": 10, "frequency": "daily", "duration": "3 days"}),
                lx.data.Extraction(extraction_text="then stop", extraction_class=MedicationEntityType.NOTE.value),
            ],
        ),
        lx.data.ExampleData(
        text=textwrap.dedent("""\
            Post-Op Orders:
            1. Hydromorphone 0.5mg IV every 3 hours PRN moderate to severe pain.
            2. Ketorolac 15mg IV Q6H, scheduled for 48 hours.
            """),
        extractions=[
            # Hydromorphone
            lx.data.Extraction(extraction_text="Hydromorphone", extraction_class=MedicationEntityType.DRUG_NAME.value),
            lx.data.Extraction(extraction_text="0.5mg", extraction_class=MedicationEntityType.STRENGTH.value, attributes={"value": 0.5, "unit": "mg"}),
            lx.data.Extraction(extraction_text="IV", extraction_class=MedicationEntityType.ROUTE.value, attributes={"normalized": "Intravenous"}),
            lx.data.Extraction(extraction_text="every 3 hours", extraction_class=MedicationEntityType.FREQUENCY.value),
            lx.data.Extraction(extraction_text="PRN", extraction_class=MedicationEntityType.PRN.value, attributes={"is_prn": True}),
            lx.data.Extraction(extraction_text="moderate to severe pain", extraction_class=MedicationEntityType.INDICATION.value),
            # Ketorolac
            lx.data.Extraction(extraction_text="Ketorolac", extraction_class=MedicationEntityType.DRUG_NAME.value),
            lx.data.Extraction(extraction_text="15mg", extraction_class=MedicationEntityType.STRENGTH.value, attributes={"value": 15, "unit": "mg"}),
            lx.data.Extraction(extraction_text="IV", extraction_class=MedicationEntityType.ROUTE.value, attributes={"normalized": "Intravenous"}),
            lx.data.Extraction(extraction_text="Q6H", extraction_class=MedicationEntityType.FREQUENCY.value, attributes={"normalized": "every 6 hours"}),
            lx.data.Extraction(extraction_text="scheduled", extraction_class=MedicationEntityType.NOTE.value, attributes={"is_prn": False}),
            lx.data.Extraction(extraction_text="for 48 hours", extraction_class=MedicationEntityType.DURATION.value, attributes={"hours": 48}),
        ]
    ),

    # Example 5: Complex variable dosing for an anticoagulant.
    lx.data.ExampleData(
        text=textwrap.dedent("""\
            Continue Warfarin 5 mg tablet with the following instructions:
            - Take 1 tablet on Monday, Wednesday, Friday.
            - Take 1/2 tablet on Tuesday, Thursday, Saturday, Sunday.
            - Check INR in 1 week.
            """),
        extractions=[
            lx.data.Extraction(extraction_text="Warfarin", extraction_class=MedicationEntityType.DRUG_NAME.value),
            lx.data.Extraction(extraction_text="5 mg", extraction_class=MedicationEntityType.STRENGTH.value, attributes={"value": 5, "unit": "mg"}),
            lx.data.Extraction(extraction_text="tablet", extraction_class=MedicationEntityType.FORM.value),
            lx.data.Extraction(extraction_text="Take 1 tablet on Monday, Wednesday, Friday", extraction_class=MedicationEntityType.NOTE.value, attributes={"days": ["Mon", "Wed", "Fri"], "dosage_mg": 5.0}),
            lx.data.Extraction(extraction_text="Take 1/2 tablet on Tuesday, Thursday, Saturday, Sunday", extraction_class=MedicationEntityType.NOTE.value, attributes={"days": ["Tue", "Thu", "Sat", "Sun"], "dosage_mg": 2.5}),
            lx.data.Extraction(extraction_text="Check INR in 1 week", extraction_class=MedicationEntityType.NOTE.value, attributes={"follow_up_instruction": True}),
        ]
    ),

    # Example 6: Ophthalmic (eye) and Otic (ear) drops with specific laterality.
    lx.data.ExampleData(
        text=textwrap.dedent("""\
            1. Timolol 0.5% eye drops: Instill 1 drop into both eyes (OU) twice daily for glaucoma.
            2. Ciprofloxacin otic solution: Place 3 drops in left ear (AS) BID x 7 days.
            """),
        extractions=[
            # Timolol
            lx.data.Extraction(extraction_text="Timolol", extraction_class=MedicationEntityType.DRUG_NAME.value),
            lx.data.Extraction(extraction_text="0.5%", extraction_class=MedicationEntityType.STRENGTH.value),
            lx.data.Extraction(extraction_text="eye drops", extraction_class=MedicationEntityType.FORM.value),
            lx.data.Extraction(extraction_text="1 drop", extraction_class=MedicationEntityType.DOSAGE.value, attributes={"value": 1, "unit": "drop"}),
            lx.data.Extraction(extraction_text="into both eyes (OU)", extraction_class=MedicationEntityType.ROUTE.value, attributes={"laterality": "both", "site": "eye", "abbreviation": "OU"}),
            lx.data.Extraction(extraction_text="twice daily", extraction_class=MedicationEntityType.FREQUENCY.value),
            lx.data.Extraction(extraction_text="for glaucoma", extraction_class=MedicationEntityType.INDICATION.value),
            # Ciprofloxacin
            lx.data.Extraction(extraction_text="Ciprofloxacin otic solution", extraction_class=MedicationEntityType.DRUG_NAME.value),
            lx.data.Extraction(extraction_text="3 drops", extraction_class=MedicationEntityType.DOSAGE.value, attributes={"value": 3, "unit": "drops"}),
            lx.data.Extraction(extraction_text="in left ear (AS)", extraction_class=MedicationEntityType.ROUTE.value, attributes={"laterality": "left", "site": "ear", "abbreviation": "AS"}),
            lx.data.Extraction(extraction_text="BID", extraction_class=MedicationEntityType.FREQUENCY.value, attributes={"normalized": "twice a day", "normalized_per_day": 2}),
            lx.data.Extraction(extraction_text="x 7 days", extraction_class=MedicationEntityType.DURATION.value, attributes={"days": 7}),
        ]
    ),
    ]