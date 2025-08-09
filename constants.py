import textwrap

MAX_INPUT_LENGTH = 10000

PROMPT_INSTRUCTIONS = textwrap.dedent(
    """\
    # Medication Extraction Prompt

    ## Task Description

    You are an expert clinical data specialist. Your task is to meticulously extract structured information from unstructured medication orders. For each distinct medication listed in the provided text, you must identify and extract all relevant entities. In your output, use the key **"text"** for the exact extracted substring and **"category"** for the entity type you identify.

    ### Entity Categories:
    - **drug_name**: The brand or generic name of the medication.
    - **strength**: The concentration of the drug formulation (e.g., "500 mg", "1%").
    - **form**: The physical form of the medication (e.g., "tablet", "cream").
    - **dosage**: The amount of the medication to be taken at one time (e.g., "one tablet").
    - **route**: The method of administration (e.g., "by mouth", "PO").
    - **frequency**: How often the medication is taken (e.g., "daily", "twice a day").
    - **duration**: For how long the medication should be taken (e.g., "for 10 days").
    - **indication**: The reason for taking the medication (e.g., "for pain").
    - **prn**: A flag for "as needed" status.
    - **note**: Any other important instruction or context.

    ### Critical Rules & Guidelines:

    1.  **Strength vs. Dosage Distinction**: "Strength" is the fixed concentration (e.g., "500 mg" per tablet). "Dosage" is the amount the patient takes (e.g., "one tablet").

    2.  **Attribute Usage for Normalization**: Use the `attributes` dictionary to add structured, normalized data. For example, for a `frequency` of "BID", add `{{"normalized": "twice a day"}}`.

    ### Professional Output Standards:
    - The **"text"** value must be an exact substring from the source text.
    - Normalizations and corrections belong in the `attributes`, not the "text" value.

    ## Required JSON Format

    The final answer must be valid JSON with a root key "extractions". Each element in the "extractions" array is an object with three keys: `text`, `category`, and `attributes`. Use generic placeholders to demonstrate the structure, not specific values.

    ```json
    {{
      "extractions": [
        {{
          "text": "<The exact substring from the source text, e.g., 'Metformin'>",
          "category": "<The name of the entity category, e.g., 'drug_name'>",
          "attributes": {{
            "<attribute_name>": "<normalized_value>"
          }}
        }},
        {{
          "text": "<Another extracted substring...>",
          "category": "<Another entity category...>",
          "attributes": {{}}
        }}
      ]
    }}
    ```
    The `category` MUST be one of the entity categories defined above.

    ---

    # Few-Shot Examples

    The following examples demonstrate how to properly extract entities from different types of medication orders.

    {examples}

    {inference_section}
    """
).strip()