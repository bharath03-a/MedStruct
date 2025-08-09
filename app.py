import logging
import os
import json
import shutil
import time
import hashlib
from dotenv import load_dotenv


from flask import Flask, request, jsonify, render_template
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

# importing custom modules
from sanitizer import preprocess_ccda_xml
from sharing import SocialSharingConfig
from structure_report import ReportStructurer, ResponseDict

import constants as CNST

logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )
logger = logging.getLogger(__name__)

class Model:
    def __init__(self):
        load_dotenv()
        self.api_key = os.getenv("API_KEY")
        if not self.api_key:
            logger.error("API_KEY is not set in environment variables")
            raise ValueError("API_KEY is not set in environment variables")
        
        self._structures : dict[str, ReportStructurer] = {}

        default_model_id = os.getenv("MODEL_ID")
        self._structures[default_model_id] = ReportStructurer(
            model_id=default_model_id,
            api_key=self.api_key,
        )

        logger.info(f"Initialized model with model_id: {default_model_id}")

    def _get_structurer(self, model_id: str) -> ReportStructurer:
        if model_id not in self._structures:
            logger.info(f"Creating new structure for model_id: {model_id}")
            self._structures[model_id] = ReportStructurer(
                model_id=model_id,
                api_key=self.api_key,
            )
        return self._structures[model_id]
    
    def predict(self, model_id: str, data: str) -> ResponseDict:
        logger.info(f"Predicting for model_id: {model_id}")
        try:
            structure = self._get_structurer(model_id)
            response = structure.predict(data)
            logger.info(f"Result preview: {str(response)[:100]}...")
            return response
        except Exception as e:
            logger.error(f"Error predicting for model_id: {model_id}")
            raise e

model = Model()

app = Flask(
    __name__,
    static_folder="static",
    static_url_path="/static",
    template_folder="templates",
)

limiter = Limiter(
    get_remote_address,
    app=app,
    default_limits=[
        os.environ.get("RATE_LIMIT_DAY", "40 per day"),
        os.environ.get("RATE_LIMIT_HOUR", "5 per hour")
    ],
    storage_uri=os.environ.get("RATE_LIMIT_STORAGE_URI", "memory://"),
)

@app.route("/")
def index():

    social_context = SocialSharingConfig.get_sharing_context(request.url_root)
    return render_template("index.html", **social_context)

@app.route("/predict", methods=["POST"])
@limiter.limit(os.environ.get("RATE_LIMIT_PREDICT", "40 per day"))
def predict():

    start_time = time.time()

    try:
        data = request.get_data(as_text=True)

        if not data or not data.strip():
            return (jsonify({"error": "Missing data", 
                            "message": "Please provide a valid text input",
                            "max_length": CNST.MAX_INPUT_LENGTH}), 400)

        if len(data) > CNST.MAX_INPUT_LENGTH:
            return (jsonify({"error": "Input too long", 
                            "message": "Please provide a text input shorter than 10000 characters",
                            "max_length": CNST.MAX_INPUT_LENGTH}), 400)

        model_id = request.headers.get("X-Model-Id", os.environ.get("MODEL_ID", "gemini-2.5-flash"))

        processed_data = preprocess_ccda_xml(data)

        try:
            req_id = hashlib.md5(
                f"{request.remote_addr}-{time.time()/3600}-{model_id}".encode()
            ).hexdigest()[:8]

            logger.info(f"API CALL [REQ_ID: {req_id}] [MODEL_ID: {model_id}] [TIME: {time.time() - start_time:.2f}s]")

            response = model.predict(model_id, processed_data)

            response["sanitized_input"] = processed_data

            logger.info(f"API RESPONSE [REQ_ID: {req_id}] [MODEL_ID: {model_id}] [TIME: {time.time() - start_time:.2f}s]")

            return (jsonify(response), 200)
        except TypeError as e:
            logger.error(f"Type error predicting: {str(e)}", exc_info=True)
            return (jsonify({"error": str(e)}), 400)
        except Exception as e:
            logger.error(f"Error predicting: {str(e)}", exc_info=True)
            return (jsonify({"error": "Processing error, please try different input"}), 500)

    except Exception as e:
        logger.error(f"Error predicting: {str(e)}", exc_info=True)
        return (jsonify({"error": str(e)}), 500)
    
@app.route("/api/samples")
def get_samples():
    """Get sample examples with their XML content"""
    try:
        # Load the sample examples JSON
        samples_path = os.path.join(app.static_folder, 'sample_examples.json')
        with open(samples_path, 'r') as f:
            samples_data = json.load(f)
        
        # Load XML content for each sample
        for sample in samples_data['MED_SAMPLES']:
            if 'file' in sample:
                xml_path = os.path.join(os.path.dirname(__file__), sample['file'])
                try:
                    with open(xml_path, 'r', encoding='utf-8') as f:
                        sample['text'] = f.read()
                except FileNotFoundError:
                    logger.warning(f"XML file not found: {xml_path}")
                    sample['text'] = f"File not found: {sample['file']}"
                except Exception as e:
                    logger.error(f"Error reading XML file {xml_path}: {str(e)}")
                    sample['text'] = f"Error reading file: {str(e)}"
        
        return jsonify(samples_data)
    except Exception as e:
        logger.error(f"Error loading samples: {str(e)}")
        return jsonify({"error": "Failed to load samples"}), 500

@app.errorhandler(429)
def rate_limit_exceeded(e):
    return (jsonify({"error": "Rate limit exceeded", "message": str(e.description)}), 429)
    
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080, debug=True)