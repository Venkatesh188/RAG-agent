# Automotive Recall Agent Assessment Materials

This package contains all materials needed for the hands-on RAG agent development assessment.

## Contents

### 1. Recall Documents (`data/recalls/`)
15 realistic automotive recall documents covering various manufacturers and issues:
- Honda Civic 2023 (fuel pump and camera)
- Honda Accord 2021 (transmission)
- Toyota RAV4 2022 (brakes - safety critical)
- Toyota Camry 2023 (airbag)
- Ford F-150 2022 (suspension)
- Ford Escape 2023 (electrical - fire risk)
- Tesla Model 3 2023 (steering)
- Tesla Model Y 2022 (seat belts)
- Chevrolet Silverado 2023 (engine)
- Chevrolet Equinox 2022 (fuel tank)
- Nissan Altima 2023 (headlights)
- Nissan Rogue 2022 (CVT transmission)
- Hyundai Tucson 2023 (parking brake)
- Hyundai Sonata 2022 (software/ECU)

### 2. Test Queries (`test_queries.json`)
5 test queries with expected behaviors and required response elements:
1. General recall query (Honda Civic)
2. VIN-specific check (with API call)
3. Safety-critical brake recall (Toyota RAV4)
4. Brand-specific query (Tesla Model 3)
5. VIN check with no recalls (negative case)

### 3. Mock VIN API Server (`mock_vin_api.py`)
A simple Flask server that simulates the VIN checker API for testing.

## Setup Instructions for Assessment Environment

### 1. Extract this package
```bash
unzip recall_agent_assessment.zip
cd recall_agent_assessment
```

### 2. Start the mock VIN API server
```bash
# Install Flask if not already installed
pip install flask

# Start the server (runs on http://localhost:8000)
python mock_vin_api.py
```

Keep this server running in a separate terminal during the assessment.

### 3. Verify VIN API is working
```bash
curl -X POST http://localhost:8000/check-vin \
  -H "Content-Type: application/json" \
  -d '{"vin": "2HGFC2F59MH123456"}'
```

Expected response:
```json
{
  "vin": "2HGFC2F59MH123456",
  "is_affected": true,
  "recall_numbers": ["21V-234"],
  "vehicle_info": {
    "year": 2021,
    "make": "Honda",
    "model": "Accord"
  }
}
```

### 4. Check health endpoint
```bash
curl http://localhost:8000/health
```

Should return: `{"status": "ok"}`

## For Candidates

Place your working code in the root directory:
- `main.py` - Your agent implementation
- `requirements.txt` - Your dependencies
- `README.md` - Your documentation
- Any additional modules as needed

The recall documents in `data/recalls/` are available for your RAG system.

The test queries in `test_queries.json` should be used to evaluate your agent.

## Test VINs

The mock API recognizes these VINs:
- `2HGFC2F59MH123456` → 2021 Honda Accord, affected by recall 21V-234
- `5YJ3E1EA5MF123456` → 2023 Tesla Model 3, affected by recall 23V-789
- Any other valid 17-character VIN → Not affected by recalls

Invalid VINs (not 17 characters) will return an error.

## Document Statistics

- Total documents: 15
- Total recall numbers: 15
- Manufacturers covered: Honda, Toyota, Ford, Tesla, Chevrolet, Nissan, Hyundai
- Safety-critical recalls: 3 (Toyota RAV4 brakes, Ford Escape electrical, Hyundai Sonata stalling)
- Average document length: ~1200 words
- Date range: 2021-2023 model years

## Assessment Environment Requirements

- Python 3.9+
- Internet access for API key generation and package installation
- Sudo access for installing packages
- VSCode or terminal access
- Minimum 4GB RAM recommended for vector database operations

## API Key Resources

Candidates should obtain a free API key from one of:
- **Gemini API**: https://aistudio.google.com/app/apikey
- **Groq API**: https://console.groq.com/keys

Both offer sufficient free tier quota for this assessment.

## Support

For assessment setup issues, contact the assessment coordinator.
For technical questions during the assessment, candidates should think aloud and document their approach.
