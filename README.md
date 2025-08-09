# MedStruct: Medication List Structuring

A powerful AI-powered web application that extracts structured medication information from unstructured clinical text using LangExtract and large language models.

## Overview

MedStruct transforms messy, unstructured medication lists into clean, structured data by identifying key clinical entities such as:
- **Drug names** (brand and generic)
- **Dosage information** (strength, form, amount)
- **Administration details** (route, frequency, duration)
- **Clinical context** (indications, PRN status, notes)

This tool is particularly useful for healthcare professionals, researchers, and developers working with clinical documentation who need to standardize medication data for analysis, reporting, or integration with electronic health record systems.

## Features

- **AI-Powered Extraction**: Uses advanced language models (Gemini 2.5 Flash) for accurate entity recognition
- **Interactive Web Interface**: Clean, modern UI for easy testing and demonstration
- **Sample Data**: Pre-loaded clinical examples from various medical specialties
- **Real-time Processing**: Instant extraction with visual feedback
- **Rate Limiting**: Built-in API protection and usage controls
- **Export Capabilities**: JSON output for easy integration
- **Character-level Precision**: Exact text positioning for extracted entities

## Quick Start

### Prerequisites

- Python 3.11 or higher
- API key for Google's Gemini model

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/bharath03-a/MedStruct
   cd MedStruct
   ```

2. **Install dependencies**
   ```bash
   pip install -e .
   ```
   Or using uv (recommended):
   ```bash
   uv sync
   ```

3. **Set up environment variables**
   ```bash
   cp .env.example .env
   ```
   
   Edit `.env` and add your API key:
   ```
   API_KEY=your_gemini_api_key_here
   MODEL_ID=gemini-2.5-flash
   ```

4. **Run the application**
   ```bash
   python app.py
   ```

5. **Open your browser**
   Navigate to `http://localhost:5000`

## Usage

### Web Interface

1. **Load a sample** or paste your medication text into the input area
2. **Select your preferred model** from the dropdown
3. **Click "Process"** to extract structured data
4. **View results** in the structured format or toggle to see raw JSON

### Sample Input
```
Metformin 500mg tablet, take 1 tablet by mouth twice daily with meals for diabetes.
Lisinopril 10mg tablet, take 1 tablet by mouth once daily for blood pressure.
```

### Sample Output
```json
{
  "medications": [
    {
      "drug_name": "Metformin",
      "attributes": {
        "strength": ["500mg"],
        "form": ["tablet"],
        "dosage": ["1 tablet"],
        "route": ["by mouth"],
        "frequency": ["twice daily"],
        "indication": ["diabetes"]
      },
      "raw_text": "Metformin 500mg tablet, take 1 tablet by mouth twice daily with meals for diabetes.",
      "intervals": [...]
    }
  ]
}
```

## Architecture

### Core Components

- **`app.py`**: Flask web server with rate limiting and API endpoints
- **`structure_report.py`**: Main extraction logic using LangExtract
- **`sanitizer.py`**: XML preprocessing for CCDA documents
- **`examples.py`**: Few-shot learning examples for the AI model
- **`constants.py`**: Configuration and prompt templates

### Key Technologies

- **LangExtract**: Core extraction framework
- **Flask**: Web framework
- **Gemini API**: Large language model for entity recognition
- **LXML**: XML processing for clinical documents

## Project Structure

```
testing_langextract/
├── app.py                 # Main Flask application
├── structure_report.py    # Core extraction logic
├── sanitizer.py          # XML preprocessing
├── examples.py           # Few-shot examples
├── constants.py          # Configuration constants
├── utils.py              # Utility functions
├── data/                 # Sample clinical documents
│   ├── continuity_care.xml
│   ├── discharge_summary.xml
│   ├── oncology.xml
│   └── pediatric.xml
├── templates/            # HTML templates
│   └── index.html
├── static/              # CSS, JS, and assets
│   ├── style.css
│   ├── script.js
│   └── sample_examples.json
└── output/              # Generated results
    ├── extraction_results.jsonl
    └── visualization.html
```

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `API_KEY` | Gemini API key (required) | - |
| `MODEL_ID` | Language model to use | `gemini-2.5-flash` |
| `RATE_LIMIT_DAY` | Daily API limit | `40 per day` |
| `RATE_LIMIT_HOUR` | Hourly API limit | `5 per hour` |

### Model Options

- `gemini-2.5-flash` (recommended)
- `gemini-1.5-flash`
- Other Gemini models as available

## Testing

Run the test script to validate the extraction pipeline:

```bash
python test_script.py
```

## API Endpoints

### POST `/predict`
Process medication text and return structured data.

**Request:**
```bash
curl -X POST http://localhost:5000/predict \
  -H "Content-Type: text/plain" \
  -d "Metformin 500mg tablet, take 1 tablet by mouth twice daily"
```

**Response:**
```json
{
  "medications": [...],
  "raw_extractions": [...],
  "text": "input text",
  "raw_prompt": "generated prompt"
}
```

### GET `/api/samples`
Retrieve available sample medication lists.

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- Built with [LangExtract](https://github.com/langchain-ai/langextract) for robust entity extraction
- Powered by Google's Gemini language models
- Inspired by the need for better clinical data structuring

## Support

For issues, questions, or contributions:
- Open an issue on GitHub
- Check the documentation in the code comments
- Review the sample data in the `data/` directory

---

**Note**: This tool is for demonstration and research purposes. Always validate extracted medical information with qualified healthcare professionals before clinical use.


