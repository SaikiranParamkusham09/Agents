# 🗺️ Gemini + Google Maps Grounding (Streamlit)

An interactive chat application that combines Google's Gemini AI with Google Maps grounding to provide location-aware responses to user queries.

## Features

- Interactive chat interface built with Streamlit
- Integration with Google's Gemini AI models
- Google Maps grounding for location-aware responses
- Optional Google Search grounding
- Customizable location settings via latitude/longitude
- Source attribution for Google Maps references
- Multiple Gemini model options:
  - gemini-2.5-pro
  - gemini-2.5-flash
  - gemini-2.5-flash-lite
  - gemini-2.0-flash

## Setup

1. Clone this repository
2. Install dependencies:
```bash
pip install streamlit google-genai
```

3. Set up environment variables:
```bash
GOOGLE_API_KEY="your_api_key_here"  # or GEMINI_API_KEY
DEFAULT_LAT="optional_default_latitude"
DEFAULT_LNG="optional_default_longitude"
```

4. Run the application:
```bash
streamlit run app.py
```

## Usage

1. Configure settings in the sidebar:
   - Select Gemini model
   - Toggle Google Maps/Search grounding
   - Set location coordinates (optional)

2. Enter queries in the chat input, such as:
   - "Best kid-friendly beaches near Vizag open now?"
   - "Popular restaurants in this area?"
   - "Tourist attractions within walking distance?"

## Environment Variables

- `GOOGLE_API_KEY` or `GEMINI_API_KEY`: Required for API access
- `DEFAULT_LAT`: Optional default latitude
- `DEFAULT_LNG`: Optional default longitude
- `GEMINI_MODEL`: Optional default model selection

## Contributing

Feel free to open issues or submit pull requests for improvements.

