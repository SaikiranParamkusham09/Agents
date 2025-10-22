import os
import textwrap
from typing import List, Optional

import streamlit as st

# Google Gemini SDK (pip install google-genai)
from google import genai
from google.genai import types

# ------------------- App Config -------------------
st.set_page_config(page_title="Gemini + Google Maps (Streamlit)", page_icon="🗺️", layout="centered")

st.title("🗺️ Gemini + Google Maps Grounding (Streamlit)")
st.caption(
    "Ask about places, trips, timings, kid-friendly spots, etc. "
    "This app uses the Gemini API with **Grounding via Google Maps**; "
    "sources are shown under each answer when available."
)

# Auth: the SDK reads GOOGLE_API_KEY or GEMINI_API_KEY
try:
    client = genai.Client()
except Exception as e:
    st.error(
        "Gemini client init failed. Make sure you set `GOOGLE_API_KEY` (or `GEMINI_API_KEY`) "
        "in your environment and restarted the app.\n\n"
        f"Details: {e}"
    )
    st.stop()

# Defaults via env
DEFAULT_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
DEFAULT_LAT = os.getenv("DEFAULT_LAT", "")
DEFAULT_LNG = os.getenv("DEFAULT_LNG", "")

# ------------------- Sidebar Controls -------------------
with st.sidebar:
    st.subheader("Settings")
    model = st.selectbox(
        "Gemini model",
        ["gemini-2.5-pro", "gemini-2.5-flash", "gemini-2.5-flash-lite", "gemini-2.0-flash"],
        index=["gemini-2.5-pro", "gemini-2.5-flash", "gemini-2.5-flash-lite", "gemini-2.0-flash"].index(DEFAULT_MODEL) if DEFAULT_MODEL in
        ["gemini-2.5-pro", "gemini-2.5-flash", "gemini-2.5-flash-lite", "gemini-2.0-flash"] else 1
    )
    enable_maps = st.checkbox("Enable Google Maps grounding", value=True)
    enable_search = st.checkbox("Also enable Google Search grounding", value=False)

    st.markdown("---")
    lat = st.text_input("Latitude (optional)", value=DEFAULT_LAT, placeholder="e.g., 17.3850 for Hyderabad")
    lng = st.text_input("Longitude (optional)", value=DEFAULT_LNG, placeholder="e.g., 78.4867")

    st.markdown("**Tip:** Provide lat/lng to localize results. Leave blank for generic answers.")
    st.markdown("---")
    st.markdown(
        "Env keys used: `GOOGLE_API_KEY` (or `GEMINI_API_KEY`).\n\n"
        "Use `DEFAULT_LAT` and `DEFAULT_LNG` to prefill location."
    )

# ------------------- Helpers -------------------
SYSTEM_PREAMBLE = textwrap.dedent("""
You are a helpful local guide. When a user asks geo questions, use Google Maps grounding for accurate, up-to-date answers.
When Maps sources are present, show them clearly under the answer.
""").strip()

def build_tools(enable_maps: bool, enable_search: bool) -> List[types.Tool]:
    tools: List[types.Tool] = []
    if enable_maps:
        tools.append(types.Tool(google_maps=types.GoogleMaps()))
    if enable_search:
        tools.append(types.Tool(google_search=types.GoogleSearch()))
    return tools

def build_tool_config(lat_str: str, lng_str: str) -> Optional[types.ToolConfig]:
    lat_str = (lat_str or "").strip()
    lng_str = (lng_str or "").strip()
    if not lat_str or not lng_str:
        return None
    try:
        lat_f = float(lat_str)
        lng_f = float(lng_str)
    except ValueError:
        st.warning("Latitude/Longitude must be numeric. Ignoring location for this request.")
        return None
    return types.ToolConfig(
        retrieval_config=types.RetrievalConfig(
            lat_lng=types.LatLng(latitude=lat_f, longitude=lng_f)
        )
    )

def extract_maps_sources(response) -> str:
    """
    Build a Markdown list of Google Maps sources when the model grounded its answer with Maps.
    """
    try:
        cand = response.candidates[0]
        gm = getattr(cand, "grounding_metadata", None)
        if not gm or not getattr(gm, "grounding_chunks", None):
            return ""
        lines = []
        for chunk in gm.grounding_chunks:
            # Only show items that actually came from Maps
            if getattr(chunk, "maps", None):
                title = chunk.maps.title or "Google Maps source"
                # try both fields (names vary by SDK release)
                uri = getattr(chunk.maps, "uri", None) or getattr(chunk.maps, "google_maps_uri", "") or ""
                if uri:
                    lines.append(f"- [{title}]({uri})")
        if not lines:
            return ""
        return "\n".join(lines)
    except Exception:
        return ""

def generate_reply(user_text: str) -> str:
    tools = build_tools(enable_maps=enable_maps, enable_search=enable_search)
    tool_cfg = build_tool_config(lat, lng)

    cfg = types.GenerateContentConfig(tools=tools)
    if tool_cfg is not None:
        cfg.tool_config = tool_cfg

    resp = client.models.generate_content(
        model=model,
        contents=f"{SYSTEM_PREAMBLE}\n\nUser: {user_text}",
        config=cfg,
    )

    answer = resp.text or "(No response text)"
    srcs = extract_maps_sources(resp)
    if srcs:
        answer += "\n\n---\n**Sources (Google Maps):**\n" + srcs
    return answer


# ------------------- Chat UI -------------------
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []  # list of dicts: {"role": "user"/"assistant", "content": str}

# render past
for msg in st.session_state.chat_history:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# input
prompt = st.chat_input("Ask about places (e.g., 'Best kid-friendly beaches near Vizag open now?')")
if prompt:
    st.session_state.chat_history.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        try:
            with st.spinner("Thinking with Gemini + Google Maps…"):
                reply = generate_reply(prompt)
            st.markdown(reply)
            st.session_state.chat_history.append({"role": "assistant", "content": reply})
        except Exception as e:
            st.error(f"Request failed: {e}")
