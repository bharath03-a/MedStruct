document.addEventListener('DOMContentLoaded', () => {
    const inputText = document.getElementById('input-text');
    const predictButton = document.getElementById('predict-button');
    const modelSelect = document.getElementById('model-select');
    const outputText = document.getElementById('output-text');
    const rawOutput = document.getElementById('raw-output');
    const promptOutput = document.getElementById('prompt-output');
    const loadingOverlay = document.getElementById('loading-overlay');
    const promptToggle = document.getElementById('prompt-toggle');
    const rawToggle = document.getElementById('raw-toggle');
    const samplesContainer = document.querySelector('.sample-buttons');
  

    const handlePredict = async () => {
      const text = inputText.value;
      if (!text.trim()) {
        outputText.textContent = 'Please enter a medication list or select a sample.';
        return;
      }
  
      loadingOverlay.style.display = 'flex'; // Show spinner
      predictButton.disabled = true;
  
      try {
        const modelId = modelSelect.value;
        const response = await fetch('/predict', {
          method: 'POST',
          headers: {
            'Content-Type': 'text/plain',
            'X-Model-Id': modelId,
          },
          body: text,
        });
  
        const result = await response.json();
  
        if (!response.ok) {
          throw new Error(result.error || `Request failed with status ${response.status}`);
        }
        
        displayResults(result);
  
      } catch (error) {
        console.error('Prediction failed:', error);
        outputText.textContent = `Error: ${error.message}`;
        // Ensure raw data and prompt views are cleared on error
        rawOutput.textContent = JSON.stringify({ error: error.message }, null, 2);
        promptOutput.textContent = '';
      } finally {
        loadingOverlay.style.display = 'none'; // Hide spinner
        predictButton.disabled = false;
      }
    };
  
    /**
     * Renders the data from the backend into the UI
     * @param {object} data The JSON response from the /predict endpoint
     */
    const displayResults = (data) => {
      if (data.medications && data.medications.length > 0) {
        const formattedMeds = data.medications
          .map(med => {
              const attributes = Object.entries(med.attributes)
                  .map(([key, value]) => `    - ${key}: ${value.join(', ')}`)
                  .join('\n');
              return `Drug: ${med.drug_name}\n  Raw Text: "${med.raw_text}"\n  Attributes:\n${attributes}`;
          }).join('\n\n');
        outputText.textContent = formattedMeds;
      } else {
        outputText.textContent = "No medications were extracted. Check the 'Raw Data' view for more details.";
      }
  
      rawOutput.textContent = JSON.stringify(data, null, 2);
      promptOutput.textContent = data.raw_prompt || 'Prompt data is not available.';
    };
    
    const populateSamples = async () => {
      if (!samplesContainer) return;
  
      try {
        // Fetch samples from the backend API
        const response = await fetch('/api/samples');
        if (!response.ok) {
          throw new Error(`Failed to fetch samples: ${response.status}`);
        }
        
        const samplesData = await response.json();
        const MED_SAMPLES = samplesData.MED_SAMPLES || [];
  
        samplesContainer.innerHTML = '';
  
        MED_SAMPLES.forEach(sample => {
          const buttonDiv = document.createElement('div');
          buttonDiv.classList.add('sample-button');
  
          const titleSpan = document.createElement('span');
          titleSpan.classList.add('sample-title');
          titleSpan.textContent = sample.name;
  
          const tagSpan = document.createElement('span');
          tagSpan.classList.add('sample-tag', sample.tagClass);
          tagSpan.textContent = sample.tag;
  
          buttonDiv.appendChild(titleSpan);
          buttonDiv.appendChild(tagSpan);
          
          buttonDiv.addEventListener('click', (e) => {
            document.querySelectorAll('.sample-button.active').forEach(btn => btn.classList.remove('active'));
            e.currentTarget.classList.add('active');
  
            inputText.value = sample.text;
            // Clear previous outputs when loading new sample
            outputText.textContent = 'Sample loaded. Click "Process" to analyze the medication data.';
            rawOutput.textContent = '';
            promptOutput.textContent = '';
          });
  
          samplesContainer.appendChild(buttonDiv);
        });
      } catch (error) {
        console.error('Error loading samples:', error);
        // Fallback to show error message
        samplesContainer.innerHTML = '<div class="error-message">Failed to load sample examples</div>';
      }
    };
  
    predictButton.addEventListener('click', handlePredict);
  
    rawToggle.addEventListener('change', () => {
      const isChecked = rawToggle.checked;
      rawOutput.style.display = isChecked ? 'block' : 'none';
      outputText.style.display = isChecked ? 'none' : 'block';
    });
    
    promptToggle.addEventListener('change', () => {
      const isChecked = promptToggle.checked;
      promptOutput.style.display = isChecked ? 'block' : 'none';
      document.getElementById('input-text-container').style.display = isChecked ? 'none' : 'block';
    });
    
    populateSamples();
  });