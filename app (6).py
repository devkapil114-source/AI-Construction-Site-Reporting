# AI Construction Site Reporting Assistant
# Create this file in your repo for the native dark theme:
# .streamlit/config.toml
# [theme]
# base = "dark"
# backgroundColor = "#0F172A"
# secondaryBackgroundColor = "#1E293B"
# textColor = "#F8FAFC"
# primaryColor = "#F59E0B"
"""
================================================================================
AI Construction Site Reporting Assistant
PakAngels Generative & Agentic AI Training (Cohort 12 Mid-Term Hackathon)
Audit Remediated Edition — Al Bidaar Technologies Report (19 Dec 2026)
================================================================================
Fixes implemented:
  B01 (Critical): Content-hash approval invalidation on ANY edit/photo change;
                  locks Final Approved PDF until re-approved; DRAFT watermark.
  B02 (High):     Strict required header validation (trimmed, valid date) blocks
                  Next on Project Details and blocks final Approval.
  B03 (High):     High-contrast #122B3D navy sidebar (#FFFFFF inactive, #F97316
                  active) and calm #F4F6F8 light theme with #16A34A success.
  B04 (High):     Single shared navigation state, zero duplicate nav rows, one
                  clear 5-step progress indicator synced everywhere.
  B05 (Medium):   Consistent 25 MB audio upload limit in UI label, dropzone CSS,
                  and backend validation before calling Whisper.
  B06 (Medium):   English display normalization (e.g. "2 ghanta" / "2 ghantay" /
                  "دو گھنٹے" -> "2 hours") while keeping verbatim source quotes.
  B07 (Medium):   Stable activity IDs (ACT-001, ...) for photo linking and live
                  recomputed unassigned/assigned counts on every interaction.
  U01 (Critical): Real Groq Whisper transcription now sends named BytesIO audio;
                  no silent demo substitution; missing keys/short audio/errors surface.
  U02 (High):     Voice transcript state is cleared on replacement and tagged REAL GROQ
                  or MANUAL; combined source context feeds extraction.
  U03 (High):     Groq Vision photo descriptions, user confirmation, activity links,
                  image compression, and DPR photographic record integration.
  U04 (High):     Video upload, MoviePy audio extraction, Whisper transcription,
                  OpenCV 10/50/90% key frames, and attachable DPR photos.
  U05 (High):     Source provenance tags [Voice]/[Video]/[Photo]/[Typed] are retained
                  during extraction; requested LLM model and temperature configured.

Reliability & Features (F01-F07, API matrix):
  - 100% Free-Tier stack: Streamlit Community Cloud Free + Groq Free-Tier
    open-weight models (see MODEL CONFIG: TEXT_MODEL, TEXT_MODEL_FAST,
    VISION_MODEL, WHISPER_MODEL) + automatic offline Rule-Based Fallback Extractor.
  - Bounded exponential backoff with jitter & Retry-After header handling
    for HTTP 429 and transient 5xx/timeouts; never retries 401/403/400/413.
  - Double-submit guard, strict Pydantic v2 validation (non-negative numbers).
  - Controlled provenance tags: Live AI (Groq) | Rule-Based Fallback | Preloaded Demo.
  - F01 Report History (session + runtime temp cache + JSON archive import/export)
  - F02 Non-binding photo-to-activity match suggestions (user must confirm)
  - F03 Missing-fact clarification loop (max 3 rounds, Required vs Optional)
  - F04 Explicit side-by-side Conflict Resolution blocking Approval until resolved
  - F05 Dashboard insights with quantities grouped by unit & trend charts
  - F06 Reliable voice record / stop / replay / delete / re-record / upload flow
  - F07 Structured diagnostic event log (no secrets or raw audio ever logged)

CHANGELOG — ENGLISH OUTPUT ALWAYS (19 Dec 2026)
  E01 Voice -> English: transcribe_audio() now calls Groq
      client.audio.translations.create() (model whisper-large-v3,
      response_format=verbose_json, temperature=0.0) with a construction
      vocabulary prompt. The `language` kwarg was REMOVED (the translations
      API rejects it). Any spoken language (Urdu, Sindhi, Punjabi, Pashto,
      mixed) comes back as English text.
  E02 UI: "Transcript" -> "English Translation (Auto)" with a
      "🌐 Translated to English" badge. Language dropdown kept for user
      information only (never sent to the API) with a short helper line
      (UI text later simplified in v3 to "Output language: English").
  E03 Video -> English: video speech goes through the SAME translation
      function as voice. MoviePy/OpenCV are no longer required:
        1) if an `ffmpeg` binary exists, audio is extracted to 16 kHz mono;
        2) otherwise MP4/MOV/WEBM up to 25 MB are sent straight to Whisper
           (Groq accepts mp4/webm containers directly);
        3) otherwise a clear message asks for a separate voice note.
      Key frames use ffmpeg, then OpenCV if installed; if neither exists a
      clear message is shown. Video upload never crashes the app.
  E04 Photos -> English: Groq Vision with the exact construction-engineer
      system instruction (English only, bullet points, no invented
      quantities). Uses VISION_MODEL (see MODEL CONFIG / CHANGELOG v2).
      Badge "🤖 AI Description (English) - Please Confirm"; description is
      editable; each photo is assigned to an Activity via dropdown.
      Added "Analyze All Photos" button.
  E05 Final DPR English only: extraction prompt states input may be any
      language, output ONLY professional English, never Urdu/Hindi script.
      Combined = Voice English + Video English + Photo English + Typed
      notes, each tagged [Voice] [Video] [Photo] [Typed]; every extracted
      fact carries its source tag. Missing values display
      "Not Reported / Needs Confirmation"; nothing is invented.
  E06 Typed notes are now stored separately from the voice translation
      (previously the typed box was pre-filled with the voice text, which
      duplicated it and re-tagged voice as Typed). Combined source text is
      stored and printed in the PDF appendix.
  E07 Widget state is refreshed when a new translation / AI description
      arrives, so the editable boxes always show the newest English text.
  E08 Demo sample still loads ONLY on a "Load Demo Sample" button click;
      demo text is placed in Typed notes, never as a voice translation.

CHANGELOG v2 — GROQ MODEL CLEAN-UP + PHOTO + iPHONE AUDIO (19 Dec 2026)
  M01 Removed every Groq model that is shut down for free/developer
      accounts: the Llama 3.2 vision previews (90B and 11B), Llama 4 Scout,
      Llama 4 Maverick, Llama 3.3 70B Versatile, Llama 3.1 8B Instant,
      Qwen3 32B and Qwen 3.6 27B. None of their IDs remain in this file.
  M02 All model names now live in ONE place (MODEL CONFIG below):
        TEXT_MODEL      = "openai/gpt-oss-120b"  (DPR extraction)
        TEXT_MODEL_FAST = "openai/gpt-oss-20b"   (fallback)
        VISION_MODEL    = "qwen/qwen3.8-27b"     (photo analysis)
        WHISPER_MODEL   = "whisper-large-v3"     (voice + video translation)
      VISION_MODELS = ["qwen/qwen3.8-27b"] only. Settings can only pick
      TEXT_MODEL / TEXT_MODEL_FAST, even if the key lists other models.
  M03 gpt-oss reasons before answering: DPR extraction now sends
      max_tokens=4000 with reasoning_effort="low"; an empty answer is
      treated as an error and retried / falls back instead of giving an
      empty DPR.
  P01 Photo analysis: photo resized to max 1024 px wide, JPEG quality 80,
      sent as OpenAI-style image_url to VISION_MODEL with the exact system
      instruction (falls back to sending it in the user turn if the model
      rejects a system message). Any <think> reasoning text is stripped.
      On failure a real st.error() is shown, the description box stays
      editable for manual typing, and the photo still attaches to the DPR.
  A01 iPhone audio: recorded notes play with format="audio/webm". iPhone /
      iPad Safari cannot play WebM, so on those devices (and whenever the
      player fails) the app shows "Recording attached (XX KB) - playback
      not supported on this device" instead of a broken player. Playback
      never blocks translation.
  A02 Recordings under 20 KB show "Recording too short, please speak at
      least 10 seconds" and the API is not called.

CHANGELOG v3 — UI POLISH ONLY (19 Dec 2026)
  No technical/logic/model change. UI, icons, app name, delete buttons only.
  U01 Renamed to "AI Construction Site Reporting Assistant" (short name
      "AI Site Reporting Assistant" in the sidebar and on mobile) in the
      browser tab, header, sidebar, PDF header/footer, JSON export and
      placeholder images. The old name no longer appears anywhere.
  U02 Roman Urdu helper line under the language selector deleted with its
      box; replaced by one caption: "Output language: English". Roman Urdu
      placeholder/help text replaced with plain English, and trade labels
      now read "Laborer", "Mason", "Contractor". (Demo sample data and the
      parser keywords that understand Urdu input are unchanged.)
  U03 Icons added to sidebar items, the workflow step bar, section headings,
      main buttons and key field labels (icon + space + text).
  U04 Workflow step bar and st.tabs styled as large bold tabs: 17px (16px on
      mobile), weight 700, 52px tall, amber active tab, horizontal scroll on
      mobile instead of shrinking. Sidebar items 16px / 600, amber selected.
  U05 Dark professional theme with amber #F59E0B accent: dark inputs,
      labels, help text, uploaders (amber dashed border), camera, expanders,
      metrics, tables, alerts, charts; no white patches.
  U06 Remove buttons: "🗑 Remove This Photo" under each photo
      (key del_photo_<id>), "🗑 Remove All Photos" when there are 2+,
      "🗑 Remove Voice Note", "🗑 Remove Video". Each one resets its own
      uploader/recorder through a counter key so you can upload or record
      again at once, shows "Removed. You can upload again.", and never
      touches project info, typed notes or the other media.
  Create this file next to app.py for the matching native dark theme:
      # .streamlit/config.toml
      # [theme]
      # base = "dark"
      # backgroundColor = "#0F172A"
      # secondaryBackgroundColor = "#1E293B"
      # textColor = "#F8FAFC"
      # primaryColor = "#F59E0B"

Run locally:
    streamlit run app.py
================================================================================
"""

from __future__ import annotations

import csv
import datetime as dt
import hashlib
import html
import base64
import io
import json
import math
import os
import random
import re
import tempfile
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from fpdf import FPDF
from PIL import Image, ImageDraw, ImageFont
from pydantic import BaseModel, Field, ValidationError

# Optional local .env loading (never committed to GitHub)
try:
    from dotenv import load_dotenv

    load_dotenv()
except Exception:
    pass  # python-dotenv is optional; Streamlit Cloud uses st.secrets.

# Optional Groq SDK
try:
    from groq import Groq

    GROQ_SDK_AVAILABLE = True
except Exception:
    Groq = None  # type: ignore
    GROQ_SDK_AVAILABLE = False

# Optional in-browser mic recorder
try:
    from streamlit_mic_recorder import mic_recorder

    MIC_RECORDER_AVAILABLE = True
except Exception:
    mic_recorder = None
    MIC_RECORDER_AVAILABLE = False

# Optional HarfBuzz complex script shaping for Arabic/Urdu/Sindhi/Pashto PDF text
try:
    import uharfbuzz  # noqa: F401

    HARFBUZZ_AVAILABLE = True
except Exception:
    HARFBUZZ_AVAILABLE = False


# ==============================================================================
# 1. CONSTANTS, FREE-TIER MODELS, PALETTE & LANGUAGE REGISTRY
# ==============================================================================
# ------------------------------------------------------------------------------
# MODEL CONFIG — the ONLY place Groq model names are defined (Dec 2026)
# ------------------------------------------------------------------------------
TEXT_MODEL = "openai/gpt-oss-120b"      # DPR generation, extraction
TEXT_MODEL_FAST = "openai/gpt-oss-20b"  # fallback / quick tasks
VISION_MODEL = "qwen/qwen3.8-27b"       # ONLY vision model left on Groq
WHISPER_MODEL = "whisper-large-v3"      # voice + video translation

BRAND_NAME = "AI Construction Site Reporting Assistant"
SHORT_NAME = "AI Site Reporting Assistant"  # sidebar / mobile only
APP_TAGLINE = "Voice, photos and video to validated Daily Progress Reports"
MAX_AUDIO_MB = 25
MAX_AUDIO_BYTES = MAX_AUDIO_MB * 1024 * 1024
MAX_IMAGE_MB = 10
MAX_IMAGE_BYTES = MAX_IMAGE_MB * 1024 * 1024
ALLOWED_AUDIO_EXTS = ["mp3", "m4a", "wav", "webm", "ogg", "flac"]
ALLOWED_IMAGE_EXTS = ["jpg", "jpeg", "png", "webp"]
MAX_CLARIFICATION_ROUNDS = 3
API_TIMEOUT_SEC = 35.0
MAX_TRANSIENT_RETRIES = 2
UNASSIGNED_ID = "UNASSIGNED"
MISSING_LABEL = "Not Reported / Needs Confirmation"

# --- English-output pipeline (E01-E05) ---
# Groq's translation endpoint only supports whisper-large-v3 (not turbo).
TRANSLATION_WHISPER_MODEL = WHISPER_MODEL
WHISPER_DOMAIN_PROMPT = (
    "Construction site daily progress report. Slab, beam, column, concrete, shuttering, "
    "curing, steel fixing, brickwork, plaster, excavation, manpower, labour, mason, "
    "contractor, equipment, crane, mixer, delay."
)
OUTPUT_LANGUAGE_NOTE = "Output language: English"
# Container formats the Groq Whisper endpoint accepts directly.
WHISPER_DIRECT_EXTS = ["flac", "mp3", "mp4", "mpeg", "mpga", "m4a", "ogg", "wav", "webm"]
ALLOWED_VIDEO_EXTS = ["mp4", "mov", "webm", "mkv"]
MAX_VIDEO_MB = 50
MAX_VIDEO_BYTES = MAX_VIDEO_MB * 1024 * 1024
VISION_MODELS = [VISION_MODEL]  # only vision model left on Groq free/developer tier
VISION_SYSTEM_PROMPT = (
    "You are a construction site engineer. Describe ONLY what is visible in this photo, "
    "ONLY in professional English. Never reply in Urdu, Hindi, Sindhi, Punjabi or any other language. "
    "Cover: work activity, materials, equipment, manpower visible, safety observations, progress stage. "
    "Do not invent quantities you cannot clearly see. Use bullet points."
)

# 100% Free-Tier Groq Open-Weight / Active Models (No Credit Card Required)
FREE_WHISPER_MODELS = [WHISPER_MODEL]               # translation-capable
FREE_LLM_MODELS = [TEXT_MODEL, TEXT_MODEL_FAST]     # text / DPR models only
DEFAULT_WHISPER_MODEL = WHISPER_MODEL
DEFAULT_LLM_MODEL = TEXT_MODEL
DPR_MAX_TOKENS = 4000        # gpt-oss reasons first; lower values can return empty output
VISION_MAX_TOKENS = 2048
MIN_VOICE_BYTES = 20 * 1024  # below this the recording is too short to translate
MIN_VOICE_MSG = "Recording too short, please speak at least 10 seconds"

# Proposed 5-Screen Simplified Workflow + Sidebar Utilities (B04 single source of truth)
WORKFLOW_STEPS = [
    "Project Details",
    "Capture",
    "AI Draft",
    "Review",
    "PDF Preview",
]
UTILITY_VIEWS = [
    "Dashboard",
    "Report History",
    "Settings",
]
ALL_VIEWS = WORKFLOW_STEPS + UTILITY_VIEWS
# Display-only icons (screen names / session values are unchanged)
VIEW_ICONS = {
    "Project Details": "🏗",
    "Capture": "🎙",
    "AI Draft": "📝",
    "Review": "✅",
    "PDF Preview": "📄",
    "Dashboard": "🏠",
    "Report History": "📂",
    "Settings": "⚙",
}

SOURCE_TAGS = ["[Voice]", "[Video]", "[Photo]", "[Typed]"]
PROVENANCE_OPTIONS = SOURCE_TAGS + ["Source Transcript", "User-Edited", "Unconfirmed"]
STATUS_OPTIONS = ["Completed", "In Progress", "Delayed", "Not Started", "Needs Confirmation"]

# Pakistan-Focused Multilingual Support
LANGUAGES: Dict[str, Dict[str, Any]] = {
    "Auto-Detect": {"native": "Auto", "code": None, "tier": "Auto", "rtl": False, "hint": "Detects spoken language automatically."},
    "Urdu": {"native": "اردو", "code": "ur", "tier": "Tier 1", "rtl": True, "hint": "Primary language (Urdu / Roman Urdu / mixed)."},
    "English": {"native": "English", "code": "en", "tier": "Tier 1", "rtl": False, "hint": "Primary language (English)."},
    "Sindhi": {"native": "سنڌي", "code": "sd", "tier": "Tier 1", "rtl": True, "hint": "Primary language — review transcript carefully."},
    "Punjabi": {"native": "پنجابی", "code": "pa", "tier": "Tier 1", "rtl": True, "hint": "Primary language — review transcript carefully."},
    "Pashto": {"native": "پښتو", "code": "ps", "tier": "Tier 1", "rtl": True, "hint": "Primary language — review transcript carefully."},
    "Saraiki": {"native": "سرائیکی", "code": "ur", "tier": "Tier 2", "rtl": True, "hint": "Best-effort via Urdu. Verify transcript or type manually."},
    "Balochi": {"native": "بلوچی", "code": "ur", "tier": "Tier 2", "rtl": True, "hint": "Best-effort via Urdu. Verify transcript or type manually."},
    "Hindko": {"native": "ہندکو", "code": "pa", "tier": "Tier 2", "rtl": True, "hint": "Best-effort via Punjabi. Verify transcript or type manually."},
    "Brahui": {"native": "براہوئی", "code": "ur", "tier": "Tier 2", "rtl": True, "hint": "Best-effort only. Typed fallback recommended."},
    "Kashmiri": {"native": "کٲشُر", "code": "ur", "tier": "Tier 2", "rtl": True, "hint": "Best-effort only. Typed fallback recommended."},
    "Shina": {"native": "شینا", "code": "ur", "tier": "Tier 2", "rtl": True, "hint": "Best-effort only. Typed fallback recommended."},
}

# Roman Urdu / Urdu Number Words -> Digits (used ONLY in normalized matching copy)
NUMBER_WORDS: Dict[str, str] = {
    "ek": "1", "aik": "1", "ایک": "1",
    "do": "2", "دو": "2",
    "teen": "3", "تین": "3",
    "char": "4", "chaar": "4", "چار": "4",
    "panch": "5", "paanch": "5", "پانچ": "5",
    "chay": "6", "چھ": "6",
    "saat": "7", "سات": "7",
    "aath": "8", "آٹھ": "8",
    "nau": "9", "نو": "9",
    "das": "10", "دس": "10",
    "gyarah": "11", "barah": "12", "بارہ": "12",
    "pandrah": "15", "پندرہ": "15",
    "bees": "20", "بیس": "20",
    "pachees": "25", "پچیس": "25",
    "tees": "30", "تیس": "30",
    "chalis": "40", "چالیس": "40",
    "pentalis": "45", "پینتالیس": "45",
    "pachas": "50", "پچاس": "50",
    "sau": "100", "سو": "100",
    "first": "1st", "second": "2nd", "third": "3rd", "fourth": "4th", "fifth": "5th",
    "one": "1", "two": "2", "three": "3", "four": "4", "five": "5",
    "six": "6", "seven": "7", "eight": "8", "nine": "9", "ten": "10",
    "twelve": "12", "twenty": "20", "thirty": "30", "forty": "40", "fifty": "50",
}

# Construction Terminology Glossary (for normalization + photo match suggestions)
CONSTRUCTION_GLOSSARY: Dict[str, str] = {
    "slab": "slab", "سلیب": "slab",
    "beam": "beam", "بیم": "beam",
    "column": "column", "کالم": "column",
    "shuttering": "shuttering", "شٹرنگ": "shuttering", "formwork": "shuttering",
    "curing": "curing", "کیورنگ": "curing", "tarai": "curing",
    "steel fixing": "steel fixing", "sariya": "steel fixing", "سریا": "steel fixing", "rebar": "steel fixing",
    "concrete": "concrete pouring", "کنکریٹ": "concrete pouring",
    "brickwork": "brickwork", "chunaai": "brickwork", "چنائی": "brickwork", "masonry": "brickwork",
    "plaster": "plastering", "پلاسٹر": "plastering",
    "excavation": "excavation", "khudai": "excavation", "کھدائی": "excavation",
    "backfilling": "backfilling", "bharai": "backfilling",
    "pcc": "PCC", "rcc": "RCC",
    "cum": "m³", "cubic meter": "m³", "m3": "m³", "cft": "cft", "sqft": "sqft", "sqm": "m²",
    "mazdoor": "Laborer", "مزدور": "Laborer",
    "mistri": "Mason", "مستری": "Mason",
    "thekedar": "Contractor", "ٹھیکیدار": "Contractor",
    "pump": "Concrete Pump", "پمپ": "Concrete Pump",
    "mixer": "Concrete Mixer", "vibrator": "Concrete Vibrator",
}

# Runtime history cache path inside OS temp directory (keeps repo strictly 2 files!)
HISTORY_CACHE_PATH = Path(tempfile.gettempdir()) / "ai_site_reporting_history_v2.json"


# ==============================================================================
# 2. PAGE CONFIG & CALM HIGH-CONTRAST DESIGN SYSTEM (B03, B04, B05)
# ==============================================================================
st.set_page_config(
    page_title=BRAND_NAME,
    page_icon="🏗️",
    layout="wide",
    initial_sidebar_state="auto",  # collapsed on phones, open on desktop
)


def inject_css() -> None:
    """UI theme. v3: dark professional theme with amber #F59E0B accent (override block below)."""
    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Noto+Naskh+Arabic:wght@400;600;700&display=swap');

        :root {{
            --navy: #122B3D;
            --navy-soft: #1E3F57;
            --orange: #F97316;
            --orange-hover: #EA580C;
            --bg: #F4F6F8;
            --surface: #FFFFFF;
            --border: #D5DEE7;
            --text: #122B3D;
            --muted: #4A5F72;
            --success: #16A34A;
            --success-bg: #DCFCE7;
            --warn: #B45309;
            --warn-bg: #FEF3C7;
            --error: #B91C1C;
            --error-bg: #FEE2E2;
            --info: #0369A1;
            --info-bg: #E0F2FE;
        }}

        /* Calm light background */
        .stApp {{
            background-color: var(--bg) !important;
            font-family: 'Inter', 'Segoe UI', system-ui, sans-serif;
            color: var(--text);
            overflow-x: hidden;
        }}
        html, body, [class*="css"] {{
            font-family: 'Inter', 'Segoe UI', system-ui, sans-serif;
            color: var(--text);
        }}
        h1, h2, h3, h4 {{
            color: var(--navy) !important;
            font-weight: 700 !important;
            letter-spacing: -0.015em;
        }}
        .block-container {{
            padding-top: 1.25rem !important;
            padding-bottom: 3rem !important;
            max-width: 1180px !important;
        }}

        /* ===== B03 FIX: HIGH-CONTRAST NAVY SIDEBAR ===== */
        section[data-testid="stSidebar"] {{
            background-color: #122B3D !important;
            border-right: 2px solid #0B1B27 !important;
        }}
        section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"],
        section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
        section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] span,
        section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] li,
        section[data-testid="stSidebar"] label,
        section[data-testid="stSidebar"] .stCaption,
        section[data-testid="stSidebar"] small {{
            color: #F1F5F9 !important;
        }}
        section[data-testid="stSidebar"] hr {{
            border-color: rgba(255, 255, 255, 0.22) !important;
            margin: 0.8rem 0 !important;
        }}
        /* Inactive sidebar navigation buttons: crisp white text on navy */
        section[data-testid="stSidebar"] .stButton > button {{
            background-color: rgba(255, 255, 255, 0.08) !important;
            color: #FFFFFF !important;
            border: 1px solid rgba(255, 255, 255, 0.20) !important;
            border-radius: 10px !important;
            min-height: 44px !important;
            text-align: left !important;
            justify-content: flex-start !important;
            font-weight: 600 !important;
            font-size: 0.92rem !important;
            box-shadow: none !important;
            padding-left: 0.85rem !important;
            transition: background-color 0.15s ease, border-color 0.15s ease !important;
        }}
        section[data-testid="stSidebar"] .stButton > button:hover {{
            background-color: rgba(255, 255, 255, 0.18) !important;
            border-color: rgba(255, 255, 255, 0.45) !important;
            color: #FFFFFF !important;
        }}
        section[data-testid="stSidebar"] .stButton > button:focus-visible {{
            outline: 2px solid #F97316 !important;
            outline-offset: 2px !important;
        }}
        /* Active sidebar button (primary): solid Orange #F97316 with white text */
        section[data-testid="stSidebar"] .stButton > button[kind="primary"] {{
            background-color: #F97316 !important;
            border-color: #F97316 !important;
            color: #FFFFFF !important;
            font-weight: 700 !important;
        }}
        section[data-testid="stSidebar"] .stButton > button[kind="primary"]:hover {{
            background-color: #EA580C !important;
            border-color: #EA580C !important;
        }}
        /* Sidebar text inputs / selects keep crisp dark text on white */
        section[data-testid="stSidebar"] input,
        section[data-testid="stSidebar"] select {{
            color: #122B3D !important;
            background-color: #FFFFFF !important;
        }}
        /* Sidebar collapse toggle button visible */
        button[data-testid="stSidebarCollapseButton"],
        button[data-testid="stExpandSidebarButton"] {{
            color: #122B3D !important;
        }}

        /* Main area touch-friendly buttons */
        .stButton > button, .stDownloadButton > button {{
            min-height: 46px !important;
            border-radius: 10px !important;
            font-weight: 600 !important;
            font-size: 0.94rem !important;
            transition: background-color 0.15s ease, transform 0.1s ease !important;
        }}
        .stButton > button[kind="primary"],
        .stDownloadButton > button[kind="primary"] {{
            background-color: var(--orange) !important;
            border: 1px solid var(--orange) !important;
            color: #FFFFFF !important;
        }}
        .stButton > button[kind="primary"]:hover,
        .stDownloadButton > button[kind="primary"]:hover {{
            background-color: var(--orange-hover) !important;
            border-color: var(--orange-hover) !important;
        }}
        .stButton > button[kind="secondary"] {{
            background-color: #FFFFFF !important;
            border: 1.5px solid var(--border) !important;
            color: var(--navy) !important;
        }}
        .stButton > button[kind="secondary"]:hover {{
            background-color: #F1F5F9 !important;
            border-color: var(--navy) !important;
        }}
        .stButton > button:disabled {{
            background-color: #E2E8F0 !important;
            border: 1px solid #CBD5E1 !important;
            color: #64748B !important;
            cursor: not-allowed !important;
        }}

        /* Clean Inputs */
        .stTextInput input, .stTextArea textarea, .stDateInput input, .stNumberInput input {{
            background-color: #FFFFFF !important;
            color: #122B3D !important;
            border: 1px solid #CBD5E1 !important;
            border-radius: 9px !important;
            font-size: 0.95rem !important;
        }}
        .stTextInput input:focus, .stTextArea textarea:focus {{
            border-color: var(--orange) !important;
            box-shadow: 0 0 0 2px rgba(249, 115, 22, 0.18) !important;
        }}

        /* ===== B05 FIX: HIDE MISLEADING DEFAULT 200MB UPLOADER TEXT ===== */
        [class*="st-key-cap_audio_uploader"] [data-testid="stFileUploaderDropzoneInstructions"] span {{
            font-size: 0 !important;
            line-height: 0 !important;
        }}
        [class*="st-key-cap_audio_uploader"] [data-testid="stFileUploaderDropzoneInstructions"] span::after {{
            content: "Max {MAX_AUDIO_MB} MB per audio file • MP3, M4A, WAV, WEBM, OGG, FLAC";
            font-size: 0.78rem !important;
            line-height: 1.3 !important;
            color: #4A5F72 !important;
            display: block;
        }}
        [class*="st-key-cap_photo_uploader"] [data-testid="stFileUploaderDropzoneInstructions"] span {{
            font-size: 0 !important;
            line-height: 0 !important;
        }}
        [class*="st-key-cap_photo_uploader"] [data-testid="stFileUploaderDropzoneInstructions"] span::after {{
            content: "Max {MAX_IMAGE_MB} MB per image • JPG, PNG, WEBP";
            font-size: 0.78rem !important;
            line-height: 1.3 !important;
            color: #4A5F72 !important;
            display: block;
        }}

        /* Top Clean Brand Header */
        .app-header {{
            background: linear-gradient(135deg, #0F2027, #203A43, #2C5364);
            border: 1px solid #2C5364;
            border-left: 5px solid #FF6B35;
            border-radius: 12px;
            padding: 1rem 1.3rem;
            margin-bottom: 0.9rem;
            display: flex;
            flex-wrap: wrap;
            justify-content: space-between;
            align-items: center;
            gap: 0.75rem;
        }}
        .app-brand {{
            font-size: 1.35rem;
            font-weight: 800;
            color: #FFFFFF;
            line-height: 1.2;
        }}
        .app-sub {{
            font-size: 0.86rem;
            color: #E2E8F0;
            margin-top: 0.15rem;
        }}

        /* Single Clean 5-Step Progress Indicator (B04) */
        .step-track {{
            display: grid;
            grid-template-columns: repeat(5, 1fr);
            gap: 0.45rem;
            margin: 0.4rem 0 1.1rem 0;
        }}
        .step-node {{
            background: #FFFFFF;
            border: 1.5px solid var(--border);
            border-radius: 10px;
            padding: 0.52rem 0.35rem;
            text-align: center;
            font-size: 0.8rem;
            font-weight: 600;
            color: var(--muted);
        }}
        .step-node.done {{
            background: var(--success-bg);
            border-color: var(--success);
            color: #14532D;
        }}
        .step-node.active {{
            background: var(--navy);
            border-color: var(--navy);
            color: #FFFFFF;
            font-weight: 700;
        }}

        /* Cards & Section Containers */
        .card {{
            background: #FFFFFF;
            border: 1px solid var(--border);
            border-radius: 12px;
            padding: 1.1rem 1.25rem;
            margin-bottom: 0.9rem;
            box-shadow: 0 2px 8px rgba(18, 43, 61, 0.04);
        }}
        .card-title {{
            font-size: 1.02rem;
            font-weight: 700;
            color: var(--navy);
            margin-bottom: 0.45rem;
        }}
        .field-err {{
            color: var(--error);
            font-size: 0.82rem;
            font-weight: 600;
            margin: -0.55rem 0 0.55rem 0;
        }}

        /* Badges */
        .badge {{
            display: inline-flex;
            align-items: center;
            gap: 0.3rem;
            padding: 0.22rem 0.62rem;
            border-radius: 999px;
            font-size: 0.75rem;
            font-weight: 700;
            white-space: nowrap;
        }}
        .b-draft {{ background: #E2E8F0; color: #1E293B; border: 1px solid #CBD5E1; }}
        .b-clarify {{ background: var(--warn-bg); color: #92400E; border: 1px solid #FCD34D; }}
        .b-approved {{ background: var(--success-bg); color: #14532D; border: 1px solid #86EFAC; }}
        .b-error {{ background: var(--error-bg); color: var(--error); border: 1px solid #FCA5A5; }}
        .b-info {{ background: var(--info-bg); color: var(--info); border: 1px solid #7DD3FC; }}
        .b-live {{ background: #DCFCE7; color: #166534; border: 1px solid #86EFAC; }}
        .b-fallback {{ background: #FEF3C7; color: #92400E; border: 1px solid #FCD34D; }}
        .b-demo {{ background: #E0E7FF; color: #3730A3; border: 1px solid #A5B4FC; }}

        /* Flag Banners */
        .flag-box {{
            border-radius: 9px;
            padding: 0.68rem 0.9rem;
            margin-bottom: 0.5rem;
            font-size: 0.87rem;
            line-height: 1.45;
            color: #122B3D;
        }}
        .flag-error {{ background: var(--error-bg); border-left: 4px solid #DC2626; }}
        .flag-warning {{ background: var(--warn-bg); border-left: 4px solid #D97706; }}
        .flag-info {{ background: var(--info-bg); border-left: 4px solid #0284C7; }}

        /* KPI Grid */
        .kpi-row {{
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 0.75rem;
            margin-bottom: 1rem;
        }}
        .kpi-box {{
            background: #FFFFFF;
            border: 1px solid var(--border);
            border-top: 4px solid var(--navy);
            border-radius: 12px;
            padding: 0.9rem 1rem;
        }}
        .kpi-box.orange {{ border-top-color: var(--orange); }}
        .kpi-box.green {{ border-top-color: var(--success); }}
        .kpi-box.red {{ border-top-color: #DC2626; }}
        .kpi-lbl {{ font-size: 0.77rem; font-weight: 700; color: var(--muted); text-transform: uppercase; letter-spacing: 0.03em; }}
        .kpi-val {{ font-size: 1.85rem; font-weight: 800; color: var(--navy); line-height: 1.15; margin-top: 0.15rem; }}
        .kpi-sub {{ font-size: 0.76rem; color: var(--muted); margin-top: 0.12rem; }}

        /* RTL & Quotes */
        .rtl-quote {{
            direction: rtl;
            unicode-bidi: isolate;
            text-align: right;
            font-family: 'Noto Naskh Arabic', Tahoma, Arial, sans-serif;
            font-size: 1rem;
            line-height: 1.75;
            background: #F8FAFC;
            border-right: 3px solid var(--navy);
            padding: 0.5rem 0.75rem;
            border-radius: 7px;
            color: #122B3D;
        }}
        .ltr-quote {{
            font-size: 0.88rem;
            background: #F8FAFC;
            border-left: 3px solid var(--navy);
            padding: 0.45rem 0.75rem;
            border-radius: 7px;
            color: #1E293B;
        }}
        .quote-chip {{
            font-family: 'Noto Naskh Arabic', 'Inter', sans-serif;
            font-size: 0.84rem;
            background: #F1F5F9;
            padding: 0.12rem 0.4rem;
            border-radius: 5px;
            color: #334155;
        }}

        /* DPR Preview Tables */
        .tbl-wrap {{ width: 100%; overflow-x: auto; -webkit-overflow-scrolling: touch; }}
        table.dpr-tbl {{
            width: 100%;
            border-collapse: collapse;
            font-size: 0.87rem;
            background: #FFFFFF;
        }}
        table.dpr-tbl th {{
            background: var(--navy);
            color: #FFFFFF;
            text-align: left;
            padding: 0.52rem 0.65rem;
            font-weight: 600;
            white-space: nowrap;
        }}
        table.dpr-tbl td {{
            border-bottom: 1px solid #E2E8F0;
            padding: 0.5rem 0.65rem;
            vertical-align: top;
            color: #122B3D;
        }}
        table.dpr-tbl tr:nth-child(even) td {{ background: #F8FAFC; }}

        /* Disclaimer bar */
        .disclaimer-bar {{
            background: #FFFFFF;
            border: 1px solid var(--border);
            border-left: 4px solid var(--orange);
            border-radius: 9px;
            padding: 0.55rem 0.85rem;
            font-size: 0.82rem;
            color: var(--muted);
            margin-bottom: 0.9rem;
        }}

        /* Mobile responsive rules (360px+) */
        @media (max-width: 768px) {{
            .block-container {{
                padding-left: 0.7rem !important;
                padding-right: 0.7rem !important;
                padding-top: 0.75rem !important;
            }}
            .step-track {{
                grid-template-columns: repeat(3, 1fr);
                gap: 0.35rem;
            }}
            .kpi-row {{
                grid-template-columns: repeat(2, 1fr);
                gap: 0.55rem;
            }}
            .step-node {{ font-size: 0.72rem; padding: 0.42rem 0.2rem; }}
            .stButton > button, .stDownloadButton > button {{ width: 100% !important; min-height: 48px !important; }}
            div[data-testid="stHorizontalBlock"] {{ flex-wrap: wrap !important; }}
        }}
        @media (max-width: 420px) {{
            .step-track {{ grid-template-columns: repeat(2, 1fr); }}
            .kpi-val {{ font-size: 1.45rem; }}
        }}
        footer {{ visibility: hidden; }}
        </style>
        """,
        unsafe_allow_html=True,
    )
    # ------------------------------------------------------------------
    # v3 UI: DARK PROFESSIONAL THEME + AMBER ACCENT (overrides the light
    # theme above; colours only — no layout/logic change).
    # ------------------------------------------------------------------
    st.markdown(
        """
        <style>
        :root {
            --navy: #F8FAFC;
            --navy-soft: #CBD5E1;
            --orange: #F59E0B;
            --orange-hover: #D97706;
            --bg: #0F172A;
            --surface: #1E293B;
            --border: #334155;
            --text: #F8FAFC;
            --muted: #CBD5E1;
            --success: #22C55E;
            --error: #EF4444;
        }
        html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"], [data-testid="stHeader"] {
            background-color: #0F172A !important;
            color: #F8FAFC !important;
        }
        .stApp, .stApp p, .stApp li, .stApp div[data-testid="stMarkdownContainer"] {
            font-size: 15px;
        }
        .stApp [data-testid="stMarkdownContainer"], .stApp [data-testid="stMarkdownContainer"] p,
        .stApp [data-testid="stMarkdownContainer"] li, .stApp [data-testid="stText"] {
            color: #F8FAFC !important;
        }
        h1, h2, h3, h4, h5 { color: #F8FAFC !important; }
        [data-testid="stCaptionContainer"], .stCaption, .stApp small {
            color: #CBD5E1 !important; font-size: 13.5px !important; line-height: 1.5 !important;
        }

        /* Sidebar */
        section[data-testid="stSidebar"] { background-color: #111827 !important; border-right: 1px solid #334155 !important; }
        section[data-testid="stSidebar"] .stButton > button {
            background-color: #1E293B !important; color: #F8FAFC !important; border: 1px solid #334155 !important;
            font-size: 16px !important; font-weight: 600 !important; min-height: 48px !important; border-radius: 10px !important;
        }
        section[data-testid="stSidebar"] .stButton > button:hover { background-color: #334155 !important; color: #FFFFFF !important; }
        section[data-testid="stSidebar"] .stButton > button[kind="primary"],
        section[data-testid="stSidebar"] .stButton > button[kind="primary"]:hover,
        section[data-testid="stSidebar"] .stButton > button[kind="primary"]:focus {
            background-color: #F59E0B !important; border-color: #F59E0B !important; color: #111827 !important; font-weight: 700 !important;
        }
        section[data-testid="stSidebar"] input, section[data-testid="stSidebar"] select {
            background-color: #1E293B !important; color: #F8FAFC !important;
        }
        button[data-testid="stSidebarCollapseButton"], button[data-testid="stExpandSidebarButton"],
        [data-testid="stSidebarCollapsedControl"] button { color: #F59E0B !important; }

        /* Header */
        .app-header {
            background: linear-gradient(135deg, #0F172A 0%, #1E3A5F 100%) !important;
            border: 1px solid #334155 !important; border-left: 5px solid #F59E0B !important; border-radius: 14px !important;
        }
        .app-brand { color: #FFFFFF !important; font-weight: 800 !important; }
        .app-sub { color: #CBD5E1 !important; }
        .brand-short { display: none; }

        /* Buttons */
        .stButton > button, .stDownloadButton > button, [data-testid="stFormSubmitButton"] > button {
            min-height: 48px !important; border-radius: 10px !important; font-weight: 700 !important; font-size: 15px !important;
        }
        .stButton > button[kind="primary"], .stDownloadButton > button[kind="primary"] {
            background-color: #F59E0B !important; border: 1px solid #F59E0B !important; color: #111827 !important;
        }
        .stButton > button[kind="primary"]:hover, .stDownloadButton > button[kind="primary"]:hover {
            background-color: #D97706 !important; border-color: #D97706 !important; color: #111827 !important;
        }
        .stButton > button[kind="secondary"], .stDownloadButton > button[kind="secondary"], .stButton > button:not([kind]) {
            background-color: #334155 !important; border: 1px solid #475569 !important; color: #FFFFFF !important;
        }
        .stButton > button[kind="secondary"]:hover, .stDownloadButton > button[kind="secondary"]:hover {
            background-color: #475569 !important; border-color: #F59E0B !important; color: #FFFFFF !important;
        }
        .stButton > button:disabled {
            background-color: #1E293B !important; border: 1px solid #334155 !important; color: #94A3B8 !important;
        }
        /* Delete / remove buttons: red outline */
        div[class*="st-key-del_photo_"] .stButton > button[kind], div.st-key-del_all_photos .stButton > button[kind],
        div.st-key-btn_del_audio .stButton > button[kind], div.st-key-video_remove_btn .stButton > button[kind] {
            background-color: transparent !important; border: 2px solid #EF4444 !important; color: #FCA5A5 !important;
            min-height: 44px !important; font-weight: 700 !important;
        }
        div[class*="st-key-del_photo_"] .stButton > button[kind]:hover, div.st-key-del_all_photos .stButton > button[kind]:hover,
        div.st-key-btn_del_audio .stButton > button[kind]:hover, div.st-key-video_remove_btn .stButton > button[kind]:hover {
            background-color: #EF4444 !important; color: #FFFFFF !important;
        }

        /* Inputs: text, textarea, number, date, select, multiselect */
        .stTextInput input, .stTextArea textarea, .stDateInput input, .stNumberInput input, .stTimeInput input,
        [data-baseweb="input"], [data-baseweb="base-input"], [data-baseweb="textarea"],
        [data-baseweb="select"] > div, [data-baseweb="tag"] {
            background-color: #1E293B !important; color: #F8FAFC !important; border-color: #334155 !important;
        }
        .stTextInput input, .stTextArea textarea, .stDateInput input, .stNumberInput input {
            border: 1px solid #334155 !important; font-size: 15px !important;
        }
        .stTextInput input:focus, .stTextArea textarea:focus, .stDateInput input:focus, .stNumberInput input:focus {
            border-color: #F59E0B !important; box-shadow: 0 0 0 2px rgba(245, 158, 11, 0.25) !important;
        }
        input::placeholder, textarea::placeholder { color: #94A3B8 !important; opacity: 1 !important; }
        [data-baseweb="select"] span, [data-baseweb="select"] div, [data-baseweb="select"] svg { color: #F8FAFC !important; fill: #F8FAFC !important; }
        [data-baseweb="popover"] ul, [data-baseweb="popover"] li, [data-baseweb="menu"], [role="listbox"], [role="option"] {
            background-color: #1E293B !important; color: #F8FAFC !important;
        }
        [role="option"]:hover, [role="option"][aria-selected="true"] { background-color: #334155 !important; }
        [data-baseweb="calendar"], [data-baseweb="calendar"] * { background-color: #1E293B !important; color: #F8FAFC !important; }
        .stNumberInput button { background-color: #334155 !important; color: #F8FAFC !important; }

        /* Labels and help text under every field */
        [data-testid="stWidgetLabel"], [data-testid="stWidgetLabel"] p, .stApp label, .stApp label p {
            color: #F8FAFC !important; font-weight: 600 !important; font-size: 15px !important;
        }
        [data-testid="stTooltipIcon"] svg, [data-testid="stTooltipHoverTarget"] svg { stroke: #CBD5E1 !important; color: #CBD5E1 !important; }
        [data-testid="stTooltipContent"], [data-baseweb="tooltip"] div { background-color: #111827 !important; color: #F8FAFC !important; }
        .stApp [data-testid="InputInstructions"], .stApp [data-testid="stWidgetHelp"] {
            color: #CBD5E1 !important; font-size: 13px !important; line-height: 1.5 !important;
        }

        /* File uploader + camera */
        [data-testid="stFileUploaderDropzone"], [data-testid="stFileUploader"] section {
            background-color: #1E293B !important; border: 2px dashed #F59E0B !important; border-radius: 12px !important; color: #F8FAFC !important;
        }
        [data-testid="stFileUploaderDropzoneInstructions"] *, [data-testid="stFileUploaderFile"] *,
        [data-testid="stFileUploaderFileName"], [data-testid="stFileUploader"] small {
            color: #F8FAFC !important;
        }
        [class*="st-key-cap_audio_uploader"] [data-testid="stFileUploaderDropzoneInstructions"] span::after,
        [class*="st-key-cap_photo_uploader"] [data-testid="stFileUploaderDropzoneInstructions"] span::after { color: #CBD5E1 !important; white-space: normal !important; }
        [data-testid="stFileUploaderDropzoneInstructions"], [data-testid="stFileUploaderDropzoneInstructions"] > div { min-width: 0 !important; white-space: normal !important; overflow: visible !important; }
        [data-testid="stFileUploaderDropzone"] button { background-color: #334155 !important; color: #FFFFFF !important; border: 1px solid #475569 !important; }
        [data-testid="stCameraInput"], [data-testid="stCameraInput"] > div { background-color: #1E293B !important; color: #F8FAFC !important; border-radius: 12px !important; }
        [data-testid="stCameraInput"] button { background-color: #F59E0B !important; color: #111827 !important; font-weight: 700 !important; }

        /* Expander, metric, tables, dataframes, code */
        [data-testid="stExpander"], [data-testid="stExpander"] details, [data-testid="stExpander"] summary {
            background-color: #1E293B !important; border-color: #334155 !important; color: #F8FAFC !important; border-radius: 12px !important;
        }
        [data-testid="stExpander"] summary:hover { color: #F59E0B !important; }
        [data-testid="stMetric"] { background-color: #1E293B !important; border: 1px solid #334155 !important; border-radius: 14px !important; padding: 12px !important; }
        [data-testid="stMetricLabel"], [data-testid="stMetricLabel"] * { color: #CBD5E1 !important; }
        [data-testid="stMetricValue"] { color: #F8FAFC !important; }
        [data-testid="stTable"] table, [data-testid="stTable"] th, [data-testid="stTable"] td {
            background-color: #1E293B !important; color: #F8FAFC !important; border-color: #334155 !important;
        }
        [data-testid="stDataFrame"], [data-testid="stDataEditor"] { border: 1px solid #334155 !important; border-radius: 10px !important; }
        .stCode, .stCode pre, [data-testid="stCode"] pre { background-color: #111827 !important; color: #F8FAFC !important; }
        [data-testid="stJson"] { background-color: #111827 !important; }

        /* Alerts: dark and readable */
        [data-testid="stAlert"], [data-testid="stAlertContainer"] { border-radius: 10px !important; }
        [data-testid="stAlertContainer"] * { color: #F8FAFC !important; }
        [data-testid="stAlertContentInfo"], div[data-baseweb="notification"][kind="info"] { background-color: transparent !important; }
        [data-testid="stAlertContentSuccess"] { background-color: #14532D !important; }
        [data-testid="stAlertContentWarning"] { background-color: #78350F !important; }
        [data-testid="stAlertContentError"] { background-color: #7F1D1D !important; }

        /* Radio / checkbox / toggle / slider */
        [data-testid="stRadio"] label, [data-testid="stCheckbox"] label, [data-testid="stToggle"] label,
        [data-testid="stRadio"] p, [data-testid="stCheckbox"] p { color: #F8FAFC !important; }
        input[type="checkbox"], input[type="radio"] { accent-color: #F59E0B !important; }
        [data-baseweb="checkbox"] > div:first-child { border-color: #F59E0B !important; }
        [data-testid="stSlider"] [role="slider"] { background-color: #F59E0B !important; border-color: #F59E0B !important; }

        /* Cards, KPI, flags, quotes, DPR preview tables */
        .card {
            background: #1E293B !important; border: 1px solid #334155 !important; border-radius: 14px !important;
            padding: 16px !important; box-shadow: 0 4px 14px rgba(0, 0, 0, 0.25) !important; color: #F8FAFC !important;
        }
        .card p { color: #CBD5E1 !important; }
        .card-title { color: #F8FAFC !important; font-size: 1.08rem !important; font-weight: 800 !important; }
        .kpi-box { background: #1E293B !important; border: 1px solid #334155 !important; border-top: 4px solid #F59E0B !important; border-radius: 14px !important; }
        .kpi-box.green { border-top-color: #22C55E !important; }
        .kpi-box.red { border-top-color: #EF4444 !important; }
        .kpi-lbl, .kpi-sub { color: #CBD5E1 !important; }
        .kpi-val { color: #F8FAFC !important; }
        .flag-box { color: #F8FAFC !important; }
        .flag-error { background: #3F1D1D !important; border-left-color: #EF4444 !important; }
        .flag-warning { background: #3D2A0B !important; border-left-color: #F59E0B !important; }
        .flag-info { background: #12304D !important; border-left-color: #38BDF8 !important; }
        .rtl-quote, .ltr-quote { background: #111827 !important; color: #F8FAFC !important; border-color: #F59E0B !important; }
        .quote-chip { background: #334155 !important; color: #F8FAFC !important; }
        table.dpr-tbl { background: #1E293B !important; }
        table.dpr-tbl th { background: #111827 !important; color: #F59E0B !important; }
        table.dpr-tbl td { color: #F8FAFC !important; border-bottom-color: #334155 !important; }
        table.dpr-tbl tr:nth-child(even) td { background: #172033 !important; }
        .disclaimer-bar { background: #1E293B !important; border: 1px solid #334155 !important; border-left: 4px solid #F59E0B !important; color: #CBD5E1 !important; }
        .field-err { color: #FCA5A5 !important; }

        /* Workflow step strip styled as tabs */
        .step-track {
            display: flex !important; gap: 8px !important; overflow-x: auto !important; -webkit-overflow-scrolling: touch;
            padding-bottom: 4px; margin: 0.4rem 0 1.1rem 0 !important; scrollbar-width: thin;
        }
        .step-node {
            flex: 1 0 auto !important; white-space: nowrap !important; font-size: 17px !important; font-weight: 700 !important;
            padding: 12px 20px !important; min-height: 52px !important; display: flex !important; align-items: center !important;
            justify-content: center !important; background: #1E293B !important; color: #CBD5E1 !important;
            border: 1px solid #334155 !important; border-radius: 10px 10px 0 0 !important;
        }
        .step-node.done { background: #1E293B !important; color: #86EFAC !important; border-color: #22C55E !important; }
        .step-node.active { background: #F59E0B !important; color: #111827 !important; border-color: #F59E0B !important; }

        /* st.tabs */
        .stTabs [data-baseweb="tab-list"] {
            gap: 8px !important; overflow-x: auto !important; flex-wrap: nowrap !important; -webkit-overflow-scrolling: touch;
            background: transparent !important; border-bottom: 2px solid #334155 !important;
        }
        .stTabs [data-baseweb="tab"] {
            font-size: 17px !important; font-weight: 700 !important; padding: 12px 20px !important; min-height: 52px !important;
            color: #CBD5E1 !important; background: #1E293B !important; border-radius: 10px 10px 0 0 !important; white-space: nowrap !important;
        }
        .stTabs [data-baseweb="tab"] p { font-size: 17px !important; font-weight: 700 !important; color: inherit !important; }
        .stTabs [data-baseweb="tab"]:hover { color: #FFFFFF !important; background: #334155 !important; }
        .stTabs [aria-selected="true"] { background: #F59E0B !important; color: #111827 !important; }
        .stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] { background: transparent !important; }
        .stTabs [data-baseweb="tab-panel"] { background: #0F172A !important; padding-top: 16px !important; }

        /* Mobile (390px) */
        @media (max-width: 768px) {
            .step-node, .stTabs [data-baseweb="tab"], .stTabs [data-baseweb="tab"] p { font-size: 16px !important; }
            .stButton > button, .stDownloadButton > button { min-height: 48px !important; }
            .stApp, .stApp p, .stApp li { font-size: 15px !important; }
            .brand-full { display: none; }
            .brand-short { display: inline; }
            .app-brand { font-size: 1.15rem !important; }
            [data-testid="stAppViewContainer"] { overflow-x: hidden !important; }
            .step-track { display: flex !important; }
        }
        @media (max-width: 420px) {
            .step-track { display: flex !important; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


inject_css()


# ==============================================================================
# 3. PYDANTIC SCHEMAS (Strict Non-Negative Validation, API Reliability)
# ==============================================================================
class ActivityItem(BaseModel):
    id: Optional[str] = None
    activity: Optional[str] = None
    location: Optional[str] = None
    quantity: Optional[float] = Field(default=None, ge=0)
    planned_quantity: Optional[float] = Field(default=None, ge=0)
    unit: Optional[str] = None
    status: Optional[str] = "Needs Confirmation"
    remarks: Optional[str] = None
    evidence_quote: Optional[str] = None
    provenance: str = "Source Transcript"


class ManpowerItem(BaseModel):
    trade: Optional[str] = None
    headcount: Optional[int] = Field(default=None, ge=0)
    shift: Optional[str] = None
    evidence_quote: Optional[str] = None
    provenance: str = "Source Transcript"


class EquipmentItem(BaseModel):
    type: Optional[str] = None
    count: Optional[int] = Field(default=None, ge=0)
    hours: Optional[str] = None
    status: Optional[str] = None
    evidence_quote: Optional[str] = None
    provenance: str = "Source Transcript"


class MaterialItem(BaseModel):
    material: Optional[str] = None
    quantity: Optional[float] = Field(default=None, ge=0)
    unit: Optional[str] = None
    evidence_quote: Optional[str] = None
    provenance: str = "Source Transcript"


class DelayItem(BaseModel):
    activity: Optional[str] = None
    duration: Optional[str] = None
    cause: Optional[str] = None
    action: Optional[str] = None
    follow_up: Optional[str] = None
    evidence_quote: Optional[str] = None
    provenance: str = "Source Transcript"


class IssueItem(BaseModel):
    observation: Optional[str] = None
    location: Optional[str] = None
    duration: Optional[str] = None
    action: Optional[str] = None
    follow_up: Optional[str] = None
    responsible: Optional[str] = None
    evidence_quote: Optional[str] = None
    provenance: str = "Source Transcript"


class NextStepItem(BaseModel):
    planned_activity: Optional[str] = None
    dependency: Optional[str] = None
    evidence_quote: Optional[str] = None
    provenance: str = "Source Transcript"


class ConflictItem(BaseModel):
    field: Optional[str] = None
    description: Optional[str] = None
    values: List[str] = Field(default_factory=list)
    evidence_quote: Optional[str] = None


class DPRDraftSchema(BaseModel):
    activities: List[ActivityItem] = Field(default_factory=list)
    manpower: List[ManpowerItem] = Field(default_factory=list)
    equipment: List[EquipmentItem] = Field(default_factory=list)
    materials: List[MaterialItem] = Field(default_factory=list)
    delays: List[DelayItem] = Field(default_factory=list)
    issues: List[IssueItem] = Field(default_factory=list)
    next_steps: List[NextStepItem] = Field(default_factory=list)
    missing_fields: List[str] = Field(default_factory=list)
    conflicts: List[ConflictItem] = Field(default_factory=list)
    detected_language: Optional[str] = "Unknown"
    confidence: Optional[str] = None


# ==============================================================================
# 4. HISTORY PERSISTENCE (F01) & SESSION STATE INITIALIZATION
# ==============================================================================
def make_report_no(report_date: dt.date, seq: int = 1) -> str:
    return f"DPR-{report_date.strftime('%Y-%m-%d')}-{seq:03d}"


def empty_dpr_data() -> Dict[str, Any]:
    return {
        "activities": [],
        "manpower": [],
        "equipment": [],
        "materials": [],
        "delays": [],
        "issues": [],
        "next_steps": [],
        "llm_conflicts": [],
        "llm_missing_fields": [],
    }


def load_history_from_disk() -> List[Dict[str, Any]]:
    """F01: Load report history from runtime temp cache safely (no extra repo files)."""
    try:
        if HISTORY_CACHE_PATH.is_file():
            raw = json.loads(HISTORY_CACHE_PATH.read_text(encoding="utf-8"))
            if isinstance(raw, list):
                return raw
    except Exception:
        pass  # Corrupt/missing cache file -> start with empty history (non-fatal).
    return []


def save_history_to_disk(records: List[Dict[str, Any]]) -> None:
    """F01: Persist report snapshots (metadata + JSON draft, NO raw audio/secrets)."""
    try:
        HISTORY_CACHE_PATH.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
    except Exception as exc:
        st.warning(f"Report history could not be cached on the server ({exc}). Use JSON export to keep a copy.")


def init_session_state() -> None:
    today = dt.date.today()
    defaults: Dict[str, Any] = {
        # Single source of truth for navigation (B04)
        "current_screen": "Project Details",
        "show_header_errors": False,
        # Project header
        "project_meta": {
            "project_name": "",
            "site_location": "",
            "report_date": today,
            "report_no": make_report_no(today, 1),
            "prepared_by": "",
            "reviewed_by": "",
            "weather": "",
        },
        # Language & Free-tier models
        "selected_language": "Auto-Detect",
        "detected_language": "Not detected",
        "transcript_confidence": None,
        "whisper_model": DEFAULT_WHISPER_MODEL,
        "llm_model": DEFAULT_LLM_MODEL,
        "available_whisper_models": list(FREE_WHISPER_MODELS),
        "available_llm_models": list(FREE_LLM_MODELS),
        "groq_api_key_input": "",
        # Audio & transcript
        "audio_bytes": None,
        "audio_filename": "",
        "audio_source": "",
        "transcript": "",
        "transcript_source": "",
        "video_bytes": None,
        "video_filename": "",
        "video_transcript": "",
        "video_frames": [],
        "video_frame_error": "",
        "typed_site_notes": "",
        "combined_source_text": "",
        "mic_reset_counter": 0,
        "photo_reset_counter": 0,   # resets photo uploader / camera after a removal
        "video_reset_counter": 0,   # resets video uploader after a removal
        "flash_msg": "",            # one-time success message shown after a removal
        "original_transcript": "",
        "corrected_transcript": "",
        "normalized_transcript": "",
        # Controlled provenance source mode: "" | "live_ai" | "fallback" | "demo"
        "data_origin": "",
        "model_used_last": "",
        "last_api_error": None,
        "is_processing": False,
        # Structured DPR data & stable ID counter
        "activity_seq": 1,
        "dpr_data": empty_dpr_data(),
        "photos": [],  # {id, filename, bytes, ext, caption, activity_id, capture_date, is_demo}
        "validation_flags": [],
        "clarification_round": 0,
        "clarification_history": [],
        # Approval & immutable content hash (B01 CRITICAL FIX)
        "approval_status": "Draft",
        "approval_timestamp": "",
        "approved_fingerprint": "",
        "revision_no": 1,
        "reviewer_comments": "",
        "confirm_eng_ack": False,
        "approval_reset_notice": "",
        "just_approved": False,
        # F01 Report History & F07 Diagnostic log
        "report_history": load_history_from_disk(),
        "diagnostic_log": [],
        "pdf_last_error": None,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


init_session_state()


# ==============================================================================
# 5. CORE HELPERS: B01 APPROVAL LOCK, B02 HEADER CHECK, B06 NORMALIZATION, F07 LOG
# ==============================================================================
def log_event(stage: str, category: str, detail: str, model: str = "", request_id: str = "") -> None:
    """F07: Log diagnostic metadata only — NEVER logs API keys, raw audio, or confidential data."""
    entry = {
        "timestamp": dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "stage": stage,
        "category": category,
        "model": model,
        "request_id": request_id,
        "detail": str(detail)[:220],
    }
    logs = st.session_state.get("diagnostic_log", [])
    logs.insert(0, entry)
    st.session_state["diagnostic_log"] = logs[:40]


def get_groq_api_key() -> str:
    """Read key from Streamlit secrets, env var, or Settings session input (never hardcoded)."""
    ui_key = (st.session_state.get("groq_api_key_input") or "").strip()
    if ui_key:
        return ui_key
    try:
        sec_key = st.secrets.get("GROQ_API_KEY", "")
        if sec_key:
            return str(sec_key).strip()
    except Exception:
        pass  # No secrets.toml present (normal locally) -> fall back to env var below.
    return (os.getenv("GROQ_API_KEY") or "").strip()


def next_activity_id() -> str:
    """Generate stable, never-reused activity ID (B07 fix)."""
    seq = int(st.session_state.get("activity_seq", 1))
    st.session_state["activity_seq"] = seq + 1
    return f"ACT-{seq:03d}"


def ensure_activity_ids(activities: List[Dict[str, Any]]) -> None:
    """Ensure every activity row owns a unique stable ID (ACT-xxx)."""
    seen = set()
    for a in activities:
        aid = str(a.get("id") or "").strip()
        if not aid or aid in seen:
            aid = next_activity_id()
            a["id"] = aid
        seen.add(aid)


def compute_dpr_fingerprint() -> str:
    """
    B01 CRITICAL FIX:
    Compute deterministic SHA-256 fingerprint of EVERY field affecting the DPR.
    Any edit to metadata, transcript, tables, photo links/captions/dates, or
    reviewer notes changes this hash and immediately invalidates approval.
    """
    meta = st.session_state.get("project_meta", {})
    norm_meta = {
        "project_name": str(meta.get("project_name") or "").strip(),
        "site_location": str(meta.get("site_location") or "").strip(),
        "report_date": str(meta.get("report_date") or ""),
        "report_no": str(meta.get("report_no") or "").strip(),
        "prepared_by": str(meta.get("prepared_by") or "").strip(),
        "reviewed_by": str(meta.get("reviewed_by") or "").strip(),
        "weather": str(meta.get("weather") or "").strip(),
    }
    norm_photos = [
        {
            "id": p.get("id", ""),
            "filename": p.get("filename", ""),
            "activity_id": p.get("activity_id", UNASSIGNED_ID),
            "caption": str(p.get("caption") or "").strip(),
            "ai_description": str(p.get("ai_description") or "").strip(),
            "capture_date": str(p.get("capture_date") or "").strip(),
            "size": len(p.get("bytes") or b""),
        }
        for p in st.session_state.get("photos", [])
    ]
    payload = {
        "meta": norm_meta,
        "original_transcript": str(st.session_state.get("original_transcript") or "").strip(),
        "corrected_transcript": str(st.session_state.get("corrected_transcript") or "").strip(),
        "video_transcript": str(st.session_state.get("video_transcript") or "").strip(),
        "typed_site_notes": str(st.session_state.get("typed_site_notes") or "").strip(),
        "dpr_data": st.session_state.get("dpr_data", {}),
        "photos": norm_photos,
        "reviewer_comments": str(st.session_state.get("reviewer_comments") or "").strip(),
    }
    serialized = json.dumps(payload, sort_keys=True, ensure_ascii=False, default=str)
    return hashlib.sha256(serialized.encode("utf-8")).hexdigest()


def is_currently_approved() -> bool:
    """Return True ONLY if status is Approved AND content matches the approved hash."""
    if st.session_state.get("approval_status") != "Approved":
        return False
    saved_fp = st.session_state.get("approved_fingerprint", "")
    if not saved_fp:
        return False
    return compute_dpr_fingerprint() == saved_fp


def invalidate_approval_if_changed(reason: str = "Report content changed after approval.") -> bool:
    """
    B01 CRITICAL FIX:
    If the DPR was previously Approved and ANY field changed, immediately revert
    to Draft, clear approval timestamp & confirmation checkbox, increment revision,
    and re-validate. Returns True if invalidation occurred.
    """
    if st.session_state.get("approval_status") == "Approved":
        current_fp = compute_dpr_fingerprint()
        if current_fp != st.session_state.get("approved_fingerprint", ""):
            st.session_state["approval_status"] = "Draft"
            st.session_state["approval_timestamp"] = ""
            st.session_state["approved_fingerprint"] = ""
            st.session_state["confirm_eng_ack"] = False
            st.session_state["revision_no"] = int(st.session_state.get("revision_no", 1)) + 1
            st.session_state["approval_reset_notice"] = (
                f"Approval reset to Draft (Rev {st.session_state['revision_no']}): {reason} "
                "Please re-review and re-approve before exporting the final PDF."
            )
            st.session_state["validation_flags"] = validate_report(
                st.session_state["project_meta"],
                st.session_state["dpr_data"],
                st.session_state["photos"],
            )
            return True
    return False


def validate_header_fields(meta: Dict[str, Any]) -> Dict[str, str]:
    """
    B02 HIGH FIX:
    Strictly validate required Project Details fields (trimmed whitespace, valid date).
    Returns dict mapping field_key -> specific error message.
    """
    errors: Dict[str, str] = {}
    if not str(meta.get("project_name") or "").strip():
        errors["project_name"] = "Project Name is required (cannot be blank)."
    if not str(meta.get("site_location") or "").strip():
        errors["site_location"] = "Site / Location is required (cannot be blank)."
    rdate = meta.get("report_date")
    if not isinstance(rdate, (dt.date, dt.datetime)):
        errors["report_date"] = "Please select a valid Report Date."
    if not str(meta.get("prepared_by") or "").strip():
        errors["prepared_by"] = "Prepared By (engineer name) is required."
    return errors


def navigate_to(screen: str) -> None:
    """Single centralized navigation setter (B04 fix)."""
    if screen in ALL_VIEWS:
        st.session_state["current_screen"] = screen


def is_rtl_text(text: str) -> bool:
    if not text:
        return False
    arabic_chars = len(re.findall(r"[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF]", text))
    return arabic_chars >= 2


def safe_esc(value: Any, fallback: str = MISSING_LABEL) -> str:
    if value is None:
        return fallback
    s = str(value).strip()
    if not s or s.lower() in {"none", "nan", "null"}:
        return fallback
    return html.escape(s)


def render_quote_html(quote: Optional[str]) -> str:
    if not quote or not str(quote).strip():
        return '<span style="color:#CBD5E1;">—</span>'
    q = html.escape(str(quote).strip())
    if is_rtl_text(quote):
        return f'<div dir="rtl" class="quote-chip" style="text-align:right;">“{q}”</div>'
    return f'<span class="quote-chip">“{q}”</span>'


def status_badge_html(status: str) -> str:
    if status == "Approved":
        return '<span class="badge b-approved">Approved</span>'
    if status == "Needs Clarification":
        return '<span class="badge b-clarify">Needs Clarification</span>'
    return '<span class="badge b-draft">Draft</span>'


def origin_badge_html(origin: str) -> str:
    if origin == "live_ai":
        m = html.escape(st.session_state.get("model_used_last") or "Groq Free AI")
        return f'<span class="badge b-live">Live AI • {m}</span>'
    if origin == "fallback":
        return '<span class="badge b-fallback">Rule-Based Fallback</span>'
    if origin == "demo":
        return '<span class="badge b-demo">Preloaded Demo Data</span>'
    return '<span class="badge b-draft">Not Extracted Yet</span>'


# ===== B06 FIX: CLEAN ENGLISH DISPLAY NORMALIZATION (KEEPING ORIGINAL QUOTES!) =====
def normalize_unit_display(unit_raw: Optional[str]) -> Optional[str]:
    """Normalize construction unit strings to clean English/SI notation; never invent a missing unit."""
    if not unit_raw or not str(unit_raw).strip():
        return None
    u = str(unit_raw).strip().lower()
    mapping = {
        "cubic meter": "m³", "cubic meters": "m³", "cubic metre": "m³", "cubic metres": "m³",
        "cum": "m³", "m3": "m³", "m³": "m³",
        "cft": "cft", "cubic feet": "cft", "cubic foot": "cft",
        "sqft": "sqft", "sq ft": "sqft", "square feet": "sqft", "square foot": "sqft",
        "sqm": "m²", "sq m": "m²", "m2": "m²", "m²": "m²", "square meter": "m²", "square meters": "m²",
        "bag": "bags", "bags": "bags",
        "ton": "ton", "tons": "ton", "tonne": "ton", "tonnes": "ton",
        "kg": "kg", "kgs": "kg",
        "liter": "L", "liters": "L", "litre": "L", "litres": "L",
        "rft": "rft", "meter": "m", "meters": "m", "nos": "nos", "no": "nos",
    }
    return mapping.get(u, str(unit_raw).strip())


def normalize_duration_en(dur_raw: Optional[str]) -> Optional[str]:
    """
    B06 FIX: Convert Roman Urdu / Urdu durations to clear English display values
    while leaving original evidence_quote untouched.
      Examples:
        '2 ghanta'   -> '2 hours'
        '2 ghantay'  -> '2 hours'
        '1 ghanta'   -> '1 hour'
        'دو گھنٹے'   -> '2 hours'
        '30 min'     -> '30 minutes'
        '1.5 hr'     -> '1.5 hours'
    """
    if not dur_raw or not str(dur_raw).strip():
        return None
    s = str(dur_raw).strip()
    # Replace Urdu/Roman Urdu number words for duration parsing
    tmp = s
    for word, digit in NUMBER_WORDS.items():
        if is_rtl_text(word):
            tmp = tmp.replace(word, digit)
        else:
            tmp = re.sub(rf"\b{re.escape(word)}\b", digit, tmp, flags=re.IGNORECASE)

    # Hours patterns
    m_hr = re.search(r"(\d+(?:\.\d+)?)\s*(?:ghanta|ghante|ghantay|ghanton|hr|hrs|hour|hours|گھنٹے|گھنٹہ|گھنٹوں)\b", tmp, re.IGNORECASE)
    if m_hr:
        val_str = m_hr.group(1)
        val_num = float(val_str)
        val_disp = str(int(val_num)) if val_num.is_integer() else val_str
        return f"{val_disp} {'hour' if val_num == 1 else 'hours'}"

    # Minutes patterns
    m_min = re.search(r"(\d+(?:\.\d+)?)\s*(?:min|mins|minute|minutes|منٹ)\b", tmp, re.IGNORECASE)
    if m_min:
        val_str = m_min.group(1)
        val_num = float(val_str)
        val_disp = str(int(val_num)) if val_num.is_integer() else val_str
        return f"{val_disp} {'minute' if val_num == 1 else 'minutes'}"

    # Days patterns
    m_day = re.search(r"(\d+(?:\.\d+)?)\s*(?:din|day|days|دن)\b", tmp, re.IGNORECASE)
    if m_day:
        val_str = m_day.group(1)
        val_num = float(val_str)
        val_disp = str(int(val_num)) if val_num.is_integer() else val_str
        return f"{val_disp} {'day' if val_num == 1 else 'days'}"

    return s


def normalize_extracted_display_values(data: Dict[str, Any]) -> Dict[str, Any]:
    """Apply B06 English display normalization to all extracted rows (never mutates evidence_quote!)."""
    ensure_activity_ids(data.get("activities", []))
    for a in data.get("activities", []):
        if a.get("unit"):
            a["unit"] = normalize_unit_display(a["unit"])
    for mt in data.get("materials", []):
        if mt.get("unit"):
            mt["unit"] = normalize_unit_display(mt["unit"])
    for dl in data.get("delays", []):
        if dl.get("duration"):
            dl["duration"] = normalize_duration_en(dl["duration"])
        # Normalize common Roman Urdu delay causes
        c = str(dl.get("cause") or "").strip().lower()
        if c in {"barish", "baarish", "بارش"}:
            dl["cause"] = "Rain"
        elif c in {"bijli", "light", "بجلی"}:
            dl["cause"] = "Electricity / power failure"
    for is_ in data.get("issues", []):
        if is_.get("duration"):
            is_["duration"] = normalize_duration_en(is_["duration"])
    return data


def normalize_transcript_helper(raw_text: str) -> str:
    """Create a helper copy with number words & glossary terms annotated; keeps original verbatim."""
    if not raw_text:
        return ""
    tokens = raw_text.strip().split()
    out_tokens = []
    for tok in tokens:
        clean = tok.strip(",.;:،۔!?\"'()").lower()
        if clean in NUMBER_WORDS:
            out_tokens.append(tok.replace(tok.strip(",.;:،۔!?\"'()"), NUMBER_WORDS[clean]))
        else:
            out_tokens.append(tok)
    norm = " ".join(out_tokens)
    hits = []
    low = norm.lower()
    for term, canonical in CONSTRUCTION_GLOSSARY.items():
        if term in low and f"{term}->{canonical}" not in hits:
            hits.append(f"{term}->{canonical}")
    return f"{norm}\n[Glossary: {', '.join(hits[:18])}]" if hits else norm


# ==============================================================================
# 6. GROQ API RELIABILITY LAYER (Backoff, Jitter, Retry-After, Fallback)
# ==============================================================================
def _get_status_code(exc: Exception) -> Optional[int]:
    code = getattr(exc, "status_code", None)
    if isinstance(code, int):
        return code
    m = re.search(r"\b(400|401|403|404|413|429|500|502|503|504)\b", str(exc))
    return int(m.group(1)) if m else None


def _get_retry_after(exc: Exception) -> Optional[float]:
    resp = getattr(exc, "response", None)
    headers = getattr(resp, "headers", None) if resp is not None else None
    if headers:
        val = headers.get("retry-after") or headers.get("Retry-After")
        if val:
            try:
                return max(0.5, min(8.0, float(val)))
            except Exception:
                return None
    return None


def _get_request_id(exc: Exception) -> str:
    resp = getattr(exc, "response", None)
    headers = getattr(resp, "headers", None) if resp is not None else None
    if headers:
        return str(headers.get("x-request-id") or headers.get("x-groq-request-id") or "")
    return ""


def fetch_available_groq_models(api_key: str) -> Tuple[List[str], List[str], Optional[str]]:
    """Query Groq's free `models.list()` endpoint to discover active STT & LLM models for the key."""
    if not GROQ_SDK_AVAILABLE:
        return list(FREE_WHISPER_MODELS), list(FREE_LLM_MODELS), "Groq SDK not installed."
    if not api_key:
        return list(FREE_WHISPER_MODELS), list(FREE_LLM_MODELS), "Add a free Groq API key first."
    try:
        client = Groq(api_key=api_key, timeout=20.0)
        resp = client.models.list()
        ids = sorted({m.id for m in getattr(resp, "data", []) if getattr(m, "id", None)})
        stt = [m for m in ids if "whisper" in m.lower() and "distil" not in m.lower()]
        skip_kw = ("whisper", "tts", "guard", "safeguard", "embed", "rerank", "moderation", "playai", "orpheus")
        llm = [m for m in ids if not any(k in m.lower() for k in skip_kw)]
        # Only the configured models are offered; other IDs on the key are ignored.
        stt_sorted = [m for m in FREE_WHISPER_MODELS if m in stt]
        llm_sorted = [m for m in FREE_LLM_MODELS if m in llm]
        log_event("settings", "models_list_ok", f"Found {len(stt_sorted)} STT, {len(llm_sorted)} LLM models.")
        return stt_sorted or list(FREE_WHISPER_MODELS), llm_sorted or list(FREE_LLM_MODELS), None
    except Exception as exc:
        code = _get_status_code(exc)
        log_event("settings", f"models_list_err_{code or 'unknown'}", "Failed to fetch model list.", request_id=_get_request_id(exc))
        if code in (401, 403):
            return list(FREE_WHISPER_MODELS), list(FREE_LLM_MODELS), "AI service unavailable: invalid key or permission denied."
        return list(FREE_WHISPER_MODELS), list(FREE_LLM_MODELS), "Could not fetch model list right now. Using defaults."


def transcribe_audio(
    audio_bytes: bytes,
    filename: str,
    language_label: str,
    api_key: str,
    whisper_model: str = TRANSLATION_WHISPER_MODEL,
    allowed_exts: Optional[List[str]] = None,
    min_bytes: int = MIN_VOICE_BYTES,
) -> Dict[str, Any]:
    """
    E01: Translate actual uploaded/recorded speech to ENGLISH with Groq Whisper.

    Uses client.audio.translations.create(), which auto-detects any spoken
    language (Urdu, Sindhi, Punjabi, Pashto, mixed) and always returns English.
    `language_label` is kept for logging/UI only — the translations API does
    NOT accept a `language` parameter, so it is never sent. Never substitutes
    demo text. Voice and video both go through this single function.
    """
    if not api_key:
        return {"ok": False, "error": "GROQ API Key missing - translation cannot run. Add GROQ_API_KEY in Streamlit secrets or Settings.", "retryable": False}
    if not GROQ_SDK_AVAILABLE:
        return {"ok": False, "error": "Groq SDK is not installed. Install groq from requirements.txt.", "retryable": False}
    if not isinstance(audio_bytes, (bytes, bytearray)) or len(audio_bytes) < min_bytes:
        return {"ok": False, "error": MIN_VOICE_MSG if min_bytes == MIN_VOICE_BYTES else "Audio is too short or empty.", "retryable": False}
    if len(audio_bytes) > MAX_AUDIO_BYTES:
        return {"ok": False, "error": f"Audio exceeds {MAX_AUDIO_MB} MB limit.", "retryable": False}

    ext = Path(filename or "recording.webm").suffix.lower().lstrip(".")
    permitted = allowed_exts or ALLOWED_AUDIO_EXTS
    if ext not in permitted:
        return {"ok": False, "error": f"Unsupported audio format '.{ext}'. Allowed: {', '.join(permitted).upper()}.", "retryable": False}

    # Translation is only supported by whisper-large-v3 on Groq (turbo cannot translate).
    model_id = TRANSLATION_WHISPER_MODEL
    if whisper_model and whisper_model != TRANSLATION_WHISPER_MODEL:
        log_event("translate", "model_override", f"'{whisper_model}' cannot translate; using {TRANSLATION_WHISPER_MODEL}.")
    last_error = None
    try:
        client = Groq(api_key=api_key, timeout=max(API_TIMEOUT_SEC, 90.0))
    except Exception as exc:
        return {"ok": False, "error": f"Could not initialize Groq client: {exc}", "retryable": False}

    for attempt in range(MAX_TRANSIENT_RETRIES + 1):
        try:
            audio_buffer = io.BytesIO(bytes(audio_bytes))
            audio_buffer.name = filename or f"recording.{ext}"
            kwargs = {
                "model": model_id,
                "file": audio_buffer,
                "response_format": "verbose_json",
                "temperature": 0.0,
            }
            # NOTE: no kwargs["language"] here — translations API rejects it.
            kwargs["prompt"] = WHISPER_DOMAIN_PROMPT
            result = client.audio.translations.create(**kwargs)
            english = getattr(result, "text", None)
            segments = getattr(result, "segments", None)
            detected = getattr(result, "language", None)
            if isinstance(result, dict):
                english = english or result.get("text")
                segments = segments or result.get("segments")
                detected = detected or result.get("language")
            if not english or not str(english).strip():
                raise ValueError("Groq returned an empty translation. The recording may be silent — please record again.")
            confidence = None
            if segments:
                vals = [getattr(x, "avg_logprob", None) if not isinstance(x, dict) else x.get("avg_logprob") for x in segments]
                vals = [v for v in vals if isinstance(v, (int, float))]
                if vals:
                    confidence = f"{max(0, min(100, math.exp(sum(vals)/len(vals))*100)):.0f}%"
            spoken = str(detected).strip() if detected else "Auto-detected"
            log_event("translate", "success", f"Translated {len(str(english))} characters to English.", model=model_id)
            return {
                "ok": True,
                "text": str(english).strip(),
                "language": f"{spoken} → English (Auto Translation)",
                "confidence": confidence,
                "model_used": model_id,
                "error": None,
            }
        except Exception as exc:
            last_error = str(exc)
            code = _get_status_code(exc)
            if code in (400, 401, 403, 404, 413) or isinstance(exc, ValueError):
                break
            if code == 429 or (code and code >= 500) or "timeout" in last_error.lower() or "connection" in last_error.lower():
                if attempt < MAX_TRANSIENT_RETRIES:
                    time.sleep(_get_retry_after(exc) or min(5.0, 1.5 ** attempt + random.uniform(.1, .5)))
                    continue
            break
    log_event("translate", "model_failed", f"{model_id}: {(last_error or '')[:180]}", model=model_id)
    return {"ok": False, "error": f"English translation failed: {last_error or 'Unknown Groq error'}", "retryable": True}


def _clean_json_text(raw: str) -> str:
    s = (raw or "").strip()
    s = re.sub(r"<think>.*?</think>", "", s, flags=re.DOTALL | re.IGNORECASE).strip()
    if s.startswith("```"):
        s = re.sub(r"^```(?:json)?\s*", "", s, flags=re.IGNORECASE)
        s = re.sub(r"\s*```$", "", s)
    fb, lb = s.find("{"), s.rfind("}")
    if fb != -1 and lb > fb:
        s = s[fb : lb + 1]
    return s.strip()


def _safe_nonneg_float(val: Any) -> Optional[float]:
    if val is None or str(val).strip().lower() in {"", "null", "none", "nan"}:
        return None
    try:
        num = float(str(val).replace(",", "").strip())
        return num if num >= 0 else None
    except Exception:
        return None


def _safe_nonneg_int(val: Any) -> Optional[int]:
    f = _safe_nonneg_float(val)
    return int(round(f)) if f is not None else None


def provenance_for_evidence_quote(quote: Optional[str], source_text: str) -> str:
    """Infer a provenance label from the tagged evidence segment containing a verbatim quote."""
    q = (quote or "").strip()
    if not q:
        return "Unconfirmed"
    pos = source_text.find(q)
    if pos < 0:
        return "Unconfirmed"
    prefix = source_text[:pos]
    markers = [(prefix.rfind("[Voice]"), "[Voice]"), (prefix.rfind("[Video]"), "[Video]"),
               (prefix.rfind("[Photo"), "[Photo]"), (prefix.rfind("[Typed]"), "[Typed]")]
    marker_pos, label = max(markers, key=lambda item: item[0])
    return label if marker_pos >= 0 else "Source Transcript"


def extract_with_groq(
    transcript: str,
    language_label: str,
    api_key: str,
    llm_model: str = DEFAULT_LLM_MODEL,
) -> Dict[str, Any]:
    """
    Stage 2: Strict JSON extraction via Groq Free-Tier open-weight models.
    Enforces non-negative numbers, explicit units, conflict preservation,
    English normalization (B06) while keeping verbatim source quotes, and
    bounded retry + free-tier model rotation.
    """
    if not GROQ_SDK_AVAILABLE:
        return {"ok": False, "error": "Groq SDK not installed. Use Rule-Based Fallback.", "retryable": False}
    if not api_key:
        log_event("extract", "missing_key", "No API key configured.", model=llm_model)
        return {"ok": False, "error": "AI service unavailable. Your draft is saved.", "retryable": False}
    if not transcript or not transcript.strip():
        return {"ok": False, "error": "Transcript is empty. Capture voice or type an update first.", "retryable": False}

    normalized_ref = normalize_transcript_helper(transcript)
    system_prompt = (
        "You are the AI Construction Site Reporting Assistant, a strict construction Daily Progress Report extraction engine. "
        "Input may be in any language. Always generate DPR ONLY in professional English. Never output Urdu/Hindi script. "
        "(Input may also be already translated English.) "
        "The input is a COMBINED source context: Voice English Text + Video English Text + Photo English Descriptions + Typed Notes, "
        "each segment tagged [Voice], [Video], [Photo] or [Typed]. Every extracted fact MUST carry its source tag in the `source` field. "
        "NEVER invent quantities, manpower, dates, or causes. If a value is missing use null (it will be shown as 'Not Reported / Needs Confirmation'). "
        "Photo descriptions describe only what is visible: do NOT convert visible-but-uncounted items into quantities. Interpret Urdu, Sindhi, Punjabi, Pashto, Roman Urdu and mixed Urdu-English into professional English. Each fact must retain its source tag [Voice], [Video], [Photo], or [Typed] in remarks/provenance where possible. "
        "Extract ONLY facts explicitly stated in the tagged source context. Interpret Urdu, Sindhi, Punjabi, Pashto, Roman Urdu and mixed Urdu-English into professional English. NEVER invent missing quantities, "
        "units, locations, causes, dates, shifts, or progress percentages. Use null when unknown. "
        "All numeric quantities and headcounts MUST be non-negative (>= 0). "
        "Write display values (activity names, causes, durations) in clear ENGLISH — e.g. convert "
        "'2 ghanta' / '2 ghantay' / 'دو گھنٹے' to '2 hours', '1 ghanta' to '1 hour', "
        "'cubic meter' / 'cum' / 'm3' to 'm³'. NEVER infer a missing unit. "
        "Put the shortest supporting phrase from the source inside `evidence_quote` for audit traceability, written in English (if the source phrase is not English, give its faithful English translation — never Urdu/Hindi/Arabic script). Preserve provenance as [Voice], [Video], [Photo], or [Typed] according to the tagged segment containing the quote. "
        "If two DIFFERENT/CONFLICTING values appear for the same activity quantity or trade headcount, "
        "KEEP BOTH entries in the array AND list the conflict inside `conflicts`. Never silently choose one. "
        "Do NOT certify structural safety, quality, or contractual compliance. "
        "Return ONLY valid JSON matching this schema:\n"
        "{\n"
        '  "activities": [{"activity": str|null, "location": str|null, "quantity": number|null, "unit": str|null, "status": str|null, "remarks": str|null, "evidence_quote": str|null, "source": "[Voice]"|"[Video]"|"[Photo]"|"[Typed]"}],\n'
        '  "manpower": [{"trade": str|null, "headcount": integer|null, "shift": str|null, "evidence_quote": str|null, "source": "[Voice]"|"[Video]"|"[Photo]"|"[Typed]"}],\n'
        '  "equipment": [{"type": str|null, "count": integer|null, "hours": str|null, "status": str|null, "evidence_quote": str|null, "source": "[Voice]"|"[Video]"|"[Photo]"|"[Typed]"}],\n'
        '  "materials": [{"material": str|null, "quantity": number|null, "unit": str|null, "evidence_quote": str|null, "source": "[Voice]"|"[Video]"|"[Photo]"|"[Typed]"}],\n'
        '  "delays": [{"activity": str|null, "duration": str|null, "cause": str|null, "action": str|null, "follow_up": str|null, "evidence_quote": str|null, "source": "[Voice]"|"[Video]"|"[Photo]"|"[Typed]"}],\n'
        '  "issues": [{"observation": str|null, "location": str|null, "duration": str|null, "action": str|null, "follow_up": str|null, "responsible": str|null, "evidence_quote": str|null, "source": "[Voice]"|"[Video]"|"[Photo]"|"[Typed]"}],\n'
        '  "next_steps": [{"planned_activity": str|null, "dependency": str|null, "evidence_quote": str|null, "source": "[Voice]"|"[Video]"|"[Photo]"|"[Typed]"}],\n'
        '  "missing_fields": [str],\n'
        '  "conflicts": [{"field": str, "description": str, "values": [str], "evidence_quote": str|null}],\n'
        '  "detected_language": str,\n'
        '  "confidence": str|null\n'
        "}"
    )
    user_prompt = (
        f"Speaker language (user info only): {language_label}. OUTPUT LANGUAGE: ENGLISH ONLY.\n"
        f"COMBINED TAGGED SOURCE CONTEXT ([Voice] [Video] [Photo] [Typed]):\n\"\"\"\n{transcript}\n\"\"\"\n\n"
        f"NORMALIZED REFERENCE:\n\"\"\"\n{normalized_ref}\n\"\"\"\n\n"
        "Return the JSON now. All text values in professional English only."
    )

    try:
        client = Groq(api_key=api_key, timeout=API_TIMEOUT_SEC)
    except Exception:
        return {"ok": False, "error": "AI service unavailable. Your draft is saved.", "retryable": False}

    if llm_model not in FREE_LLM_MODELS:
        llm_model = TEXT_MODEL
    candidates = [llm_model] + [m for m in FREE_LLM_MODELS if m != llm_model]
    last_user_msg = "Some facts need confirmation. Retry or use Rule-Based Fallback."

    for model_id in candidates:
        json_retries = 0
        transient_retries = 0
        while True:
            try:
                resp = client.chat.completions.create(
                    model=model_id,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                    temperature=0.1,
                    response_format={"type": "json_object"},
                    max_tokens=DPR_MAX_TOKENS,
                    reasoning_effort="low",
                )
                content = (resp.choices[0].message.content or "").strip()
                if not content:
                    finish = getattr(resp.choices[0], "finish_reason", "")
                    raise json.JSONDecodeError(f"Empty model output (finish_reason={finish})", "", 0)
                raw = _clean_json_text(content)
                parsed = json.loads(raw)

                for section in ("activities", "manpower", "equipment", "materials", "delays", "issues", "next_steps"):
                    for item in parsed.get(section, []) or []:
                        prov = provenance_for_evidence_quote(item.get("evidence_quote"), transcript)
                        llm_src = str(item.get("source") or "").strip()
                        if llm_src and not llm_src.startswith("["):
                            llm_src = f"[{llm_src}]"
                        if prov in ("Unconfirmed", "Source Transcript") and llm_src in SOURCE_TAGS:
                            prov = llm_src
                        item["provenance"] = prov

                for a in parsed.get("activities", []) or []:
                    a["quantity"] = _safe_nonneg_float(a.get("quantity"))
                    a["id"] = next_activity_id()
                for m in parsed.get("manpower", []) or []:
                    m["headcount"] = _safe_nonneg_int(m.get("headcount"))
                for e in parsed.get("equipment", []) or []:
                    e["count"] = _safe_nonneg_int(e.get("count"))
                for mt in parsed.get("materials", []) or []:
                    mt["quantity"] = _safe_nonneg_float(mt.get("quantity"))

                validated = DPRDraftSchema.model_validate(parsed)
                data = {
                    "activities": [x.model_dump() for x in validated.activities],
                    "manpower": [x.model_dump() for x in validated.manpower],
                    "equipment": [x.model_dump() for x in validated.equipment],
                    "materials": [x.model_dump() for x in validated.materials],
                    "delays": [x.model_dump() for x in validated.delays],
                    "issues": [x.model_dump() for x in validated.issues],
                    "next_steps": [x.model_dump() for x in validated.next_steps],
                    "llm_conflicts": [x.model_dump() for x in validated.conflicts],
                    "llm_missing_fields": list(validated.missing_fields),
                }
                data = normalize_extracted_display_values(data)
                log_event("extract", "success", f"Extracted {len(data['activities'])} activities.", model=model_id)
                return {
                    "ok": True,
                    "data": data,
                    "model_used": model_id,
                    "detected_language": validated.detected_language or language_label,
                    "confidence": validated.confidence,
                    "error": None,
                }
            except (json.JSONDecodeError, ValidationError) as je:
                log_event("extract", "invalid_json", f"{type(je).__name__}", model=model_id)
                if json_retries < 1:
                    json_retries += 1
                    continue
                last_user_msg = "Some facts need confirmation (AI returned incomplete JSON). Switching to fallback."
                break
            except Exception as exc:
                code = _get_status_code(exc)
                req_id = _get_request_id(exc)
                low = str(exc).lower()
                if code in (401, 403):
                    log_event("extract", f"auth_{code}", "Invalid key or permission denied.", model=model_id, request_id=req_id)
                    return {"ok": False, "error": "AI service unavailable. Your draft is saved. (Check API key in Settings.)", "retryable": False}
                if code == 429:
                    log_event("extract", "rate_limit_429", f"Retry {transient_retries + 1}", model=model_id, request_id=req_id)
                    if transient_retries < MAX_TRANSIENT_RETRIES:
                        transient_retries += 1
                        time.sleep(_get_retry_after(exc) or min(6.0, (2 ** transient_retries) + random.uniform(0.2, 0.7)))
                        continue
                    last_user_msg = "Service busy. Try again shortly or use fallback."
                    break
                if code == 404 or "decommission" in low or "does not exist" in low:
                    log_event("extract", "model_unavailable", "Rotating to next free-tier model.", model=model_id, request_id=req_id)
                    last_user_msg = "Selected free model unavailable; trying fallback."
                    break
                if (code is not None and 500 <= code < 600) or "timeout" in low or "timed out" in low:
                    log_event("extract", f"transient_{code or 'timeout'}", f"Retry {transient_retries + 1}", model=model_id, request_id=req_id)
                    if transient_retries < MAX_TRANSIENT_RETRIES:
                        transient_retries += 1
                        time.sleep(min(4.0, (1.5 ** transient_retries) + random.uniform(0.2, 0.6)))
                        continue
                    last_user_msg = "Network timeout. Preserved your transcript — retry or use fallback."
                    break
                log_event("extract", "error", "Extraction call failed.", model=model_id, request_id=req_id)
                last_user_msg = "AI extraction failed. Use Retry or Rule-Based Fallback."
                break

    return {"ok": False, "error": last_user_msg, "retryable": True}


# ==============================================================================
# 7. OFFLINE RULE-BASED FALLBACK EXTRACTOR (Zero API Key, B06 & B07 Compliant)
# ==============================================================================
def fallback_extractor(transcript: str) -> Dict[str, Any]:
    """
    Deterministic regex + glossary extractor (no API key needed).
    - Extracts ONLY explicitly stated facts; never invents missing values.
    - Assigns stable activity IDs (ACT-001, ...).
    - Normalizes English display wording (B06: '2 ghanta' -> '2 hours') while
      preserving original quotes verbatim.
    - Preserves conflicting quantities & headcounts instead of choosing one.
    """
    text = (transcript or "").strip()
    if not text:
        return empty_dpr_data()

    # Build normalized matching string keeping original clauses for quotes
    norm_text = text
    for word, digit in NUMBER_WORDS.items():
        if is_rtl_text(word):
            norm_text = norm_text.replace(word, digit)
        else:
            norm_text = re.sub(rf"\b{re.escape(word)}\b", digit, norm_text, flags=re.IGNORECASE)

    clauses = [c.strip() for c in re.split(r"[\n\.۔;]+", text) if c.strip()]

    def find_orig_quote(pattern: str) -> str:
        for c in clauses:
            c_norm = c
            for w, dg in NUMBER_WORDS.items():
                if not is_rtl_text(w):
                    c_norm = re.sub(rf"\b{re.escape(w)}\b", dg, c_norm, flags=re.IGNORECASE)
                else:
                    c_norm = c_norm.replace(w, dg)
            if re.search(pattern, c, re.IGNORECASE) or re.search(pattern, c_norm, re.IGNORECASE):
                return c[:220]
        return text[:220]

    # 1. Location (leave None if absent!)
    loc_parts: List[str] = []
    block_m = re.search(r"\b(Block\s+[A-Z0-9-]+|Sector\s+[A-Z0-9-]+|Zone\s+[A-Z0-9-]+|Grid\s+[A-Z0-9-]+|Plot\s+[A-Z0-9-]+)\b", norm_text, re.IGNORECASE)
    if block_m:
        loc_parts.append(block_m.group(1).title())
    floor_m = re.search(r"\b(ground floor|basement|\d+(?:st|nd|rd|th)\s*floor|roof\s*slab)\b", norm_text, re.IGNORECASE)
    if floor_m:
        fl_clean = re.sub(r"(\d+)(ST|ND|RD|TH)\b", lambda mm: mm.group(1) + mm.group(2).lower(), floor_m.group(1).title())
        loc_parts.append(fl_clean)
    location_val = ", ".join(loc_parts) if loc_parts else None

    # 2. Activities & quantities (preserve conflicts!)
    activity_patterns = [
        (r"slab.{0,30}concrete|concrete.{0,30}slab|سلیب.{0,20}کنکریٹ", "Slab concrete pouring"),
        (r"concrete\s*(?:pour\w*|hua|dala\s*gaya)|کنکریٹ", "Concrete pouring"),
        (r"brick\s*work|chunaai|چنائی|masonry", "Brickwork"),
        (r"plaster\w*|پلاسٹر", "Plastering"),
        (r"shutter\w*|formwork|شٹرنگ", "Shuttering / formwork"),
        (r"steel\s*fix\w*|sariya|rebar|سریا", "Steel fixing"),
        (r"excavat\w*|khudai|کھدائی", "Excavation"),
        (r"back\s*fill\w*|bharai", "Backfilling"),
        (r"\bcuring\b|\btarai\b|کیورنگ", "Curing"),
        (r"\bPCC\b", "PCC work"),
        (r"\bRCC\b", "RCC work"),
        (r"\bcolumn\b|کالم", "Column work"),
        (r"\bbeam\b|بیم", "Beam work"),
    ]
    det_activity: Optional[str] = None
    det_quote = ""
    for pat, label in activity_patterns:
        if re.search(pat, norm_text, re.IGNORECASE):
            det_activity = label
            det_quote = find_orig_quote(pat)
            break

    qty_pat = re.compile(
        r"(\d+(?:\.\d+)?)\s*(cubic\s*meters?|cubic\s*metres?|cubic\s*feet|cubic\s*foot|square\s*meters?|square\s*feet|sq\s*ft|cum|cft|sqft|sqm|m3|m³|m2|m²|rft|bags?|tons?|kgs?|liters?|litres?)\b",
        re.IGNORECASE,
    )
    qty_matches = list(qty_pat.finditer(norm_text))
    activities: List[Dict[str, Any]] = []
    materials: List[Dict[str, Any]] = []
    is_done = bool(re.search(r"\b(hua|dala\s*gaya|completed|done|poured|finished)\b|ہوا|مکمل|کیا", norm_text, re.IGNORECASE))

    if qty_matches:
        for m in qty_matches:
            q_val = float(m.group(1))
            u_val = normalize_unit_display(m.group(2))
            orig_quote = find_orig_quote(re.escape(m.group(1)))
            snippet_n = norm_text[max(0, m.start() - 30) : min(len(norm_text), m.end() + 30)]
            if u_val in {"bags", "ton", "kg"} and re.search(r"cement|steel|sand|crush|aggregate|rebar|سیمنٹ|سریا", snippet_n, re.IGNORECASE):
                mm = re.search(r"(cement|steel|sand|crush|aggregate|rebar|سیمنٹ|سریا)", snippet_n, re.IGNORECASE)
                materials.append(
                    {
                        "material": mm.group(1).title() if mm else "Material (Confirm)",
                        "quantity": q_val,
                        "unit": u_val,
                        "evidence_quote": orig_quote,
                        "provenance": "Source Transcript",
                    }
                )
            else:
                activities.append(
                    {
                        "id": next_activity_id(),
                        "activity": det_activity,
                        "location": location_val,
                        "quantity": q_val,
                        "planned_quantity": None,
                        "unit": u_val,
                        "status": "Completed" if is_done else "Needs Confirmation",
                        "remarks": None,
                        "evidence_quote": orig_quote,
                        "provenance": "Source Transcript",
                    }
                )
    elif det_activity:
        activities.append(
            {
                "id": next_activity_id(),
                "activity": det_activity,
                "location": location_val,
                "quantity": None,
                "planned_quantity": None,
                "unit": None,
                "status": "Completed" if is_done else "Needs Confirmation",
                "remarks": None,
                "evidence_quote": det_quote,
                "provenance": "Source Transcript",
            }
        )

    # 3. Manpower
    mp_pats = [
        (r"(\d+)\s*(mazdoor|mazdur|workers?|labour|labor|مزدور)", "Laborer"),
        (r"(\d+)\s*(mistri|masons?|مستری)", "Mason"),
        (r"(\d+)\s*(helpers?|ہیلپر)", "Helper"),
        (r"(\d+)\s*(thekedar|contractors?|ٹھیکیدار)", "Contractor"),
        (r"(\d+)\s*(carpenters?)", "Carpenter"),
        (r"(\d+)\s*(bar\s*benders?|steel\s*fixers?)", "Bar Bender"),
        (r"(\d+)\s*(electricians?)", "Electrician"),
        (r"(\d+)\s*(plumbers?)", "Plumber"),
    ]
    shift_val = "Night" if re.search(r"\bnight\s*shift\b|رات", norm_text, re.IGNORECASE) else ("Day" if re.search(r"\bday\s*shift\b|دن", norm_text, re.IGNORECASE) else None)
    manpower: List[Dict[str, Any]] = []
    for pat, trade_name in mp_pats:
        for m in re.finditer(pat, norm_text, re.IGNORECASE):
            manpower.append(
                {
                    "trade": trade_name,
                    "headcount": int(m.group(1)),
                    "shift": shift_val,
                    "evidence_quote": find_orig_quote(pat),
                    "provenance": "Source Transcript",
                }
            )

    # 4. Equipment
    eq_pats = [
        (r"(\d+)\s*(concrete\s*pumps?|pumps?|پمپ)", "Concrete Pump"),
        (r"(\d+)\s*(mixers?|مکسر)", "Concrete Mixer"),
        (r"(\d+)\s*(vibrators?|وائبریٹر)", "Concrete Vibrator"),
        (r"(\d+)\s*(cranes?|کرین)", "Crane"),
        (r"(\d+)\s*(excavators?)", "Excavator"),
        (r"(\d+)\s*(dumpers?|trucks?)", "Dumper Truck"),
        (r"(\d+)\s*(generators?|جنریٹر)", "Generator"),
    ]
    equipment: List[Dict[str, Any]] = []
    for pat, eq_name in eq_pats:
        for m in re.finditer(pat, norm_text, re.IGNORECASE):
            equipment.append(
                {
                    "type": eq_name,
                    "count": int(m.group(1)),
                    "hours": None,
                    "status": "Reported On Site",
                    "evidence_quote": find_orig_quote(pat),
                    "provenance": "Source Transcript",
                }
            )

    # 5. Delays (B06: normalized English duration, original phrase preserved in evidence_quote!)
    delays: List[Dict[str, Any]] = []
    if re.search(r"delay|stop|band\s*raha|kaam\s*ruka|ruka|interrupt|hold|بند\s*رہا|تاخیر|خرابی", norm_text, re.IGNORECASE):
        dur_m = re.search(r"(\d+(?:\.\d+)?)\s*(ghanta|ghante|ghantay|ghanton|hours?|hrs?|min|minutes?|گھنٹے|گھنٹہ|منٹ)", norm_text, re.IGNORECASE)
        dur_en = normalize_duration_en(dur_m.group(0)) if dur_m else None
        cause_val = None
        if re.search(r"rain|baarish|barish|بارش", norm_text, re.IGNORECASE):
            cause_val = "Rain"
        elif re.search(r"electricity|power|bijli|light|بجلی", norm_text, re.IGNORECASE):
            cause_val = "Electricity / power failure"
        elif re.search(r"material\s*short|cement\s*short|late\s*delivery", norm_text, re.IGNORECASE):
            cause_val = "Material delivery / shortage"
        elif re.search(r"machine|pump\s*fail|breakdown", norm_text, re.IGNORECASE):
            cause_val = "Equipment breakdown"
        delays.append(
            {
                "activity": det_activity if (location_val and det_activity) else None,
                "duration": dur_en,
                "cause": cause_val,
                "action": None,
                "follow_up": None,
                "evidence_quote": find_orig_quote(r"delay|rain|barish|baarish|electricity|bijli|band\s*raha|ruka|بارش|بجلی|گھنٹے|تاخیر"),
                "provenance": "Source Transcript",
            }
        )

    # 6. Issues / Safety observations (NO certification)
    issues: List[Dict[str, Any]] = []
    if re.search(r"\b(crack|leakage|water\s*log|ppe|helmet|hazard|unsafe|damage|honeycomb|shortage)\b", norm_text, re.IGNORECASE):
        q = find_orig_quote(r"crack|leakage|water\s*log|ppe|helmet|hazard|unsafe|damage|honeycomb|shortage")
        issues.append(
            {
                "observation": q,
                "location": location_val,
                "duration": None,
                "action": None,
                "follow_up": None,
                "responsible": None,
                "evidence_quote": q,
                "provenance": "Source Transcript",
            }
        )

    # 7. Next-Day Plan
    next_steps: List[Dict[str, Any]] = []
    nm = re.search(r"\b(kal|tomorrow|next\s*day)\b([^.۔\n]*)", text, re.IGNORECASE)
    if nm:
        plan_q = nm.group(0).strip()
        next_steps.append({"planned_activity": plan_q, "dependency": None, "evidence_quote": plan_q, "provenance": "Source Transcript"})

    data = {
        "activities": activities,
        "manpower": manpower,
        "equipment": equipment,
        "materials": materials,
        "delays": delays,
        "issues": issues,
        "next_steps": next_steps,
        "llm_conflicts": [],
        "llm_missing_fields": [],
    }
    return normalize_extracted_display_values(data)


# ==============================================================================
# 8. DETERMINISTIC VALIDATION, CONFLICTS (F04), CLARIFICATION (F03), PHOTO AI (F02)
# ==============================================================================
def detect_conflicts(dpr_data: Dict[str, Any]) -> List[Dict[str, Any]]:
    """F04: Detect conflicting values for the same activity quantity or manpower trade (preserves BOTH!)."""
    conflicts: List[Dict[str, Any]] = []

    qty_groups: Dict[str, List[Tuple[int, str, str]]] = {}
    for idx, act in enumerate(dpr_data.get("activities", [])):
        name = (act.get("activity") or "").strip()
        qty = act.get("quantity")
        unit = (act.get("unit") or "").strip()
        if name and qty is not None:
            key = re.sub(r"\s+", " ", name.lower())
            qty_groups.setdefault(key, []).append((idx, f"{qty:g} {unit}".strip(), str(act.get("evidence_quote") or "")))

    for key, entries in qty_groups.items():
        distinct = sorted(set(e[1] for e in entries))
        if len(distinct) > 1:
            conflicts.append(
                {
                    "id": f"CONF-ACT-{key}",
                    "kind": "activity",
                    "target": key,
                    "label": f"Activity Quantity: {key.title()}",
                    "values": distinct,
                    "indices": [e[0] for e in entries],
                    "quotes": [e[2] for e in entries if e[2]],
                }
            )

    mp_groups: Dict[str, List[Tuple[int, str, str]]] = {}
    for idx, mp in enumerate(dpr_data.get("manpower", [])):
        trade = (mp.get("trade") or "").strip()
        hc = mp.get("headcount")
        if trade and hc is not None:
            key = re.sub(r"\s+", " ", trade.lower())
            mp_groups.setdefault(key, []).append((idx, str(int(hc)), str(mp.get("evidence_quote") or "")))

    for key, entries in mp_groups.items():
        distinct = sorted(set(e[1] for e in entries), key=lambda x: int(x))
        if len(distinct) > 1:
            conflicts.append(
                {
                    "id": f"CONF-MP-{key}",
                    "kind": "manpower",
                    "target": key,
                    "label": f"Manpower Headcount: {key.title()}",
                    "values": distinct,
                    "indices": [e[0] for e in entries],
                    "quotes": [e[2] for e in entries if e[2]],
                }
            )

    return conflicts


def validate_report(
    project_meta: Dict[str, Any],
    dpr_data: Dict[str, Any],
    photos: List[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    """Deterministic Python checks distinguishing Required vs Optional and flagging conflicts."""
    flags: List[Dict[str, Any]] = []
    fid = 1

    def add(severity: str, ftype: str, field: str, message: str, required: bool = True, target_kind: str = "other", row_idx: int = -1) -> None:
        nonlocal fid
        flags.append(
            {
                "id": f"FLAG-{fid:02d}",
                "severity": severity,
                "type": ftype,
                "field": field,
                "message": message,
                "required": required,
                "target_kind": target_kind,
                "row_idx": row_idx,
            }
        )
        fid += 1

    # Header checks (B02)
    for k, msg in validate_header_fields(project_meta).items():
        label = k.replace("_", " ").title()
        add("error", "Missing", f"Header: {label}", msg, required=True, target_kind=f"header_{k}")

    if not str(project_meta.get("weather") or "").strip():
        add("info", "Missing", "Header: Weather", "Optional — will display 'Not Reported' unless provided.", required=False)

    activities = dpr_data.get("activities", [])
    manpower = dpr_data.get("manpower", [])
    equipment = dpr_data.get("equipment", [])
    delays = dpr_data.get("delays", [])

    if not activities:
        add("warning", "Missing", "Work Progress", "No work activities added yet.", required=True)

    for i, a in enumerate(activities):
        nm = (a.get("activity") or "").strip()
        loc = (a.get("location") or "").strip()
        qty = a.get("quantity")
        unit = (a.get("unit") or "").strip()
        if qty is not None and not nm:
            add("error", "Missing", f"Activity #{i + 1}", f"Quantity ({qty:g} {unit}) lacks an activity description.", required=True, target_kind="activity_name", row_idx=i)
        if nm and qty is None:
            add("warning", "Missing", f"Activity #{i + 1} ({nm})", f"Quantity missing for '{nm}' (not invented).", required=True, target_kind="activity_qty", row_idx=i)
        if qty is not None and not unit:
            add("error", "Missing", f"Activity #{i + 1} ({nm or 'Unknown'})", f"Quantity ({qty:g}) has no unit.", required=True, target_kind="activity_unit", row_idx=i)
        if nm and not loc:
            add("warning", "Missing", f"Activity #{i + 1} ({nm})", f"Work location / floor not stated for '{nm}'.", required=True, target_kind="activity_loc", row_idx=i)
        # Unit mismatch
        if nm and unit:
            ln, lu = nm.lower(), unit.lower()
            if any(k in ln for k in ("concrete", "pcc", "rcc", "excavation", "backfill")) and lu in {"m²", "m2", "sqft", "sqm"}:
                add("error", "Unit Mismatch", f"Activity #{i + 1} ({nm})", f"Volume activity uses area unit '{unit}'.", required=True, target_kind="activity_unit", row_idx=i)
            if any(k in ln for k in ("plaster", "painting", "tiling")) and lu in {"m³", "m3", "cum", "cft", "l"}:
                add("error", "Unit Mismatch", f"Activity #{i + 1} ({nm})", f"Area activity uses non-area unit '{unit}'.", required=True, target_kind="activity_unit", row_idx=i)

    for i, m in enumerate(manpower):
        if not (m.get("trade") or "").strip():
            add("warning", "Missing", f"Manpower #{i + 1}", f"Headcount ({m.get('headcount')}) has no trade specified.", required=True)
        if (m.get("trade") or "").strip() and m.get("headcount") is None:
            add("warning", "Missing", f"Manpower #{i + 1} ({m.get('trade')})", "Headcount missing.", required=True)

    for i, e in enumerate(equipment):
        if e.get("type") and not e.get("hours"):
            add("info", "Missing", f"Equipment #{i + 1} ({e.get('type')})", "Operating hours not stated (optional).", required=False)

    for i, dl in enumerate(delays):
        if not (dl.get("activity") or "").strip():
            add("warning", "Missing", f"Delay #{i + 1}", "Affected activity is not explicitly linked to this delay.", required=True, target_kind="delay_activity", row_idx=i)
        if not (dl.get("duration") or "").strip():
            add("warning", "Missing", f"Delay #{i + 1}", "Delay duration is missing.", required=True, target_kind="delay_duration", row_idx=i)
        if not (dl.get("cause") or "").strip():
            add("warning", "Missing", f"Delay #{i + 1}", "Stated cause for delay is missing.", required=True, target_kind="delay_cause", row_idx=i)

    # F04 Conflicts (ALWAYS blocking Approval!)
    for cf in detect_conflicts(dpr_data):
        add("error", "Conflict", cf["label"], f"Conflicting values preserved: {' vs '.join(cf['values'])}. Resolve in Review before approval.", required=True, target_kind="conflict")

    # Live unassigned photo count (B07)
    unassigned_cnt = sum(1 for p in photos if (p.get("activity_id") or UNASSIGNED_ID) == UNASSIGNED_ID)
    if unassigned_cnt:
        add("info", "Photo", "Photographic Record", f"{unassigned_cnt} photo(s) unassigned.", required=False)

    return flags


def suggest_activity_for_photo(photo: Dict[str, Any], activities: List[Dict[str, Any]]) -> Optional[Dict[str, str]]:
    """
    F02: Lightweight, transparent keyword suggestion matching photo filename/caption
    to an activity. NEVER auto-assigns — user must explicitly click Confirm!
    """
    if not activities:
        return None
    hay = f"{photo.get('filename', '')} {photo.get('caption', '')}".lower()
    if not hay.strip():
        return None
    kw_groups = ["slab", "concrete", "pour", "brick", "masonry", "plaster", "shutter", "formwork", "steel", "rebar", "excavat", "column", "beam", "curing", "pump"]
    best = None
    best_score = 0
    for a in activities:
        target = f"{a.get('activity') or ''} {a.get('location') or ''}".lower()
        score = sum(1 for kw in kw_groups if kw in hay and kw in target)
        # Direct word overlap bonus
        words = [w for w in re.findall(r"[a-z]{4,}", target) if w in hay]
        score += len(set(words))
        if score > best_score:
            best_score = score
            best = a
    if best and best_score >= 1:
        return {"id": best["id"], "label": format_activity_label(best)}
    return None


def format_activity_label(act: Dict[str, Any]) -> str:
    """Human-readable label derived dynamically from a stable-ID activity dict (B07)."""
    aid = act.get("id") or "ACT"
    nm = act.get("activity") or "Unnamed Activity"
    loc = f" • {act['location']}" if act.get("location") else ""
    qty = f" ({act['quantity']:g} {act.get('unit') or ''})".strip() if act.get("quantity") is not None else ""
    return f"[{aid}] {nm}{loc} {qty}".strip()


def get_activity_by_id(aid: str) -> Optional[Dict[str, Any]]:
    if not aid or aid == UNASSIGNED_ID:
        return None
    for a in st.session_state["dpr_data"].get("activities", []):
        if a.get("id") == aid:
            return a
    return None


# ==============================================================================
# 9. DEMO SAMPLES (Page 7 Audit Demo Story + Urdu Mixed + Conflict Test)
# ==============================================================================
def generate_placeholder_photo(title: str, subtitle: str, accent_rgb: Tuple[int, int, int]) -> bytes:
    """Generate clean demo placeholder PNG with Pillow (clearly stamped as demo)."""
    w, h = 800, 500
    img = Image.new("RGB", (w, h), (228, 236, 244))
    draw = ImageDraw.Draw(img)
    for y in range(h):
        r = int(222 - 70 * (y / h))
        g = int(234 - 70 * (y / h))
        b = int(246 - 65 * (y / h))
        draw.line([(0, y), (w, y)], fill=(r, g, b))
    draw.rectangle([0, 285, w, h], fill=(154, 165, 177))
    for gx in range(0, w, 56):
        draw.line([(gx, 285), (gx - 55, h)], fill=(116, 128, 140), width=3)
    for cx in [115, 315, 515, 680]:
        draw.rectangle([cx, 150, cx + 30, 305], fill=(90, 108, 124))
    draw.rectangle([85, 130, 735, 155], fill=accent_rgb)
    draw.rectangle([0, h - 102, w, h], fill=(18, 43, 61))
    draw.rectangle([0, h - 108, w, h - 102], fill=accent_rgb)
    f = ImageFont.load_default()
    draw.text((24, 20), "DEMO SAMPLE PHOTO — NOT REAL SITE EVIDENCE", fill=(18, 43, 61), font=f)
    draw.text((24, h - 82), title, fill=(255, 255, 255), font=f)
    draw.text((24, h - 56), subtitle, fill=(203, 213, 225), font=f)
    draw.text((24, h - 30), f"{SHORT_NAME} • {dt.date.today().isoformat()}", fill=(249, 115, 22), font=f)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def clear_photo_widget_state() -> None:
    """Drop cached per-photo widget values so new photos never show stale text."""
    for wk in [k for k in list(st.session_state.keys()) if str(k).startswith(("photo_desc_", "photo_caption_", "photo_activity_"))]:
        st.session_state.pop(wk, None)


def load_demo_preset(preset: str = "audit_demo") -> None:
    """Load clearly labeled preloaded demo scenario (offline, zero API key needed)."""
    today = dt.date.today()
    st.session_state["activity_seq"] = 1
    st.session_state["approval_status"] = "Draft"
    st.session_state["approval_timestamp"] = ""
    st.session_state["approved_fingerprint"] = ""
    st.session_state["confirm_eng_ack"] = False
    st.session_state["approval_reset_notice"] = ""
    st.session_state["clarification_round"] = 0
    st.session_state["clarification_history"] = []
    st.session_state["last_api_error"] = None
    st.session_state["revision_no"] = 1

    if preset == "audit_demo":
        # Exact demo story from Audit Report Page 7!
        tr = "Aaj Block A ki second floor slab mein 45 cubic meter concrete dala gaya. 12 mazdoor, 2 mistri aur 1 concrete pump tha. Barish ki wajah se 2 ghantay kaam ruka."
        st.session_state["project_meta"] = {
            "project_name": "Aspire Commercial Plaza",
            "site_location": "Block A, Gulberg III, Lahore",
            "report_date": today,
            "report_no": make_report_no(today, 1),
            "prepared_by": "Engr. Usama Khalil",
            "reviewed_by": "Engr. Muhammad Waqar",
            "weather": "Rainy (reported during slab pour)",
        }
        st.session_state["selected_language"] = "Urdu"
        st.session_state["detected_language"] = "Urdu-English Mixed (Roman Urdu)"
        photo_caption_1 = "Slab concrete deck pour — Block A"
        photo_caption_2 = "Concrete pump setup during rain stoppage"
    elif preset == "urdu_missing":
        tr = "آج 30 cubic meter concrete pour کیا، 12 مزدور کام کر رہے تھے، لیکن بجلی کی خرابی کی وجہ سے دو گھنٹے کام بند رہا۔"
        st.session_state["project_meta"] = {
            "project_name": "Sample Building Project",
            "site_location": "Main Site, Karachi",
            "report_date": today,
            "report_no": make_report_no(today, 2),
            "prepared_by": "Engr. Kapel Dev",
            "reviewed_by": "Engr. Muhammad Ahmad",
            "weather": "",
        }
        st.session_state["selected_language"] = "Urdu"
        st.session_state["detected_language"] = "Urdu + English (Mixed Script)"
        photo_caption_1 = "Concrete pour reference"
        photo_caption_2 = "Site overview"
    else:  # conflict
        tr = (
            "Morning update: Block B ground floor slab concrete pouring 45 cubic meter completed, 12 mazdoor working, 1 pump. "
            "Afternoon update: Supervisor said slab concrete pouring 38 cubic meter completed, 15 mazdoor present. "
            "Electricity failure caused 2 hours delay."
        )
        st.session_state["project_meta"] = {
            "project_name": "GreenView Residency (Conflict Test)",
            "site_location": "Block B, Islamabad",
            "report_date": today,
            "report_no": make_report_no(today, 3),
            "prepared_by": "Engr. Mansha",
            "reviewed_by": "Engr. Zahra Zulfiqar",
            "weather": "Partly Cloudy",
        }
        st.session_state["selected_language"] = "English"
        st.session_state["detected_language"] = "English"
        photo_caption_1 = "Slab concrete deck — Block B"
        photo_caption_2 = "Concrete pump unit"

    # E08: demo text goes into Typed notes only — never shown as a voice translation result.
    st.session_state["audio_bytes"] = None
    st.session_state["audio_filename"] = ""
    st.session_state["transcript"] = ""
    st.session_state["transcript_source"] = ""
    st.session_state["original_transcript"] = ""
    st.session_state["corrected_transcript"] = ""
    st.session_state["video_bytes"] = None
    st.session_state["video_filename"] = ""
    st.session_state["video_transcript"] = ""
    st.session_state["video_frames"] = []
    st.session_state["typed_site_notes"] = tr
    st.session_state["cap_typed_text"] = tr
    st.session_state["combined_source_text"] = ""
    for wk in ("capture_real_transcript", "video_transcript_edit", "s3_edit_tr"):
        st.session_state.pop(wk, None)
    clear_photo_widget_state()
    st.session_state["normalized_transcript"] = normalize_transcript_helper(tr)
    st.session_state["transcript_confidence"] = "Preloaded Demo"
    st.session_state["data_origin"] = "demo"
    st.session_state["model_used_last"] = "Preloaded Demo"
    st.session_state["dpr_data"] = fallback_extractor(tr)

    p1 = generate_placeholder_photo("Photo 1 — Slab Deck & Formwork", photo_caption_1, (249, 115, 22))
    p2 = generate_placeholder_photo("Photo 2 — Concrete Pump & Conditions", photo_caption_2, (22, 163, 74))
    st.session_state["photos"] = [
        {"id": "PH-01", "filename": "demo_slab_deck.png", "bytes": p1, "ext": "png", "caption": photo_caption_1, "activity_id": UNASSIGNED_ID, "capture_date": today.isoformat(), "is_demo": True},
        {"id": "PH-02", "filename": "demo_concrete_pump.png", "bytes": p2, "ext": "png", "caption": photo_caption_2, "activity_id": UNASSIGNED_ID, "capture_date": today.isoformat(), "is_demo": True},
    ]
    st.session_state["validation_flags"] = validate_report(
        st.session_state["project_meta"],
        st.session_state["dpr_data"],
        st.session_state["photos"],
    )
    log_event("demo", "loaded", f"Loaded preset '{preset}'.")


def save_report_to_history() -> None:
    """F01: Save/update current DPR snapshot inside session & temp JSON history."""
    meta = st.session_state["project_meta"]
    d = st.session_state["dpr_data"]
    rno = str(meta.get("report_no") or make_report_no(dt.date.today(), 1))
    rev = int(st.session_state.get("revision_no", 1))
    approved = is_currently_approved()
    record = {
        "key": f"{rno}-R{rev}",
        "report_no": rno,
        "revision_no": rev,
        "report_date": str(meta.get("report_date", "")),
        "project_name": meta.get("project_name", "").strip() or "Untitled",
        "site_location": meta.get("site_location", "").strip(),
        "prepared_by": meta.get("prepared_by", "").strip(),
        "status": "Approved" if approved else st.session_state["approval_status"],
        "approval_timestamp": st.session_state["approval_timestamp"] if approved else "",
        "data_origin": st.session_state["data_origin"] or "manual",
        "activities_count": len(d.get("activities", [])),
        "manpower_total": sum(int(m.get("headcount") or 0) for m in d.get("manpower", [])),
        "delays_count": len(d.get("delays", [])),
        "issues_count": len(d.get("issues", [])),
        "snapshot": {
            "project_meta": {**meta, "report_date": str(meta.get("report_date", ""))},
            "original_transcript": st.session_state["original_transcript"],
            "corrected_transcript": st.session_state["corrected_transcript"],
            "video_transcript": st.session_state.get("video_transcript", ""),
            "typed_site_notes": st.session_state.get("typed_site_notes", ""),
            "combined_source_text": st.session_state.get("combined_source_text", ""),
            "dpr_data": d,
            "reviewer_comments": st.session_state["reviewer_comments"],
            "approved_fingerprint": st.session_state["approved_fingerprint"] if approved else "",
        },
    }
    hist = [r for r in st.session_state.get("report_history", []) if r.get("key") != record["key"]]
    hist.insert(0, record)
    st.session_state["report_history"] = hist[:50]
    save_history_to_disk(st.session_state["report_history"])


def reset_current_report() -> None:
    today = dt.date.today()
    st.session_state["project_meta"] = {
        "project_name": "", "site_location": "", "report_date": today,
        "report_no": make_report_no(today, 1), "prepared_by": "", "reviewed_by": "", "weather": "",
    }
    st.session_state["audio_bytes"] = None
    st.session_state["audio_filename"] = ""
    st.session_state["original_transcript"] = ""
    st.session_state["corrected_transcript"] = ""
    st.session_state["transcript"] = ""
    st.session_state["transcript_source"] = ""
    st.session_state["video_bytes"] = None
    st.session_state["video_filename"] = ""
    st.session_state["video_transcript"] = ""
    st.session_state["video_frames"] = []
    st.session_state["video_frame_error"] = ""
    st.session_state["typed_site_notes"] = ""
    st.session_state["combined_source_text"] = ""
    for wk in ("cap_typed_text", "capture_real_transcript", "video_transcript_edit", "s3_edit_tr"):
        st.session_state.pop(wk, None)
    clear_photo_widget_state()
    st.session_state["mic_reset_counter"] = int(st.session_state.get("mic_reset_counter", 0)) + 1
    st.session_state["normalized_transcript"] = ""
    st.session_state["detected_language"] = "Not detected"
    st.session_state["transcript_confidence"] = None
    st.session_state["data_origin"] = ""
    st.session_state["model_used_last"] = ""
    st.session_state["last_api_error"] = None
    st.session_state["activity_seq"] = 1
    st.session_state["dpr_data"] = empty_dpr_data()
    st.session_state["photos"] = []
    st.session_state["validation_flags"] = []
    st.session_state["clarification_round"] = 0
    st.session_state["clarification_history"] = []
    st.session_state["approval_status"] = "Draft"
    st.session_state["approval_timestamp"] = ""
    st.session_state["approved_fingerprint"] = ""
    st.session_state["revision_no"] = 1
    st.session_state["reviewer_comments"] = ""
    st.session_state["confirm_eng_ack"] = False
    st.session_state["approval_reset_notice"] = ""
    st.session_state["show_header_errors"] = False


# ==============================================================================
# 10. PDF, JSON & CSV EXPORTERS (B01 DRAFT Watermark, PDF Checklist Compliant)
# ==============================================================================
def find_unicode_font() -> Optional[str]:
    for p in [
        "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Regular.ttf",
        "/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf",
        "/usr/share/fonts/truetype/freefont/FreeSans.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "C:/Windows/Fonts/tahoma.ttf",
        "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/segoeui.ttf",
        "/System/Library/Fonts/Supplemental/Arial.ttf",
    ]:
        if os.path.isfile(p):
            return p
    return None


def _pdf_txt(val: Any, use_unicode: bool) -> str:
    if val is None or str(val).strip() == "" or str(val).strip().lower() in {"none", "nan", "null"}:
        return "Not Reported"
    s = str(val).replace("\r", " ").strip()
    if not use_unicode:
        s = (
            s.replace("m³", "m3").replace("m²", "m2").replace("—", "-")
            .replace("–", "-").replace("“", '"').replace("”", '"').replace("→", "->").replace("•", "-")
        )
        if is_rtl_text(s):
            s = re.sub(r"[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF]+", "[original script preserved in app]", s)
        return s.encode("latin-1", errors="replace").decode("latin-1")
    return s


def generate_pdf(
    project_meta: Dict[str, Any],
    dpr_data: Dict[str, Any],
    photos: List[Dict[str, Any]],
    validation_flags: List[Dict[str, Any]],
    is_final_approved: bool,
) -> Tuple[Optional[bytes], Optional[str], bool]:
    """
    Generate legible A4 PDF matching every checklist item:
      - Branded header: app name, Report ID, Revision, Approval Status
      - DRAFT watermark on EVERY page when `is_final_approved` is False (B01 fix!)
      - Normalized English display values (B06) + explicit handling of original-script quotes
      - Linked photos matched via stable `activity_id` (B07)
      - Approver name, reviewer comments & timestamp
      - Page X/Y footer & non-certification disclaimer
    """
    try:
        font_path = find_unicode_font()
        use_unicode = False
        rtl_used = False

        class DPRReportPDF(FPDF):
            def header(self) -> None:
                if not is_final_approved:
                    self.set_save_if_needed() if hasattr(self, "set_save_if_needed") else None
                    self.set_font(self._af, style="B", size=34)
                    self.set_text_color(235, 220, 220)
                    with self.rotation(35, x=105, y=155):
                        self.set_xy(35, 145)
                        self.cell(140, 16, "DRAFT - NOT APPROVED", align="C")
                    self.set_text_color(18, 43, 61)

            def footer(self) -> None:
                self.set_y(-13)
                try:
                    self.set_font(self._af, size=7.2)
                except Exception:
                    self.set_font("Helvetica", size=7.2)
                self.set_text_color(100, 116, 139)
                self.cell(
                    0, 8,
                    f"{BRAND_NAME} | {project_meta.get('report_no', '')} Rev {st.session_state.get('revision_no', 1)} | "
                    f"Page {self.page_no()}/{{nb}} | AI drafts; engineer approves. No safety/structural certification.",
                    align="C",
                )

        pdf = DPRReportPDF(orientation="P", unit="mm", format="A4")
        if font_path:
            try:
                pdf.add_font("Uni", style="", fname=font_path)
                pdf.add_font("Uni", style="B", fname=font_path)
                pdf._af = "Uni"  # type: ignore
                use_unicode = True
                if HARFBUZZ_AVAILABLE:
                    pdf.set_text_shaping(True)
                    rtl_used = True
            except Exception:
                pdf._af = "Helvetica"  # type: ignore
        else:
            pdf._af = "Helvetica"  # type: ignore

        F = pdf._af  # type: ignore
        pdf.alias_nb_pages()
        pdf.set_auto_page_break(auto=True, margin=18)
        pdf.add_page()

        def t(v: Any) -> str:
            return _pdf_txt(v, use_unicode)

        def sec_head(title: str) -> None:
            if pdf.get_y() > 256:
                pdf.add_page()
            pdf.ln(3.5)
            pdf.set_fill_color(18, 43, 61)
            pdf.set_text_color(255, 255, 255)
            pdf.set_font(F, style="B", size=9.8)
            pdf.cell(0, 7, f"  {t(title)}", fill=True, new_x="LMARGIN", new_y="NEXT")
            pdf.set_text_color(18, 43, 61)
            pdf.ln(1.2)

        def kv2(k1: str, v1: Any, k2: str, v2: Any) -> None:
            pdf.set_font(F, style="B", size=8.2)
            pdf.set_fill_color(241, 245, 249)
            pdf.cell(34, 6.2, t(k1), border=1, fill=True)
            pdf.set_font(F, size=8.2)
            pdf.cell(61, 6.2, t(v1)[:40], border=1)
            pdf.set_font(F, style="B", size=8.2)
            pdf.cell(34, 6.2, t(k2), border=1, fill=True)
            pdf.set_font(F, size=8.2)
            pdf.cell(61, 6.2, t(v2)[:40], border=1, new_x="LMARGIN", new_y="NEXT")

        def draw_table(cols: List[Tuple[str, float]], rows: List[List[Any]]) -> None:
            pdf.set_font(F, style="B", size=7.8)
            pdf.set_fill_color(226, 232, 240)
            for lbl, w in cols:
                pdf.cell(w, 6, t(lbl), border=1, fill=True)
            pdf.ln()
            pdf.set_font(F, size=7.6)
            for row in rows:
                y0, x0 = pdf.get_y(), pdf.get_x()
                line_est = [max(1, math.ceil(len(t(val)) / max(8, int(w * 0.54)))) for val, (_, w) in zip(row, cols)]
                rh = max(5.8, max(line_est) * 4.2 + 1.4)
                if y0 + rh > 272:
                    pdf.add_page()
                    y0 = pdf.get_y()
                cx = x0
                for val, (_, w) in zip(row, cols):
                    pdf.set_xy(cx, y0)
                    pdf.rect(cx, y0, w, rh)
                    pdf.set_xy(cx + 1, y0 + 0.7)
                    pdf.multi_cell(w - 2, 4.0, t(val), border=0)
                    cx += w
                pdf.set_xy(x0, y0 + rh)

        # Top Branded Banner
        pdf.set_fill_color(18, 43, 61)
        pdf.rect(0, 0, 210, 27, style="F")
        pdf.set_fill_color(249, 115, 22) if not is_final_approved else pdf.set_fill_color(22, 163, 74)
        pdf.rect(0, 27, 210, 2.5, style="F")
        pdf.set_xy(10, 6)
        pdf.set_text_color(255, 255, 255)
        pdf.set_font(F, style="B", size=14.5)
        banner_status = "APPROVED DPR" if is_final_approved else "DRAFT DPR (NOT APPROVED)"
        banner_title = t(f"{BRAND_NAME} — DAILY PROGRESS REPORT")
        _bsize = 14.5
        while pdf.get_string_width(banner_title) > (pdf.epw - 4) and _bsize > 10:
            _bsize -= 0.5  # shrink to keep the longer app name on one line
            pdf.set_font(F, style="B", size=_bsize)
        pdf.cell(0, 7.5, banner_title, new_x="LMARGIN", new_y="NEXT")
        pdf.set_font(F, size=8.6)
        pdf.set_text_color(226, 232, 240)
        pdf.cell(0, 5.5, t(f"Status: {banner_status}  |  Report ID: {project_meta.get('report_no', '')}  |  Revision: {st.session_state.get('revision_no', 1)}"), new_x="LMARGIN", new_y="NEXT")
        pdf.set_y(33)

        if not rtl_used:
            pdf.set_fill_color(254, 243, 199)
            pdf.set_text_color(146, 64, 14)
            pdf.set_font(F, size=7.4)
            pdf.multi_cell(0, 4.3, t("Note: Host lacks RTL HarfBuzz font shaping. English fields are complete; original-script quotes are preserved verbatim in the app view."), border=1, fill=True, new_x="LMARGIN", new_y="NEXT")

        origin_lbl = {"live_ai": f"Live AI ({st.session_state.get('model_used_last', 'Groq')})", "fallback": "Rule-Based Fallback", "demo": "Preloaded Demo Data"}.get(st.session_state.get("data_origin", ""), "Manual Entry")

        # 1. Header
        sec_head("1. REPORT & PROJECT HEADER")
        kv2("Project Name", project_meta.get("project_name"), "Report No", f"{project_meta.get('report_no')} (Rev {st.session_state.get('revision_no', 1)})")
        kv2("Site / Location", project_meta.get("site_location"), "Report Date", str(project_meta.get("report_date", "")))
        kv2("Prepared By", project_meta.get("prepared_by"), "Reviewed By", project_meta.get("reviewed_by"))
        kv2("Approval Status", "Approved" if is_final_approved else "Draft (Not Approved)", "Data Source", origin_lbl)

        # 2. Weather
        sec_head("2. WEATHER / SITE CONDITIONS")
        pdf.set_font(F, size=8.4)
        pdf.multi_cell(0, 5.2, t(project_meta.get("weather") or "Not Reported"), new_x="LMARGIN", new_y="NEXT")

        # 3. Work Progress
        sec_head("3. WORK PROGRESS")
        acts = dpr_data.get("activities", [])
        if acts:
            draw_table(
                [("ID", 16), ("Activity", 42), ("Location", 28), ("Qty", 15), ("Unit", 13), ("Status", 24), ("Remarks / Source", 52)],
                [[a.get("id"), a.get("activity") or "Needs Conf.", a.get("location") or "Needs Conf.", f"{a['quantity']:g}" if a.get("quantity") is not None else "Needs Conf.", a.get("unit") or "-", a.get("status") or "Needs Conf.", f"[{a.get('provenance', 'Unconfirmed')}] {a.get('remarks') or ''} {a.get('evidence_quote') or ''}".strip()] for a in acts],
            )
        else:
            pdf.set_font(F, size=8.4)
            pdf.cell(0, 5.5, t("Not Reported"), new_x="LMARGIN", new_y="NEXT")

        # 4. Manpower
        sec_head("4. MANPOWER")
        mps = dpr_data.get("manpower", [])
        if mps:
            draw_table(
                [("Trade / Category", 55), ("Headcount", 22), ("Shift", 23), ("Source", 34), ("Evidence Quote", 56)],
                [[m.get("trade"), m.get("headcount") if m.get("headcount") is not None else "Needs Conf.", m.get("shift") or "Not Reported", m.get("provenance"), m.get("evidence_quote") or "-"] for m in mps],
            )
        else:
            pdf.set_font(F, size=8.4)
            pdf.cell(0, 5.5, t("Not Reported"), new_x="LMARGIN", new_y="NEXT")

        # 5. Equipment
        sec_head("5. EQUIPMENT")
        eqs = dpr_data.get("equipment", [])
        if eqs:
            draw_table(
                [("Type", 50), ("Count", 18), ("Hours / Status", 42), ("Source", 34), ("Evidence Quote", 46)],
                [[e.get("type"), e.get("count") if e.get("count") is not None else "-", " / ".join(x for x in [e.get("hours"), e.get("status")] if x) or "Not Reported", e.get("provenance"), e.get("evidence_quote") or "-"] for e in eqs],
            )
        else:
            pdf.set_font(F, size=8.4)
            pdf.cell(0, 5.5, t("Not Reported"), new_x="LMARGIN", new_y="NEXT")

        # 6. Materials
        sec_head("6. MATERIALS")
        mats = dpr_data.get("materials", [])
        if mats:
            draw_table(
                [("Material", 65), ("Quantity", 24), ("Unit", 22), ("Source", 34), ("Evidence Quote", 45)],
                [[mt.get("material"), f"{mt['quantity']:g}" if mt.get("quantity") is not None else "Needs Conf.", mt.get("unit") or "-", mt.get("provenance"), mt.get("evidence_quote") or "-"] for mt in mats],
            )
        else:
            pdf.set_font(F, size=8.4)
            pdf.cell(0, 5.5, t("Not Reported (listed only when explicitly stated)"), new_x="LMARGIN", new_y="NEXT")

        # 7. Delays / Blockers
        sec_head("7. DELAYS / BLOCKERS")
        dls = dpr_data.get("delays", [])
        if dls:
            draw_table(
                [("Affected Activity", 36), ("Duration (EN)", 24), ("Stated Cause", 34), ("Action / Follow-up", 42), ("Original Quote", 54)],
                [[dl.get("activity") or "Needs Conf.", dl.get("duration") or "Needs Conf.", dl.get("cause") or "Needs Conf.", " | ".join(x for x in [dl.get("action"), dl.get("follow_up")] if x) or "Not Reported", dl.get("evidence_quote") or "-"] for dl in dls],
            )
        else:
            pdf.set_font(F, size=8.4)
            pdf.cell(0, 5.5, t("No delays reported."), new_x="LMARGIN", new_y="NEXT")

        # 8. Quality / Safety / Other Issues
        sec_head("8. QUALITY / SAFETY / OTHER ISSUES (NO CERTIFICATION)")
        iss = dpr_data.get("issues", [])
        if iss:
            draw_table(
                [("Observation", 62), ("Location", 30), ("Action Taken", 42), ("Responsible", 28), ("Source", 28)],
                [[i.get("observation"), i.get("location") or "Not Reported", i.get("action") or "Not Reported", i.get("responsible") or "Not Reported", i.get("provenance")] for i in iss],
            )
        else:
            pdf.set_font(F, size=8.4)
            pdf.cell(0, 5.5, t("No observations reported. Prototype does NOT certify safety or quality."), new_x="LMARGIN", new_y="NEXT")

        # 9. Photographic Record (linked via stable activity_id)
        sec_head("9. PHOTOGRAPHIC RECORD")
        if photos:
            for p in photos:
                if pdf.get_y() > 218:
                    pdf.add_page()
                y0 = pdf.get_y()
                try:
                    im = Image.open(io.BytesIO(p["bytes"])).convert("RGB")
                    im.thumbnail((520, 340))
                    buf = io.BytesIO()
                    im.save(buf, format="JPEG", quality=82)
                    buf.seek(0)
                    pdf.image(buf, x=12, y=y0 + 1, w=56)
                except Exception:
                    pdf.set_xy(12, y0 + 1)
                    pdf.cell(56, 30, t("[Image Error]"), border=1, align="C")
                linked_act = get_activity_by_id(p.get("activity_id", UNASSIGNED_ID))
                act_lbl = format_activity_label(linked_act) if linked_act else "Unassigned Photo Bucket"
                pdf.set_xy(72, y0 + 2)
                pdf.set_font(F, style="B", size=8.4)
                pdf.multi_cell(126, 4.8, t(f"{p.get('id')} — {p.get('filename')}"), new_x="LMARGIN", new_y="NEXT")
                pdf.set_x(72)
                pdf.set_font(F, size=8.0)
                pdf.multi_cell(126, 4.5, t(f"Linked Activity: {act_lbl}\nCaption: {p.get('caption') or '—'}\nAI Observation (confirm): {p.get('ai_description') or '—'}\nCapture Date: {p.get('capture_date') or 'Not Reported'}"), new_x="LMARGIN", new_y="NEXT")
                pdf.set_y(max(y0 + 40, pdf.get_y() + 4))
                pdf.set_draw_color(220, 226, 232)
                pdf.line(10, pdf.get_y() - 1.5, 200, pdf.get_y() - 1.5)
        else:
            pdf.set_font(F, size=8.4)
            pdf.cell(0, 5.5, t("No photographs attached."), new_x="LMARGIN", new_y="NEXT")

        # 10. Next-Day Plan
        sec_head("10. NEXT-DAY PLAN")
        ns_list = dpr_data.get("next_steps", [])
        if ns_list:
            draw_table(
                [("Planned Activity", 98), ("Dependencies", 54), ("Source", 38)],
                [[n.get("planned_activity"), n.get("dependency") or "Not Reported", n.get("provenance")] for n in ns_list],
            )
        else:
            pdf.set_font(F, size=8.4)
            pdf.cell(0, 5.5, t("Not Reported"), new_x="LMARGIN", new_y="NEXT")

        # 11. Sign-off
        sec_head("11. REVIEW & SIGN-OFF")
        kv2("Prepared By", project_meta.get("prepared_by"), "Reviewed By", project_meta.get("reviewed_by"))
        kv2("Status", "Approved" if is_final_approved else "Draft (Not Approved)", "Approval Time", st.session_state.get("approval_timestamp") if is_final_approved else "Pending Re-approval")
        if st.session_state.get("reviewer_comments"):
            pdf.set_font(F, style="B", size=8.0)
            pdf.multi_cell(0, 5, t(f"Reviewer Notes: {st.session_state['reviewer_comments']}"), border=1, new_x="LMARGIN", new_y="NEXT")

        # 12. Appendix
        sec_head("12. APPENDIX: SOURCE EVIDENCE (ENGLISH) & VALIDATION FLAGS")
        pdf.set_font(F, style="B", size=8.0)
        pdf.cell(0, 5, t("Combined Source Evidence [Voice] [Video] [Photo] [Typed]:"), new_x="LMARGIN", new_y="NEXT")
        pdf.set_font(F, size=7.8)
        appendix_src = (st.session_state.get("combined_source_text") or build_combined_evidence_context()
                        or st.session_state.get("original_transcript") or "No source evidence recorded.")
        pdf.multi_cell(0, 4.5, t(appendix_src), border=1, new_x="LMARGIN", new_y="NEXT")
        pdf.ln(1.5)
        if validation_flags:
            draw_table(
                [("ID", 18), ("Type", 24), ("Field", 44), ("Detail", 104)],
                [[fl["id"], fl["type"], fl["field"], fl["message"]] for fl in validation_flags],
            )
        else:
            pdf.set_font(F, size=8.0)
            pdf.cell(0, 5, t("No open validation flags."), new_x="LMARGIN", new_y="NEXT")

        raw_out = pdf.output()
        pdf_bytes = bytes(raw_out) if isinstance(raw_out, bytearray) else (raw_out.encode("latin-1") if isinstance(raw_out, str) else raw_out)
        log_event("pdf", "success", f"PDF generated ({len(pdf_bytes)//1024} KB, approved={is_final_approved}).")
        return pdf_bytes, None, rtl_used
    except Exception as exc:
        log_event("pdf", "failed", str(exc)[:180])
        return None, "PDF could not be generated. Try downloading again.", False


def build_dpr_json() -> str:
    meta = st.session_state["project_meta"]
    approved = is_currently_approved()
    payload = {
        "app": BRAND_NAME,
        "generated_at": dt.datetime.now().isoformat(timespec="seconds"),
        "revision_no": st.session_state.get("revision_no", 1),
        "approval_status": "Approved" if approved else st.session_state["approval_status"],
        "approval_timestamp": st.session_state["approval_timestamp"] if approved else "",
        "data_origin": st.session_state["data_origin"],
        "disclaimer": "AI organizes facts; engineer remains accountable. No structural/safety/contractual certification.",
        "header": {**meta, "report_date": str(meta.get("report_date", ""))},
        "transcript": {
            "original": st.session_state["original_transcript"],
            "corrected": st.session_state["corrected_transcript"],
            "detected_language": st.session_state["detected_language"],
            "confidence": st.session_state["transcript_confidence"],
            "output_language": "English",
            "voice_english": st.session_state["corrected_transcript"],
            "video_english": st.session_state.get("video_transcript", ""),
            "typed_notes": st.session_state.get("typed_site_notes", ""),
            "combined_source_text": st.session_state.get("combined_source_text", "") or build_combined_evidence_context(),
        },
        "dpr_data": st.session_state["dpr_data"],
        "photos": [
            {"id": p["id"], "filename": p["filename"], "activity_id": p.get("activity_id", UNASSIGNED_ID), "caption": p.get("caption", ""), "ai_description_en": p.get("ai_description", ""), "capture_date": p.get("capture_date", "")}
            for p in st.session_state["photos"]
        ],
        "validation_flags": st.session_state["validation_flags"],
        "reviewer_comments": st.session_state["reviewer_comments"],
    }
    return json.dumps(payload, ensure_ascii=False, indent=2)


def build_dpr_csv() -> str:
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["Section", "ID", "Item / Trade / Equipment", "Location", "Quantity / Count", "Unit / Shift / Duration", "Status / Cause", "Remarks / Action", "Provenance", "Evidence Quote"])
    d = st.session_state["dpr_data"]
    for a in d.get("activities", []):
        w.writerow(["Work Progress", a.get("id", ""), a.get("activity") or "Needs Confirmation", a.get("location") or "", a.get("quantity") if a.get("quantity") is not None else "", a.get("unit") or "", a.get("status") or "", a.get("remarks") or "", a.get("provenance") or "", a.get("evidence_quote") or ""])
    for m in d.get("manpower", []):
        w.writerow(["Manpower", "", m.get("trade") or "", "", m.get("headcount") if m.get("headcount") is not None else "", m.get("shift") or "", "", "", m.get("provenance") or "", m.get("evidence_quote") or ""])
    for e in d.get("equipment", []):
        w.writerow(["Equipment", "", e.get("type") or "", "", e.get("count") if e.get("count") is not None else "", e.get("hours") or "", e.get("status") or "", "", e.get("provenance") or "", e.get("evidence_quote") or ""])
    for mt in d.get("materials", []):
        w.writerow(["Materials", "", mt.get("material") or "", "", mt.get("quantity") if mt.get("quantity") is not None else "", mt.get("unit") or "", "", "", mt.get("provenance") or "", mt.get("evidence_quote") or ""])
    for dl in d.get("delays", []):
        w.writerow(["Delays", "", dl.get("activity") or "Needs Confirmation", "", "", dl.get("duration") or "", dl.get("cause") or "", f"{dl.get('action') or ''} {dl.get('follow_up') or ''}".strip(), dl.get("provenance") or "", dl.get("evidence_quote") or ""])
    for i in d.get("issues", []):
        w.writerow(["Issues", "", i.get("observation") or "", i.get("location") or "", "", i.get("duration") or "", i.get("responsible") or "", i.get("action") or "", i.get("provenance") or "", i.get("evidence_quote") or ""])
    for n in d.get("next_steps", []):
        w.writerow(["Next-Day Plan", "", n.get("planned_activity") or "", "", "", "", "", n.get("dependency") or "", n.get("provenance") or "", n.get("evidence_quote") or ""])
    return buf.getvalue()


# ==============================================================================
# 11. SIDEBAR (B03 HIGH CONTRAST + B04 SINGLE SHARED STATE)
# ==============================================================================
def render_sidebar() -> None:
    cur = st.session_state["current_screen"]
    with st.sidebar:
        st.markdown(
            f"""
            <div style="padding:0.2rem 0 0.7rem 0; border-bottom:1px solid rgba(255,255,255,0.2); margin-bottom:0.65rem;">
                <div style="font-size:1.15rem; font-weight:800; color:#F8FAFC; line-height:1.3;">🏗 {SHORT_NAME}</div>
                <div style="font-size:0.85rem; color:#CBD5E1; margin-top:0.2rem;">Daily Progress Reports</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown('<div style="font-size:0.72rem; font-weight:700; color:#94A3B8; letter-spacing:0.06em; margin-bottom:0.25rem;">REPORT WORKFLOW</div>', unsafe_allow_html=True)
        for idx, step in enumerate(WORKFLOW_STEPS, 1):
            is_act = (cur == step)
            if st.button(f"{VIEW_ICONS.get(step, '')} {idx}. {step}", type="primary" if is_act else "secondary", width="stretch", key=f"sb_wf_{step}"):
                if not is_act:
                    navigate_to(step)
                    st.rerun()

        st.markdown("---")
        st.markdown('<div style="font-size:0.72rem; font-weight:700; color:#94A3B8; letter-spacing:0.06em; margin-bottom:0.25rem;">WORKSPACE</div>', unsafe_allow_html=True)
        for u_view, icon in [(v, VIEW_ICONS[v]) for v in ("Dashboard", "Report History", "Settings")]:
            is_act = (cur == u_view)
            if st.button(f"{icon} {u_view}", type="primary" if is_act else "secondary", width="stretch", key=f"sb_util_{u_view}"):
                if not is_act:
                    navigate_to(u_view)
                    st.rerun()

        st.markdown("---")
        api_ok = bool(get_groq_api_key())
        st.markdown(
            f'<div style="font-size:0.78rem; color:#E2E8F0; line-height:1.5;">'
            f'<b>API Status:</b> {"Live Groq Ready" if api_ok else "Offline / Demo Mode"}<br>'
            f'<b>Report ID:</b> {html.escape(str(st.session_state["project_meta"].get("report_no", "")))}<br>'
            f'<b>Revision:</b> Rev {st.session_state.get("revision_no", 1)}'
            f'</div>',
            unsafe_allow_html=True,
        )


def render_top_header_and_progress() -> None:
    """One clean branded header and ONE single synced 5-step progress indicator (B04)."""
    # Always verify content hash integrity before drawing status badge (B01)
    invalidate_approval_if_changed("Edits detected since last approval.")
    approved_now = is_currently_approved()
    status_lbl = "Approved" if approved_now else st.session_state["approval_status"]
    cur = st.session_state["current_screen"]

    st.markdown(
        f"""
        <div class="app-header">
            <div>
                <div class="app-brand"><span class="brand-full">🏗 {BRAND_NAME}</span><span class="brand-short">🏗 {SHORT_NAME}</span></div>
                <div class="app-sub">{APP_TAGLINE}</div>
            </div>
            <div style="display:flex; flex-wrap:wrap; gap:0.4rem; align-items:center;">
                {origin_badge_html(st.session_state.get("data_origin", ""))}
                {status_badge_html(status_lbl)}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if st.session_state.get("approval_reset_notice"):
        st.warning(f"⚠️ {st.session_state['approval_reset_notice']}")

    # Show single 5-step progress strip on workflow screens only (no duplicate nav bars!)
    if cur in WORKFLOW_STEPS:
        cur_idx = WORKFLOW_STEPS.index(cur)
        nodes = []
        for idx, name in enumerate(WORKFLOW_STEPS):
            if idx == cur_idx:
                cls = "active"
            elif approved_now or idx < cur_idx:
                cls = "done"
            else:
                cls = ""
            nodes.append(f'<div class="step-node {cls}">{VIEW_ICONS.get(name, "")} {idx + 1}. {name}</div>')
        st.markdown(f'<div class="step-track">{"".join(nodes)}</div>', unsafe_allow_html=True)

    st.markdown(
        '<div class="disclaimer-bar"><b>Accountability notice:</b> AI organizes reported site facts — the responsible engineer verifies and approves every report. Unstated facts stay blank or <i>Needs Confirmation</i>. Not a structural, safety, or contractual certification.</div>',
        unsafe_allow_html=True,
    )


# ==============================================================================
# 12. FIVE-SCREEN SIMPLIFIED WORKFLOW
# ==============================================================================
def render_screen1_project_details() -> None:
    """Screen 1: Required Project Details with strict B02 validation blocking Next."""
    st.markdown('<div class="card"><div class="card-title">🏗 Project Information</div><div style="font-size:0.86rem;color:#CBD5E1;">Enter required report header details before capturing site updates.</div></div>', unsafe_allow_html=True)

    meta = st.session_state["project_meta"]
    errs = validate_header_fields(meta) if st.session_state.get("show_header_errors") else {}

    c1, c2 = st.columns(2)
    with c1:
        p_name = st.text_input("🏗 Project Name *", value=meta["project_name"], placeholder="e.g., Aspire Commercial Plaza", key="hdr_proj_name")
        if "project_name" in errs and not p_name.strip():
            st.markdown(f'<div class="field-err">{html.escape(errs["project_name"])}</div>', unsafe_allow_html=True)

        s_loc = st.text_input("📍 Site Location *", value=meta["site_location"], placeholder="e.g., Block A, Gulberg III, Lahore", key="hdr_site_loc")
        if "site_location" in errs and not s_loc.strip():
            st.markdown(f'<div class="field-err">{html.escape(errs["site_location"])}</div>', unsafe_allow_html=True)

        prep_by = st.text_input("👤 Engineer Name (Prepared By) *", value=meta["prepared_by"], placeholder="e.g., Engr. Ali Raza", key="hdr_prep_by")
        if "prepared_by" in errs and not prep_by.strip():
            st.markdown(f'<div class="field-err">{html.escape(errs["prepared_by"])}</div>', unsafe_allow_html=True)

    with c2:
        r_date = st.date_input("📅 Report Date *", value=meta["report_date"], key="hdr_rep_date")
        if "report_date" in errs:
            st.markdown(f'<div class="field-err">{html.escape(errs["report_date"])}</div>', unsafe_allow_html=True)

        default_no = make_report_no(r_date, 1) if isinstance(r_date, dt.date) else meta["report_no"]
        if r_date != meta["report_date"] and not st.session_state.get("hdr_rep_no_edited"):
            meta["report_no"] = default_no
        r_no = st.text_input("Report No (Auto-generated)", value=meta["report_no"] or default_no, key="hdr_rep_no")

        rev_by = st.text_input("Reviewed By (Optional)", value=meta["reviewed_by"], placeholder="e.g., Resident Engineer / PM", key="hdr_rev_by")

    weather = st.text_input("Weather / Site Conditions (Optional)", value=meta["weather"], placeholder="Leave blank if unknown (displays 'Not Reported')", key="hdr_weather")

    # Save live and immediately check B01 approval invalidation
    meta.update({
        "project_name": p_name,
        "site_location": s_loc,
        "report_date": r_date,
        "report_no": r_no.strip() or default_no,
        "prepared_by": prep_by,
        "reviewed_by": rev_by,
        "weather": weather,
    })
    if invalidate_approval_if_changed("Project header updated."):
        st.rerun()

    st.write("")
    b1, b2 = st.columns([1.4, 1.0])
    with b1:
        if st.button("🎙 Next: Capture Voice & Photos →", type="primary", width="stretch", key="s1_next"):
            live_errs = validate_header_fields(meta)
            if live_errs:
                st.session_state["show_header_errors"] = True
                st.error("Please fill all required fields marked with (*) before continuing.")
                st.rerun()
            else:
                st.session_state["show_header_errors"] = False
                navigate_to("Capture")
                st.rerun()
    with b2:
        if st.button("🧪 Load Demo Sample", type="secondary", width="stretch", key="s1_demo"):
            load_demo_preset("audit_demo")
            navigate_to("AI Draft")
            st.rerun()



def compress_image_bytes(raw: bytes, max_width: int = 1280, quality: int = 82) -> bytes:
    """Normalize uploaded evidence to a compact JPEG for vision/PDF processing."""
    with Image.open(io.BytesIO(raw)) as im:
        im = im.convert("RGB")
        if im.width > max_width:
            h = max(1, int(im.height * max_width / im.width))
            im = im.resize((max_width, h), Image.Resampling.LANCZOS)
        buf = io.BytesIO()
        im.save(buf, format="JPEG", quality=quality, optimize=True)
        return buf.getvalue()


def analyze_photo_with_groq(photo: Dict[str, Any]) -> Dict[str, Any]:
    """E04: Groq Vision description of a site photo — professional ENGLISH only."""
    key = get_groq_api_key()
    if not key:
        return {"ok": False, "error": "GROQ API Key missing - image analysis cannot run. Add GROQ_API_KEY in Streamlit secrets or Settings."}
    if not GROQ_SDK_AVAILABLE:
        return {"ok": False, "error": "Groq SDK is not installed."}
    try:
        image_bytes = compress_image_bytes(photo["bytes"], max_width=1024, quality=80)
    except Exception as exc:
        return {"ok": False, "error": f"Could not prepare image: {exc}"}
    encoded = base64.b64encode(image_bytes).decode("ascii")
    image_part = {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{encoded}"}}
    user_text = "Describe this construction site photo for the Daily Progress Report. English bullet points only."
    try:
        client = Groq(api_key=key, timeout=60.0)
    except Exception as exc:
        return {"ok": False, "error": f"Could not initialize Groq client: {exc}"}

    errors: List[str] = []
    for model in VISION_MODELS:
        # Attempt 1: exact instruction as system message.
        # Attempt 2: some vision models reject a system message next to an image,
        #            so the same exact instruction is sent inside the user turn.
        message_variants = [
            [{"role": "system", "content": VISION_SYSTEM_PROMPT},
             {"role": "user", "content": [{"type": "text", "text": user_text}, image_part]}],
            [{"role": "user", "content": [{"type": "text", "text": VISION_SYSTEM_PROMPT + "\n\n" + user_text}, image_part]}],
        ]
        for messages in message_variants:
            try:
                response = client.chat.completions.create(model=model, messages=messages, temperature=0.1, max_tokens=VISION_MAX_TOKENS)
                desc = (response.choices[0].message.content or "").strip()
                # Strip any reasoning block the model may emit before its answer.
                desc = re.sub(r"<think>.*?</think>", "", desc, flags=re.DOTALL | re.IGNORECASE)
                desc = re.sub(r"^.*?</think>", "", desc, flags=re.DOTALL | re.IGNORECASE).strip()
                if desc:
                    log_event("vision", "success", f"Described {photo.get('id')} ({len(desc)} chars).", model=model)
                    return {"ok": True, "description": desc, "model": model}
                errors.append(f"{model}: empty response")
            except Exception as exc:
                code = _get_status_code(exc)
                errors.append(f"{model}: {str(exc)[:160]}")
                if code in (401, 403):
                    return {"ok": False, "error": f"Vision analysis failed (API key rejected): {exc}"}
                if code == 404 or "decommissioned" in str(exc).lower() or "does not exist" in str(exc).lower():
                    break  # model retired / unavailable -> next model
    log_event("vision", "failed", " | ".join(errors)[:300])
    return {"ok": False, "error": (
        f"Vision analysis failed ({VISION_MODEL}): " + " | ".join(errors[-2:])
        + " — Please type the description manually below. The photo stays attached to the DPR."
    )}


def _ffmpeg_path() -> Optional[str]:
    """Return an ffmpeg binary if the host has one (e.g. packages.txt -> ffmpeg on Streamlit Cloud)."""
    import shutil
    return shutil.which("ffmpeg")


def _write_temp_video(video_bytes: bytes, filename: str) -> str:
    with tempfile.NamedTemporaryFile(suffix=Path(filename).suffix or ".mp4", delete=False) as f:
        f.write(video_bytes)
        return f.name


def _safe_unlink(path: Optional[str]) -> None:
    if not path:
        return
    try:
        os.unlink(path)
    except OSError as exc:
        log_event("video", "temp_cleanup", str(exc)[:120])


def transcribe_video_audio(video_bytes: bytes, filename: str) -> Dict[str, Any]:
    """
    E03: Video speech -> ENGLISH via the SAME transcribe_audio() translation path as voice.
    No MoviePy/OpenCV needed. Strategy:
      1) ffmpeg binary available -> extract 16 kHz mono MP3 audio, translate.
      2) else MP4/MOV/WEBM <= 25 MB -> send the container directly to Whisper.
      3) else -> clear message asking for a separate voice note.
    """
    api_key = get_groq_api_key()
    if not api_key:
        return {"ok": False, "error": "GROQ API Key missing - translation cannot run."}
    ext = Path(filename or "video.mp4").suffix.lower().lstrip(".") or "mp4"
    lang = st.session_state.get("selected_language", "Auto-Detect")

    ffmpeg = _ffmpeg_path()
    if ffmpeg:
        import subprocess
        temp_in, temp_out = None, None
        try:
            temp_in = _write_temp_video(video_bytes, filename)
            with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as af:
                temp_out = af.name
            proc = subprocess.run(
                [ffmpeg, "-y", "-loglevel", "error", "-i", temp_in, "-vn", "-ac", "1", "-ar", "16000", "-b:a", "48k", temp_out],
                capture_output=True, timeout=180,
            )
            audio = Path(temp_out).read_bytes() if Path(temp_out).exists() else b""
            if proc.returncode == 0 and len(audio) >= 1000:
                return transcribe_audio(audio, "video_audio.mp3", lang, api_key, TRANSLATION_WHISPER_MODEL, min_bytes=1000)
            err = proc.stderr.decode("utf-8", "ignore").strip()[:200]
            if "does not contain any stream" in err or "matches no streams" in err or (proc.returncode == 0 and len(audio) < 1000):
                return {"ok": False, "error": "This video has no usable audio track. Please record a separate voice note in the Voice section."}
            log_event("video", "ffmpeg_failed", err)  # fall through to direct upload below
        except Exception as exc:
            log_event("video", "ffmpeg_error", str(exc)[:180])
        finally:
            _safe_unlink(temp_in)
            _safe_unlink(temp_out)

    # Direct path: Groq Whisper accepts mp4 / webm containers. MOV shares the MP4 (ISO BMFF) format.
    if ext in ("mp4", "mov", "webm", "m4a"):
        if len(video_bytes) > MAX_AUDIO_BYTES:
            return {"ok": False, "error": (
                f"Video is {len(video_bytes)/(1024*1024):.1f} MB. Without ffmpeg on the server, video speech can only be "
                f"translated for clips up to {MAX_AUDIO_MB} MB. Please upload a shorter clip, or record a separate voice note."
            )}
        send_name = "video_audio." + ("mp4" if ext == "mov" else ext)
        res = transcribe_audio(video_bytes, send_name, lang, api_key, TRANSLATION_WHISPER_MODEL, allowed_exts=WHISPER_DIRECT_EXTS, min_bytes=1000)
        if not res["ok"]:
            res["error"] = res["error"] + " — If this keeps failing, please record a separate voice note in the Voice section."
        return res
    return {"ok": False, "error": (
        f"Audio cannot be extracted from '.{ext}' videos on this server (no ffmpeg). "
        "Please upload MP4/MOV/WEBM, or record a separate voice note in the Voice section."
    )}


def extract_video_keyframes(video_bytes: bytes, filename: str) -> Tuple[List[bytes], Optional[str]]:
    """E03: Representative frames at 10%, 50% and 90% of the video. Returns (frames, error_message)."""
    frames: List[bytes] = []
    ffmpeg = _ffmpeg_path()
    temp_path = None
    try:
        temp_path = _write_temp_video(video_bytes, filename)
        if ffmpeg:
            import subprocess
            duration = None
            probe = subprocess.run([ffmpeg, "-i", temp_path], capture_output=True, timeout=60)
            m = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", probe.stderr.decode("utf-8", "ignore"))
            if m:
                duration = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))
            if duration and duration > 0:
                for pct in (0.10, 0.50, 0.90):
                    out = subprocess.run(
                        [ffmpeg, "-loglevel", "error", "-ss", f"{duration * pct:.2f}", "-i", temp_path,
                         "-frames:v", "1", "-f", "image2", "-vcodec", "mjpeg", "-q:v", "4", "pipe:1"],
                        capture_output=True, timeout=60,
                    )
                    if out.returncode == 0 and out.stdout:
                        frames.append(compress_image_bytes(out.stdout))
            if frames:
                return frames, None
        try:
            import cv2  # optional — only used if already installed on the host
        except Exception:
            cv2 = None
        if cv2 is not None:
            cap = cv2.VideoCapture(temp_path)
            count = cap.get(cv2.CAP_PROP_FRAME_COUNT)
            fps = cap.get(cv2.CAP_PROP_FPS)
            if count > 0 and fps > 0:
                for pct in (0.10, 0.50, 0.90):
                    cap.set(cv2.CAP_PROP_POS_MSEC, (count / fps) * pct * 1000)
                    ok, frame = cap.read()
                    if ok:
                        ok2, encoded = cv2.imencode(".jpg", frame, [int(cv2.IMWRITE_JPEG_QUALITY), 82])
                        if ok2:
                            frames.append(encoded.tobytes())
            cap.release()
            if frames:
                return frames, None
        if not ffmpeg and cv2 is None:
            return [], ("Frame extraction needs ffmpeg on the server (add a packages.txt file containing 'ffmpeg' "
                        "on Streamlit Cloud). Meanwhile, take screenshots of the video and add them as Site Photos.")
        return [], "Could not read frames from this video format. Please add screenshots as Site Photos instead."
    except Exception as exc:
        log_event("video", "frame_extract_error", str(exc)[:180])
        return [], f"Frame extraction failed: {exc}. Please add screenshots as Site Photos instead."
    finally:
        _safe_unlink(temp_path)


AUDIO_MIME = {"webm": "audio/webm", "mp3": "audio/mpeg", "m4a": "audio/mp4", "wav": "audio/wav", "ogg": "audio/ogg", "flac": "audio/flac"}


def is_apple_mobile_browser() -> bool:
    """True on iPhone / iPad Safari (they cannot play WebM audio)."""
    try:
        ua = str(st.context.headers.get("User-Agent", "") or "")
    except Exception as exc:
        log_event("audio", "ua_unavailable", str(exc)[:120])
        return False
    return bool(re.search(r"iPhone|iPad|iPod", ua)) or ("Macintosh" in ua and "Mobile" in ua)


def render_audio_player(audio_bytes: bytes, filename: str) -> None:
    """A01: Play the recording where possible; never let playback block translation."""
    size_kb = len(audio_bytes or b"") / 1024
    unsupported_msg = f"Recording attached ({size_kb:.0f} KB) - playback not supported on this device"
    ext = Path(filename or "recorded_note.webm").suffix.lower().lstrip(".") or "webm"
    if ext == "webm" and is_apple_mobile_browser():
        st.info(unsupported_msg)
        return
    try:
        st.audio(audio_bytes, format="audio/webm" if ext == "webm" else AUDIO_MIME.get(ext, f"audio/{ext}"))
        st.caption(f"Attached: {filename} ({size_kb:.0f} KB)")
    except Exception as exc:
        log_event("audio", "player_failed", str(exc)[:120])
        st.info(unsupported_msg)


REMOVED_MSG = "Removed. You can upload again."


def _forget_photo_widgets(photo_id: str) -> None:
    """Drop cached widget values that belong to one photo only."""
    for wk in [k for k in list(st.session_state.keys()) if isinstance(k, str) and (
            k in (f"photo_desc_{photo_id}", f"photo_caption_{photo_id}", f"photo_activity_{photo_id}", f"photo_ai_{photo_id}")
            or k.startswith((f"ph_link_{photo_id}_", f"ph_cap_{photo_id}_", f"ph_dt_{photo_id}_", f"ph_sugg_{photo_id}_")))]:
        st.session_state.pop(wk, None)


def remove_photo(photo_id: str) -> None:
    """Remove ONE photo (with its AI description and activity link); other photos untouched."""
    st.session_state["photos"] = [p for p in st.session_state["photos"] if p.get("id") != photo_id]
    _forget_photo_widgets(photo_id)
    st.session_state["photo_reset_counter"] = int(st.session_state.get("photo_reset_counter", 0)) + 1
    invalidate_approval_if_changed("Photo removed.")
    st.session_state["flash_msg"] = REMOVED_MSG


def remove_all_photos() -> None:
    for p in list(st.session_state["photos"]):
        _forget_photo_widgets(p.get("id", ""))
    st.session_state["photos"] = []
    st.session_state["photo_reset_counter"] = int(st.session_state.get("photo_reset_counter", 0)) + 1
    invalidate_approval_if_changed("All photos removed.")
    st.session_state["flash_msg"] = REMOVED_MSG


def next_photo_id() -> str:
    """Unique photo ID even after removals (avoids duplicate widget keys)."""
    nums = []
    for p in st.session_state.get("photos", []):
        m = re.match(r"PH-(\d+)$", str(p.get("id", "")))
        if m:
            nums.append(int(m.group(1)))
    return f"PH-{(max(nums) + 1) if nums else 1:02d}"


def _widget_default(key: str, value: str) -> str:
    """Avoid Streamlit's 'default value + Session State API' warning when we pre-set a widget key."""
    return "" if key in st.session_state else (value or "")


def get_voice_english_text() -> str:
    """Voice English translation (possibly user-corrected)."""
    return (st.session_state.get("corrected_transcript") or st.session_state.get("original_transcript") or "").strip()


def build_combined_evidence_context() -> str:
    """
    E05: Combined = Voice English Text + Video English Text + Photo English Descriptions + Typed Notes.
    Each segment is tagged with its source so every extracted fact keeps provenance.
    """
    parts = []
    voice = get_voice_english_text()
    if voice:
        parts.append(f"[Voice]\n{voice}")
    video = (st.session_state.get("video_transcript") or "").strip()
    if video:
        parts.append(f"[Video]\n{video}")
    for photo in st.session_state.get("photos", []):
        desc = (photo.get("ai_description") or "").strip()
        caption = (photo.get("caption") or "").strip()
        if desc or caption:
            act = photo.get("activity_id", UNASSIGNED_ID)
            body = desc
            if caption:
                body = (body + "\n" if body else "") + f"Supervisor note: {caption}"
            parts.append(f"[Photo] ({photo.get('id')}: {photo.get('filename','photo')} | Activity: {act})\n{body}")
    notes = (st.session_state.get("typed_site_notes") or "").strip()
    if notes:
        parts.append(f"[Typed]\n{notes}")
    return "\n\n".join(parts)


def render_screen2_capture() -> None:
    """Screen 2: Voice Record/Upload (strict 25 MB limit B05), Photos, and Typed Fallback."""
    st.markdown('<div class="card"><div class="card-title">🎙 Capture Field Update</div><div style="font-size:0.86rem;color:#CBD5E1;">Record a voice note, upload audio (max 25 MB), add site photos or video, or type your update. Speak in any language — everything is converted to professional English for the DPR.</div></div>', unsafe_allow_html=True)

    if st.session_state.get("flash_msg"):
        st.success(st.session_state["flash_msg"])
        st.session_state["flash_msg"] = ""

    # Language selector
    lang_keys = list(LANGUAGES.keys())
    cur_lang = st.session_state["selected_language"]
    sel_lang = st.selectbox(
        "🌐 Spoken / Input Language",
        options=lang_keys,
        index=lang_keys.index(cur_lang) if cur_lang in lang_keys else 0,
        format_func=lambda k: f"{k} ({LANGUAGES[k]['native']}) — {LANGUAGES[k]['tier']}",
        key="cap_lang_sel",
        help="Not sent to the AI. Speech language is auto-detected and always translated to English.",
    )
    st.session_state["selected_language"] = sel_lang
    st.caption(OUTPUT_LANGUAGE_NOTE)
    if LANGUAGES[sel_lang]["tier"] == "Tier 2":
        st.info(f"{sel_lang}: auto-translation to English is best-effort — please check the English text below.")

    col_v, col_p = st.columns(2)

    # --- VOICE CAPTURE (F06 + B05) ---
    with col_v:
        st.markdown('<div class="card"><div class="card-title">🎙 Voice Note (Record or Upload)</div>', unsafe_allow_html=True)
        if MIC_RECORDER_AVAILABLE:
            try:
                rec = mic_recorder(
                    start_prompt="⏺ Start Recording",
                    stop_prompt="⏹ Stop Recording",
                    just_once=False,
                    use_container_width=True,
                    key=f"mic_rec_{st.session_state['mic_reset_counter']}",
                )
                if rec and isinstance(rec, dict) and rec.get("bytes"):
                    raw_rec = rec["bytes"]
                    if len(raw_rec) > MAX_AUDIO_BYTES:
                        st.error(f"Recording exceeds the {MAX_AUDIO_MB} MB limit.")
                    else:
                        fmt = rec.get("format") or "webm"
                        if st.session_state.get("audio_bytes") != raw_rec:
                            st.session_state["transcript"] = ""
                            st.session_state["original_transcript"] = ""
                            st.session_state["corrected_transcript"] = ""
                            st.session_state["transcript_source"] = ""
                            st.session_state.pop("capture_real_transcript", None)
                        st.session_state["audio_bytes"] = raw_rec
                        st.session_state["audio_filename"] = f"recorded_note.{fmt}"
                        st.session_state["audio_source"] = "recorded"
            except Exception as exc:
                st.error(f"Microphone recorder error: {exc}. Please upload an audio file or type below.")
        else:
            st.info("Live recording component unavailable. Use Audio Upload or Typed Input below.")

        st.markdown('<div class="audio-uploader-wrap">', unsafe_allow_html=True)
        up_audio = st.file_uploader(
            f"Upload Audio File (Max {MAX_AUDIO_MB} MB)",
            type=None,
            help=f"Allowed: {', '.join(e.upper() for e in ALLOWED_AUDIO_EXTS)}. Strictly capped at {MAX_AUDIO_MB} MB.",
            key=f"cap_audio_uploader_{st.session_state['mic_reset_counter']}",
        )
        st.markdown("</div>", unsafe_allow_html=True)

        if up_audio is not None:
            ext = Path(up_audio.name).suffix.lower().lstrip(".")
            raw_a = up_audio.getvalue()
            if ext not in ALLOWED_AUDIO_EXTS:
                st.error(f"Unsupported audio format '.{ext}'. Allowed: {', '.join(e.upper() for e in ALLOWED_AUDIO_EXTS)}.")
            elif len(raw_a) > MAX_AUDIO_BYTES:
                st.error(f"File size {len(raw_a)/(1024*1024):.1f} MB exceeds the {MAX_AUDIO_MB} MB limit. Please trim or compress the file.")
            else:
                if st.session_state.get("audio_bytes") != raw_a:
                    st.session_state["transcript"] = ""
                    st.session_state["original_transcript"] = ""
                    st.session_state["corrected_transcript"] = ""
                    st.session_state["transcript_source"] = ""
                    st.session_state.pop("capture_real_transcript", None)
                st.session_state["audio_bytes"] = raw_a
                st.session_state["audio_filename"] = up_audio.name
                st.session_state["audio_source"] = "upload"

        if st.session_state["audio_bytes"]:
            render_audio_player(st.session_state["audio_bytes"], st.session_state["audio_filename"])
            st.caption("Audio playback is available above. Click the button to get a real English translation from Groq Whisper.")
            ab1, ab2 = st.columns([1.6, 1.0])
            with ab1:
                if st.button("🌐 Translate to English", type="primary", width="stretch", disabled=st.session_state["is_processing"], key="btn_transcribe"):
                    if not get_groq_api_key():
                        st.error("GROQ API Key missing - translation cannot run. Add GROQ_API_KEY in Streamlit secrets or Settings.")
                        st.session_state["debug_transcription"] = {
                            "audio_size_kb": round(len(st.session_state["audio_bytes"])/1024, 1),
                            "audio_format": Path(st.session_state["audio_filename"]).suffix,
                            "language": st.session_state["selected_language"],
                            "model": TRANSLATION_WHISPER_MODEL,
                            "endpoint": "audio.translations",
                            "error": "GROQ API Key missing - translation cannot run",
                        }
                    elif len(st.session_state["audio_bytes"]) < MIN_VOICE_BYTES:
                        st.warning(MIN_VOICE_MSG)
                    else:
                        st.session_state["is_processing"] = True
                        with st.spinner("Listening and translating your voice to English..."):
                            res = transcribe_audio(
                                st.session_state["audio_bytes"],
                                st.session_state["audio_filename"],
                                st.session_state["selected_language"],
                                get_groq_api_key(),
                                TRANSLATION_WHISPER_MODEL,
                            )
                        st.session_state["is_processing"] = False
                        if res["ok"]:
                            st.session_state["transcript"] = res["text"]
                            st.session_state["original_transcript"] = res["text"]
                            st.session_state["corrected_transcript"] = res["text"]
                            st.session_state["transcript_source"] = "REAL GROQ"
                            st.session_state["normalized_transcript"] = normalize_transcript_helper(res["text"])
                            st.session_state["detected_language"] = res["language"]
                            st.session_state["transcript_confidence"] = res.get("confidence")
                            st.session_state["model_used_last"] = res.get("model_used", TRANSLATION_WHISPER_MODEL)
                            st.session_state["last_api_error"] = None
                            st.session_state["capture_real_transcript"] = res["text"]
                            st.session_state.pop("s3_edit_tr", None)
                            invalidate_approval_if_changed("New voice translation replaced previous text.")
                            st.success("Voice translated to English.")
                        else:
                            st.session_state["last_api_error"] = res["error"]
                            st.error(res["error"])
                            st.session_state["debug_transcription"] = {
                                "audio_size_kb": round(len(st.session_state["audio_bytes"])/1024, 1),
                                "audio_format": Path(st.session_state["audio_filename"]).suffix,
                                "language": st.session_state["selected_language"],
                                "model": TRANSLATION_WHISPER_MODEL,
                                "endpoint": "audio.translations",
                                "error": res["error"],
                            }
            if st.session_state.get("transcript"):
                st.markdown('<span class="badge b-live" style="background:#DBEAFE;color:#1E3A8A;border:1px solid #93C5FD;">🌐 Translated to English</span>', unsafe_allow_html=True)
                edited_voice = st.text_area("English Translation (Auto)", value=_widget_default("capture_real_transcript", st.session_state["transcript"]), height=110, key="capture_real_transcript",
                                            help="Edit if any word is wrong. This English text goes into the DPR as [Voice].")
                if edited_voice != st.session_state["transcript"]:
                    st.session_state["transcript"] = edited_voice
                    st.session_state["original_transcript"] = edited_voice
                    st.session_state["corrected_transcript"] = edited_voice
                    st.session_state["transcript_source"] = "REAL GROQ (edited)"
                    invalidate_approval_if_changed("Voice English translation manually edited.")
            with ab2:
                if st.button("🗑 Remove Voice Note", type="secondary", width="stretch", key="btn_del_audio"):
                    st.session_state["audio_bytes"] = None
                    st.session_state["audio_filename"] = ""
                    st.session_state["transcript"] = ""
                    st.session_state["original_transcript"] = ""
                    st.session_state["corrected_transcript"] = ""
                    st.session_state["transcript_source"] = ""
                    st.session_state.pop("capture_real_transcript", None)
                    st.session_state.pop("s3_edit_tr", None)
                    st.session_state["mic_reset_counter"] += 1  # fresh recorder + uploader, re-record without refresh
                    invalidate_approval_if_changed("Voice note removed.")
                    st.session_state["flash_msg"] = REMOVED_MSG
                    st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

    # --- PHOTO CAPTURE (B07 stable photo entries) ---
    with col_p:
        st.markdown('<div class="card"><div class="card-title">📸 Site Photos (Gallery or Camera)</div>', unsafe_allow_html=True)
        st.markdown('<div class="photo-uploader-wrap">', unsafe_allow_html=True)
        up_imgs = st.file_uploader(
            f"Upload Site Photos (Max {MAX_IMAGE_MB} MB each)",
            accept_multiple_files=True,
            type=["jpg", "jpeg", "png", "webp"],
            key=f"cap_photo_uploader_{st.session_state['photo_reset_counter']}",
        )
        st.markdown("</div>", unsafe_allow_html=True)

        if up_imgs:
            existing = {p["filename"] for p in st.session_state["photos"]}
            added_any = False
            for f in up_imgs:
                ext = Path(f.name).suffix.lower().lstrip(".")
                if ext not in ALLOWED_IMAGE_EXTS:
                    st.warning(f"Skipped unsupported file '{f.name}'.")
                    continue
                if f.name in existing:
                    continue
                raw_i = f.getvalue()
                if len(raw_i) > MAX_IMAGE_BYTES:
                    st.warning(f"Skipped '{f.name}' ({len(raw_i)/(1024*1024):.1f} MB exceeds {MAX_IMAGE_MB} MB limit).")
                    continue
                try:
                    Image.open(io.BytesIO(raw_i)).verify()
                    pid = next_photo_id()
                    st.session_state["photos"].append({
                        "id": pid, "filename": f.name, "bytes": raw_i, "ext": ext,
                        "caption": "", "ai_description": "", "activity_id": UNASSIGNED_ID,
                        "capture_date": str(st.session_state["project_meta"]["report_date"]), "is_demo": False,
                    })
                    existing.add(f.name)
                    added_any = True
                except Exception:
                    st.error(f"Could not read '{f.name}' — file may be corrupt.")
            if added_any:
                invalidate_approval_if_changed("New photo(s) added.")

        with st.expander("📸 Take Photo with Camera (Mobile / Webcam)", expanded=False):
            cam = st.camera_input("📸 Camera", key=f"cap_cam_input_{st.session_state['photo_reset_counter']}")
            if cam is not None:
                raw_c = cam.getvalue()
                if not any(p["bytes"] == raw_c for p in st.session_state["photos"]):
                    pid = next_photo_id()
                    st.session_state["photos"].append({
                        "id": pid, "filename": f"camera_{dt.datetime.now().strftime('%H%M%S')}.jpg",
                        "bytes": raw_c, "ext": "jpg", "caption": "Captured via device camera", "ai_description": "",
                        "activity_id": UNASSIGNED_ID, "capture_date": str(st.session_state["project_meta"]["report_date"]), "is_demo": False,
                    })
                    invalidate_approval_if_changed("Camera photo added.")

        if st.session_state["photos"]:
            st.caption(f"{len(st.session_state['photos'])} photo(s) attached — link them to activities during Review.")
            pcols = st.columns(2)
            del_id = None
            for idx, p in enumerate(st.session_state["photos"]):
                with pcols[idx % 2]:
                    st.image(p["bytes"], caption=f"{p['id']}: {p['filename']}", width="stretch")
                    if st.button("🗑 Remove This Photo", key=f"del_photo_{p['id']}", width="stretch"):
                        del_id = p["id"]
            if del_id is not None:
                remove_photo(del_id)
                st.rerun()
            if len(st.session_state["photos"]) > 1:
                if st.button("🗑 Remove All Photos", key="del_all_photos", width="stretch"):
                    remove_all_photos()
                    st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)


    # --- PHOTO AI INTERPRETATION & DPR LINKING ---
    st.markdown('<div class="card"><div class="card-title">🔍 Photo Evidence Analysis</div><p>Analyze each site image with Groq Vision. The AI writes an English description of what is visible — confirm or correct it, then assign the photo to an activity.</p></div>', unsafe_allow_html=True)
    if st.session_state["photos"]:
        pending = [p for p in st.session_state["photos"] if not (p.get("ai_description") or "").strip()]
        if st.button(f"🤖 Analyze All Photos ({len(pending)} pending)", type="primary", width="stretch",
                     disabled=not pending, key="photo_ai_all"):
            if not get_groq_api_key():
                st.error("GROQ API Key missing - image analysis cannot run. Add GROQ_API_KEY in Streamlit secrets or Settings.")
            else:
                ok_n = 0
                prog = st.progress(0.0, text="Analyzing photos...")
                for n, ph in enumerate(pending, start=1):
                    r = analyze_photo_with_groq(ph)
                    if r["ok"]:
                        ph["ai_description"] = r["description"]
                        ph["ai_model"] = r["model"]
                        st.session_state[f"photo_desc_{ph['id']}"] = r["description"]
                        ok_n += 1
                    else:
                        st.error(f"{ph['id']}: {r['error']}")
                    prog.progress(n / len(pending), text=f"Analyzed {n}/{len(pending)}")
                if ok_n:
                    invalidate_approval_if_changed("Photo AI descriptions updated.")
                    st.success(f"{ok_n} photo description(s) ready — please confirm each one.")
        activity_rows = st.session_state.get("dpr_data", {}).get("activities", [])
        activity_options = [UNASSIGNED_ID] + [a.get("id") for a in activity_rows if a.get("id")]
        photo_cols = st.columns(3)
        for idx, photo in enumerate(st.session_state["photos"]):
            with photo_cols[idx % 3]:
                st.image(photo["bytes"], caption=photo.get("filename", photo.get("id")), width="stretch")
                if st.button("🤖 Analyze Photo", key=f"photo_ai_{photo['id']}", width="stretch"):
                    with st.spinner("Analyzing visible site evidence..."):
                        result = analyze_photo_with_groq(photo)
                    if result["ok"]:
                        photo["ai_description"] = result["description"]
                        photo["ai_model"] = result["model"]
                        st.session_state[f"photo_desc_{photo['id']}"] = result["description"]
                        invalidate_approval_if_changed("Photo AI description updated.")
                        st.success("AI description ready — please confirm.")
                    else:
                        st.error(result["error"])
                if photo.get("ai_description"):
                    st.markdown('<span class="badge" style="background:#FEF3C7;color:#92400E;border:1px solid #FCD34D;">🤖 AI Description (English) - Please Confirm</span>', unsafe_allow_html=True)
                photo["ai_description"] = st.text_area(
                    "AI description (English) — edit / confirm",
                    value=_widget_default(f"photo_desc_{photo['id']}", photo.get("ai_description", "")),
                    height=110,
                    key=f"photo_desc_{photo['id']}",
                )
                photo["caption"] = st.text_input(
                    "Photo caption / typed note",
                    value=photo.get("caption", ""),
                    key=f"photo_caption_{photo['id']}",
                )
                current = photo.get("activity_id", UNASSIGNED_ID)
                if current not in activity_options:
                    current = UNASSIGNED_ID
                photo["activity_id"] = st.selectbox(
                    "Assign to activity",
                    activity_options,
                    index=activity_options.index(current),
                    format_func=lambda x: "Unassigned" if x == UNASSIGNED_ID else next((f"{a.get('id')} — {a.get('activity') or 'Activity'}" for a in activity_rows if a.get("id") == x), x),
                    key=f"photo_activity_{photo['id']}",
                )
        if st.button("💾 Save Photo Evidence Changes", type="secondary", key="save_photo_evidence"):
            invalidate_approval_if_changed("Photo evidence edited.")
            st.success("Photo evidence saved.")
            st.rerun()
    else:
        st.info("Capture or upload site photos to analyze them here.")

    # --- VIDEO EVIDENCE (E03: speech -> English via the same translation function as voice) ---
    st.markdown(f'<div class="card"><div class="card-title">🎥 Site Video (Upload)</div><p>Upload a site video (MP4 / MOV / WEBM, max {MAX_VIDEO_MB} MB). Speech in the video is translated to English with the same engine as voice notes. On mobile, record a clip with your camera and select it from the gallery.</p></div>', unsafe_allow_html=True)
    try:
        video_file = st.file_uploader("🎥 Upload site video", type=ALLOWED_VIDEO_EXTS, key=f"video_evidence_uploader_{st.session_state['video_reset_counter']}")
        if video_file is not None:
            vb = video_file.getvalue()
            if len(vb) > MAX_VIDEO_BYTES:
                st.error(f"Video is {len(vb)/(1024*1024):.1f} MB, above the {MAX_VIDEO_MB} MB limit. Please compress it or upload a shorter clip.")
            elif st.session_state.get("video_bytes") != vb:
                st.session_state["video_transcript"] = ""
                st.session_state["video_frames"] = []
                st.session_state["video_frame_error"] = ""
                st.session_state.pop("video_transcript_edit", None)
                st.session_state["video_bytes"] = vb
                st.session_state["video_filename"] = video_file.name
        if st.session_state.get("video_bytes"):
            v_ext = Path(st.session_state.get("video_filename") or "v.mp4").suffix.lower().lstrip(".")
            try:
                st.video(st.session_state["video_bytes"], format=f"video/{'mp4' if v_ext in ('mp4', 'mov') else v_ext}")
            except Exception as exc:
                st.warning(f"Preview not available for this video format ({exc}). Translation and frames can still be tried.")
            if not _ffmpeg_path():
                st.caption(f"Server has no ffmpeg: MP4/MOV/WEBM up to {MAX_AUDIO_MB} MB are sent directly for English translation. "
                           "For bigger videos, record a separate voice note above.")
            vc1, vc2, vc3 = st.columns(3)
            with vc1:
                if st.button("🌐 Translate Video to English", type="primary", width="stretch", key="video_transcribe_btn"):
                    if not get_groq_api_key():
                        st.error("GROQ API Key missing - translation cannot run. Add GROQ_API_KEY in Streamlit secrets or Settings.")
                    else:
                        with st.spinner("Extracting video audio and translating to English..."):
                            vr = transcribe_video_audio(st.session_state["video_bytes"], st.session_state["video_filename"])
                        if vr["ok"]:
                            st.session_state["video_transcript"] = vr["text"]
                            st.session_state["video_transcript_edit"] = vr["text"]
                            invalidate_approval_if_changed("Video English translation updated.")
                            st.success("Video speech translated to English.")
                        else:
                            st.error(vr["error"])
            with vc2:
                if st.button("🖼️ Extract 3 Key Frames", width="stretch", key="video_frames_btn"):
                    with st.spinner("Extracting key frames..."):
                        frames, ferr = extract_video_keyframes(st.session_state["video_bytes"], st.session_state["video_filename"])
                    st.session_state["video_frames"] = frames
                    st.session_state["video_frame_error"] = ferr or ""
                    if frames:
                        st.success(f"Extracted {len(frames)} frame(s).")
            with vc3:
                if st.button("🗑 Remove Video", type="secondary", width="stretch", key="video_remove_btn"):
                    st.session_state["video_bytes"] = None
                    st.session_state["video_filename"] = ""
                    st.session_state["video_transcript"] = ""
                    st.session_state["video_frames"] = []
                    st.session_state["video_frame_error"] = ""
                    st.session_state.pop("video_transcript_edit", None)
                    st.session_state["video_reset_counter"] = int(st.session_state.get("video_reset_counter", 0)) + 1
                    invalidate_approval_if_changed("Video removed.")
                    st.session_state["flash_msg"] = REMOVED_MSG
                    st.rerun()
            if st.session_state.get("video_frame_error"):
                st.error(st.session_state["video_frame_error"])
            if st.session_state.get("video_transcript"):
                st.markdown('<span class="badge" style="background:#DBEAFE;color:#1E3A8A;border:1px solid #93C5FD;">🌐 Translated to English</span>', unsafe_allow_html=True)
                new_vt = st.text_area(
                    "Video — English Translation (Auto)", value=_widget_default("video_transcript_edit", st.session_state["video_transcript"]),
                    height=120, key="video_transcript_edit",
                    help="Edit if needed. This English text goes into the DPR as [Video].",
                )
                if new_vt != st.session_state["video_transcript"]:
                    st.session_state["video_transcript"] = new_vt
                    invalidate_approval_if_changed("Video English translation edited.")
            if st.session_state.get("video_frames"):
                fcols = st.columns(3)
                attached_sizes = {len(p.get("bytes") or b"") for p in st.session_state["photos"]}
                for fi, frame in enumerate(st.session_state["video_frames"]):
                    with fcols[fi % 3]:
                        st.image(frame, caption=f"Video key frame {fi+1}", width="stretch")
                        already = any(p.get("bytes") == frame for p in st.session_state["photos"]) if len(frame) in attached_sizes else False
                        if already:
                            st.caption("✅ Attached to DPR photos")
                        elif st.button("📎 Attach Frame as DPR Photo", width="stretch", key=f"attach_video_frame_{fi}"):
                            st.session_state["photos"].append({
                                "id": next_photo_id(), "filename": f"video_frame_{fi+1}.jpg",
                                "bytes": frame, "ext": "jpg", "caption": "Video key frame",
                                "ai_description": "", "activity_id": UNASSIGNED_ID,
                                "capture_date": str(st.session_state["project_meta"]["report_date"]), "is_demo": False,
                            })
                            invalidate_approval_if_changed("Video key frame attached.")
                            st.success("Frame attached to Photographic Record — analyze it in Photo Evidence Analysis.")
                            st.rerun()
    except Exception as exc:
        st.error(f"Video processing error: {exc}. The rest of the report is safe — you can record a separate voice note instead.")
        log_event("video", "ui_error", str(exc)[:180])
    with st.expander("Translation Debug Info", expanded=False):
        aud = st.session_state.get("audio_bytes")
        st.write(f"Audio received: {'Yes' if aud else 'No'}")
        st.write(f"Size: {len(aud)/1024:.1f} KB" if aud else "Size: 0 KB")
        st.write(f"Voice text source: {st.session_state.get('transcript_source') or 'NONE'}")
        dbg = st.session_state.get("debug_transcription", {})
        if dbg:
            st.json(dbg)
        st.write(f"Selected language (info only, not sent): {st.session_state.get('selected_language')}")
        st.write(f"Whisper endpoint: audio.translations (English output) | model: {TRANSLATION_WHISPER_MODEL}")
        st.write(f"ffmpeg on server: {'Yes' if _ffmpeg_path() else 'No'}")

    # --- TYPED FALLBACK ---
    st.markdown('<div class="card"><div class="card-title">📝 Typed Site Notes (Optional)</div><div style="font-size:0.84rem;color:#CBD5E1;">Notes are added to the DPR in English as [Typed].</div>', unsafe_allow_html=True)
    typed = st.text_area(
        "Typed Site Notes (any language)",
        value=_widget_default("cap_typed_text", st.session_state.get("typed_site_notes", "")),
        height=120,
        placeholder="Example: Block A second floor slab, 45 m³ concrete poured. 12 labourers, 2 masons, 1 concrete pump. Work stopped 2 hours due to rain.",
        key="cap_typed_text",
    )
    if typed.strip() != (st.session_state.get("typed_site_notes") or "").strip():
        st.session_state["typed_site_notes"] = typed.strip()
        invalidate_approval_if_changed("Typed site notes edited.")
    if is_rtl_text(typed):
        st.markdown(f'<div class="rtl-quote" dir="rtl">{html.escape(typed)}</div>', unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

    nb1, nb2 = st.columns([1.0, 1.4])
    with nb1:
        if st.button("← Back: Project Details", type="secondary", width="stretch", key="s2_back"):
            navigate_to("Project Details")
            st.rerun()
    with nb2:
        if st.button("📝 Next: AI Draft →", type="primary", width="stretch", key="s2_next"):
            st.session_state["typed_site_notes"] = typed.strip()
            if st.session_state["detected_language"] == "Not detected" and typed.strip():
                st.session_state["detected_language"] = st.session_state["selected_language"]
            navigate_to("AI Draft")
            st.rerun()


def render_screen3_ai_draft() -> None:
    """Screen 3: Concise AI Draft summary, live/fallback extraction, and collapsed verbatim transcript."""
    st.markdown('<div class="card"><div class="card-title">📝 AI Draft & Extraction</div><div style="font-size:0.86rem;color:#CBD5E1;">Review the English source text, extract structured facts in professional English, and resolve any missing-fact questions. Every fact is tagged [Voice] [Video] [Photo] or [Typed].</div></div>', unsafe_allow_html=True)

    if st.session_state.get("last_api_error"):
        st.warning(f"API Notice: {st.session_state['last_api_error']}")

    # Editable transcript collapsed neatly once extracted so field engineers see the summary first!
    has_data = any(st.session_state["dpr_data"].get(k) for k in ("activities", "manpower", "equipment", "delays"))
    with st.expander("Source Evidence (English) & Correction", expanded=not has_data):
        st.markdown('<span class="badge" style="background:#DBEAFE;color:#1E3A8A;border:1px solid #93C5FD;">🌐 Translated to English</span>', unsafe_allow_html=True)
        corr = st.text_area(
            "Voice — English Translation (Auto), editable",
            value=st.session_state["corrected_transcript"] or st.session_state["original_transcript"],
            height=130,
            key="s3_edit_tr",
        )
        if corr != st.session_state["corrected_transcript"]:
            st.session_state["corrected_transcript"] = corr
            st.session_state["transcript"] = corr
            invalidate_approval_if_changed("Transcript edited.")
        if is_rtl_text(corr):
            st.markdown(f'<div class="rtl-quote" dir="rtl">{html.escape(corr)}</div>', unsafe_allow_html=True)
        if st.session_state["original_transcript"] and st.session_state["original_transcript"] != corr:
            st.caption("Original English translation preserved for traceability.")
        combined_preview = build_combined_evidence_context()
        st.markdown("**Combined source sent to the AI** (Voice + Video + Photo + Typed):")
        if combined_preview:
            st.code(combined_preview, language=None)
        else:
            st.caption("No evidence yet — go back to Capture.")

    eb1, eb2 = st.columns([1.4, 1.0])
    with eb1:
        if st.button("📄 Generate Report (AI Extraction)", type="primary", width="stretch", disabled=st.session_state["is_processing"], key="btn_ext_ai"):
            txt = build_combined_evidence_context().strip()
            if not txt:
                st.warning("No source evidence yet. Record voice, add photos/video, or type an update.")
            else:
                st.session_state["combined_source_text"] = txt
                st.session_state["is_processing"] = True
                with st.spinner("Extracting structured facts via Groq Free AI..."):
                    res = extract_with_groq(txt, st.session_state["selected_language"], get_groq_api_key(), st.session_state["llm_model"])
                st.session_state["is_processing"] = False
                if res["ok"]:
                    st.session_state["dpr_data"] = res["data"]
                    st.session_state["data_origin"] = "live_ai"
                    st.session_state["model_used_last"] = res.get("model_used", "")
                    st.session_state["detected_language"] = res.get("detected_language", st.session_state["detected_language"])
                    if res.get("confidence"):
                        st.session_state["transcript_confidence"] = res["confidence"]
                    st.session_state["last_api_error"] = None
                    invalidate_approval_if_changed("Re-extracted report using Groq AI.")
                    st.success(f"Extracted with Live AI ({res.get('model_used')}).")
                else:
                    st.session_state["last_api_error"] = res["error"]
                    st.session_state["dpr_data"] = fallback_extractor(txt)
                    st.session_state["data_origin"] = "fallback"
                    st.session_state["model_used_last"] = "Rule-Based Fallback"
                    invalidate_approval_if_changed("Re-extracted report using Rule-Based Fallback.")
                    st.warning(f"{res['error']} — Draft generated via Rule-Based Fallback.")
                st.session_state["validation_flags"] = validate_report(st.session_state["project_meta"], st.session_state["dpr_data"], st.session_state["photos"])
                st.rerun()
    with eb2:
        if st.button("🧮 Use Rule-Based Fallback (Offline)", type="secondary", width="stretch", key="btn_ext_fb"):
            txt = build_combined_evidence_context().strip()
            if not txt:
                st.warning("No source evidence yet. Type an update or add evidence first.")
            else:
                st.session_state["combined_source_text"] = txt
                st.session_state["dpr_data"] = fallback_extractor(txt)
                st.session_state["data_origin"] = "fallback"
                st.session_state["model_used_last"] = "Rule-Based Fallback"
                st.session_state["last_api_error"] = None
                invalidate_approval_if_changed("Re-extracted via offline fallback.")
                st.session_state["validation_flags"] = validate_report(st.session_state["project_meta"], st.session_state["dpr_data"], st.session_state["photos"])
                st.success("Offline fallback extraction complete.")
                st.rerun()

    # Compact English-Normalized Draft Summary
    d = st.session_state["dpr_data"]
    flags = validate_report(st.session_state["project_meta"], d, st.session_state["photos"])
    st.session_state["validation_flags"] = flags

    if has_data:
        c1, c2 = st.columns(2)
        with c1:
            st.markdown('<div class="card"><div class="card-title">🏗 Activities & Quantities</div>', unsafe_allow_html=True)
            for a in d.get("activities", []):
                q_s = f"{a['quantity']:g} {a.get('unit') or ''}".strip() if a.get("quantity") is not None else MISSING_LABEL
                st.markdown(f"**{safe_esc(a.get('activity'), MISSING_LABEL)}** — `{q_s}` `{safe_esc(a.get('provenance'), '[?]')}`  \nLocation: {safe_esc(a.get('location'), MISSING_LABEL)}")
                if a.get("evidence_quote"):
                    st.markdown(render_quote_html(a["evidence_quote"]), unsafe_allow_html=True)
            if not d.get("activities"):
                st.caption("None extracted.")
            st.markdown("</div>", unsafe_allow_html=True)

            st.markdown('<div class="card"><div class="card-title">👷 Manpower & Labour</div>', unsafe_allow_html=True)
            for m in d.get("manpower", []):
                st.markdown(f"- **{safe_esc(m.get('trade'))}**: {safe_esc(m.get('headcount'), MISSING_LABEL)} `{safe_esc(m.get('provenance'), '[?]')}`")
            if not d.get("manpower"):
                st.caption("Not Reported.")
            st.markdown("</div>", unsafe_allow_html=True)

        with c2:
            st.markdown('<div class="card"><div class="card-title">🧱 Equipment</div>', unsafe_allow_html=True)
            for e in d.get("equipment", []):
                st.markdown(f"- **{safe_esc(e.get('type'))}**: {safe_esc(e.get('count'), MISSING_LABEL)} ({safe_esc(e.get('status'), 'Reported')}) `{safe_esc(e.get('provenance'), '[?]')}`")
            if not d.get("equipment"):
                st.caption("Not Reported.")
            st.markdown("</div>", unsafe_allow_html=True)

            st.markdown('<div class="card"><div class="card-title">⚠ Delays</div>', unsafe_allow_html=True)
            for dl in d.get("delays", []):
                st.markdown(f"- `{safe_esc(dl.get('provenance'), '[?]')}` **Cause:** {safe_esc(dl.get('cause'), MISSING_LABEL)} | **Duration:** `{safe_esc(dl.get('duration'), MISSING_LABEL)}` | **Activity:** {safe_esc(dl.get('activity'), MISSING_LABEL)}")
                if dl.get("evidence_quote"):
                    st.markdown(render_quote_html(dl["evidence_quote"]), unsafe_allow_html=True)
            if not d.get("delays"):
                st.caption("No delays reported.")
            st.markdown("</div>", unsafe_allow_html=True)

    # F03: Bounded Missing-Fact Clarification (max 3 rounds, Required only)
    req_missing = [f for f in flags if f["required"] and f["type"] in {"Missing", "Unit Mismatch"} and not f["field"].startswith("Header:")]
    if req_missing:
        st.markdown(f"#### Clarification Questions (Round {st.session_state['clarification_round']}/{MAX_CLARIFICATION_ROUNDS})")
        if st.session_state["clarification_round"] < MAX_CLARIFICATION_ROUNDS:
            with st.form(f"clar_form_{st.session_state['clarification_round']}"):
                answers: Dict[str, str] = {}
                for fl in req_missing[:5]:
                    answers[fl["id"]] = st.text_input(
                        f"[Required] {fl['field']}: {fl['message']}",
                        placeholder="Enter confirmed fact (leave blank if unknown)...",
                        key=f"clar_in_{fl['id']}_{st.session_state['clarification_round']}",
                    )
                if st.form_submit_button("Apply Confirmed Answers", type="primary", width="stretch"):
                    updated = 0
                    for fl in req_missing[:5]:
                        ans = (answers.get(fl["id"]) or "").strip()
                        if not ans:
                            continue
                        idx = fl.get("row_idx", -1)
                        tk = fl.get("target_kind", "")
                        if tk == "activity_loc" and 0 <= idx < len(d["activities"]):
                            d["activities"][idx]["location"] = ans
                            d["activities"][idx]["provenance"] = "User-Edited"
                            updated += 1
                        elif tk == "activity_unit" and 0 <= idx < len(d["activities"]):
                            d["activities"][idx]["unit"] = normalize_unit_display(ans)
                            d["activities"][idx]["provenance"] = "User-Edited"
                            updated += 1
                        elif tk == "activity_qty" and 0 <= idx < len(d["activities"]):
                            num = _safe_nonneg_float(re.sub(r"[^0-9.]", "", ans))
                            if num is not None:
                                d["activities"][idx]["quantity"] = num
                                d["activities"][idx]["provenance"] = "User-Edited"
                                updated += 1
                        elif tk == "delay_activity" and 0 <= idx < len(d["delays"]):
                            d["delays"][idx]["activity"] = ans
                            d["delays"][idx]["provenance"] = "User-Edited"
                            updated += 1
                        elif tk == "delay_duration" and 0 <= idx < len(d["delays"]):
                            d["delays"][idx]["duration"] = normalize_duration_en(ans)
                            d["delays"][idx]["provenance"] = "User-Edited"
                            updated += 1
                        elif tk == "delay_cause" and 0 <= idx < len(d["delays"]):
                            d["delays"][idx]["cause"] = ans
                            d["delays"][idx]["provenance"] = "User-Edited"
                            updated += 1
                    st.session_state["clarification_round"] += 1
                    if updated:
                        invalidate_approval_if_changed("Clarification answers applied.")
                    st.session_state["validation_flags"] = validate_report(st.session_state["project_meta"], d, st.session_state["photos"])
                    st.success(f"Applied {updated} confirmed answer(s).")
                    st.rerun()
        else:
            st.info("Maximum 3 clarification rounds reached. Edit any remaining fields directly in Review.")

    nb1, nb2 = st.columns([1.0, 1.4])
    with nb1:
        if st.button("← Back: Capture", type="secondary", width="stretch", key="s3_back"):
            navigate_to("Capture")
            st.rerun()
    with nb2:
        if st.button("✅ Next: Review & Approve →", type="primary", width="stretch", key="s3_next"):
            navigate_to("Review")
            st.rerun()


def _to_df(rows: List[Dict[str, Any]], cols: List[str], float_cols: Optional[List[str]] = None, int_cols: Optional[List[str]] = None) -> pd.DataFrame:
    float_cols = float_cols or []
    int_cols = int_cols or []
    if not rows:
        data = {c: pd.Series(dtype="float64" if c in float_cols else ("Int64" if c in int_cols else "object")) for c in cols}
        return pd.DataFrame(data)
    df = pd.DataFrame([{c: r.get(c) for c in cols} for r in rows])
    for c in float_cols:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    for c in int_cols:
        df[c] = pd.to_numeric(df[c], errors="coerce").astype("Int64")
    return df


def _from_df(df: pd.DataFrame, int_cols: Optional[List[str]] = None, float_cols: Optional[List[str]] = None, is_activity: bool = False) -> List[Dict[str, Any]]:
    int_cols = int_cols or []
    float_cols = float_cols or []
    out: List[Dict[str, Any]] = []
    for rec in df.to_dict(orient="records"):
        clean: Dict[str, Any] = {}
        has_val = False
        for k, v in rec.items():
            try:
                is_na = bool(pd.isna(v))
            except Exception:
                is_na = False
            if v is None or is_na or str(v).strip() in {"", "nan", "None", "<NA>"}:
                clean[k] = None
            elif k in int_cols:
                clean[k] = _safe_nonneg_int(v)
                if clean[k] is not None:
                    has_val = True
            elif k in float_cols:
                clean[k] = _safe_nonneg_float(v)
                if clean[k] is not None:
                    has_val = True
            else:
                clean[k] = str(v).strip()
                if k not in {"provenance", "status", "id"}:
                    has_val = True
        if has_val:
            if not clean.get("provenance"):
                clean["provenance"] = "User-Edited"
            if is_activity and not clean.get("id"):
                clean["id"] = next_activity_id()
            out.append(clean)
    return out


def _on_photo_link_change(photo_idx: int, widget_key: str) -> None:
    """B07 & B01 FIX: Update activity_id immediately & invalidate approval on the exact same click."""
    val = st.session_state.get(widget_key, UNASSIGNED_ID)
    if 0 <= photo_idx < len(st.session_state["photos"]):
        st.session_state["photos"][photo_idx]["activity_id"] = val
        invalidate_approval_if_changed("Photo-to-activity link modified.")
        st.session_state["validation_flags"] = validate_report(
            st.session_state["project_meta"],
            st.session_state["dpr_data"],
            st.session_state["photos"],
        )


def _on_photo_meta_change(photo_idx: int, field: str, widget_key: str) -> None:
    if 0 <= photo_idx < len(st.session_state["photos"]):
        st.session_state["photos"][photo_idx][field] = st.session_state.get(widget_key, "")
        invalidate_approval_if_changed(f"Photo {field} updated.")


def render_screen4_review() -> None:
    """Screen 4: Editable tables, F04 Conflict Resolution, B07 live photo links, B01/B02 Approval Gate."""
    st.markdown('<div class="card"><div class="card-title">✅ Review & Confirm</div><div style="font-size:0.86rem;color:#CBD5E1;">Any edit after approval automatically resets status to Draft and requires re-approval.</div></div>', unsafe_allow_html=True)

    d = st.session_state["dpr_data"]
    ensure_activity_ids(d.get("activities", []))
    photos = st.session_state["photos"]

    # Always compute fresh live metrics right here (B07 fix!)
    flags = validate_report(st.session_state["project_meta"], d, photos)
    st.session_state["validation_flags"] = flags
    conflicts = detect_conflicts(d)
    header_errs = validate_header_fields(st.session_state["project_meta"])
    unassigned_live = sum(1 for p in photos if (p.get("activity_id") or UNASSIGNED_ID) == UNASSIGNED_ID)
    req_missing = [f for f in flags if f["required"] and f["type"] != "Conflict" and not f["field"].startswith("Header:")]

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Header Errors", len(header_errs))
    m2.metric("Unresolved Conflicts", len(conflicts))
    m3.metric("Missing Required", len(req_missing))
    m4.metric("Unassigned Photos", unassigned_live)

    # B02 inline reminder if header incomplete
    if header_errs:
        st.error(f"Required project header missing: {', '.join(header_errs.values())} — complete Step 1 before approving.")

    # F04: Explicit Side-by-Side Conflict Resolution Panel (blocks Approval until resolved!)
    if conflicts:
        st.markdown("#### ⚠ Resolve Conflicting Values (Required Before Approval)")
        for cf in conflicts:
            st.markdown(f'<div class="flag-box flag-error"><b>{html.escape(cf["label"])}</b> — Both values preserved: <b>{html.escape("  vs  ".join(cf["values"]))}</b></div>', unsafe_allow_html=True)
            for qt in cf["quotes"]:
                st.markdown(render_quote_html(qt), unsafe_allow_html=True)
            choice_opts = cf["values"] + ["Enter custom verified value"]
            sel_c = st.radio(f"Select verified value for {cf['label']}", choice_opts, horizontal=True, key=f"conf_sel_{cf['id']}")
            custom_c = ""
            if sel_c == "Enter custom verified value":
                custom_c = st.text_input(f"Verified value for {cf['label']}", key=f"conf_cust_{cf['id']}")
            if st.button(f"Confirm Resolution — {cf['label']}", key=f"conf_btn_{cf['id']}", type="primary"):
                final_val = custom_c.strip() if sel_c == "Enter custom verified value" else sel_c
                if not final_val:
                    st.warning("Enter a valid verified value.")
                else:
                    if cf["kind"] == "activity":
                        m = re.search(r"(\d+(?:\.\d+)?)\s*([a-zA-Z³²]+)?", final_val)
                        if m:
                            keep_idx = cf["indices"][0]
                            keep = d["activities"][keep_idx]
                            prev = " vs ".join(cf["values"])
                            keep["quantity"] = float(m.group(1))
                            if m.group(2):
                                keep["unit"] = normalize_unit_display(m.group(2))
                            keep["remarks"] = f"Resolved conflict ({prev}) -> engineer confirmed {final_val}"
                            keep["provenance"] = "User-Edited"
                            drop_set = set(cf["indices"][1:])
                            d["activities"] = [a for i, a in enumerate(d["activities"]) if i not in drop_set]
                            invalidate_approval_if_changed("Conflict resolved.")
                            st.success(f"Resolved {cf['label']} to {final_val}.")
                            st.rerun()
                    elif cf["kind"] == "manpower":
                        m = re.search(r"(\d+)", final_val)
                        if m:
                            keep_idx = cf["indices"][0]
                            keep = d["manpower"][keep_idx]
                            keep["headcount"] = int(m.group(1))
                            keep["provenance"] = "User-Edited"
                            drop_set = set(cf["indices"][1:])
                            d["manpower"] = [mp for i, mp in enumerate(d["manpower"]) if i not in drop_set]
                            invalidate_approval_if_changed("Manpower conflict resolved.")
                            st.success(f"Resolved {cf['label']} to {final_val}.")
                            st.rerun()

    # Editable Compact Tables
    st.markdown("#### 🏗 Work Progress")
    act_cols = ["id", "activity", "location", "quantity", "unit", "status", "remarks", "planned_quantity", "evidence_quote", "provenance"]
    ed_act = st.data_editor(
        _to_df(d.get("activities", []), act_cols, float_cols=["quantity", "planned_quantity"]),
        num_rows="dynamic", width="stretch", key="tbl_act",
        column_config={
            "id": st.column_config.TextColumn("ID", disabled=True),
            "activity": st.column_config.TextColumn("Activity"),
            "location": st.column_config.TextColumn("Location"),
            "quantity": st.column_config.NumberColumn("Executed Qty", min_value=0.0, format="%.2f"),
            "unit": st.column_config.TextColumn("Unit"),
            "status": st.column_config.SelectboxColumn("Status", options=STATUS_OPTIONS),
            "remarks": st.column_config.TextColumn("Remarks"),
            "planned_quantity": st.column_config.NumberColumn("Planned Qty (Opt)", min_value=0.0, format="%.2f"),
            "evidence_quote": st.column_config.TextColumn("Source Quote"),
            "provenance": st.column_config.SelectboxColumn("Source", options=PROVENANCE_OPTIONS),
        },
    )

    st.markdown("#### 👷 Manpower & Labour")
    ed_mp = st.data_editor(
        _to_df(d.get("manpower", []), ["trade", "headcount", "shift", "evidence_quote", "provenance"], int_cols=["headcount"]),
        num_rows="dynamic", width="stretch", key="tbl_mp",
        column_config={
            "trade": st.column_config.TextColumn("Trade"),
            "headcount": st.column_config.NumberColumn("Headcount", min_value=0, step=1, format="%d"),
            "shift": st.column_config.TextColumn("Shift"),
            "evidence_quote": st.column_config.TextColumn("Source Quote"),
            "provenance": st.column_config.SelectboxColumn("Source", options=PROVENANCE_OPTIONS),
        },
    )

    st.markdown("#### 🧱 Materials & Equipment")
    ed_eq = st.data_editor(
        _to_df(d.get("equipment", []), ["type", "count", "hours", "status", "evidence_quote", "provenance"], int_cols=["count"]),
        num_rows="dynamic", width="stretch", key="tbl_eq",
        column_config={
            "type": st.column_config.TextColumn("Equipment"),
            "count": st.column_config.NumberColumn("Count", min_value=0, step=1, format="%d"),
            "hours": st.column_config.TextColumn("Hours"),
            "status": st.column_config.TextColumn("Status"),
            "evidence_quote": st.column_config.TextColumn("Source Quote"),
            "provenance": st.column_config.SelectboxColumn("Source", options=PROVENANCE_OPTIONS),
        },
    )

    with st.expander("Materials, Delays, Issues & Next-Day Plan", expanded=True):
        st.markdown("**Materials (Only if explicitly stated)**")
        ed_mat = st.data_editor(_to_df(d.get("materials", []), ["material", "quantity", "unit", "evidence_quote", "provenance"], float_cols=["quantity"]), num_rows="dynamic", width="stretch", key="tbl_mat")
        st.markdown("**Delays / Blockers**")
        ed_dl = st.data_editor(_to_df(d.get("delays", []), ["activity", "duration", "cause", "action", "follow_up", "evidence_quote", "provenance"]), num_rows="dynamic", width="stretch", key="tbl_dl")
        st.markdown("**Quality / Safety / Other Issues (No Certification)**")
        ed_is = st.data_editor(_to_df(d.get("issues", []), ["observation", "location", "duration", "action", "follow_up", "responsible", "evidence_quote", "provenance"]), num_rows="dynamic", width="stretch", key="tbl_is")
        st.markdown("**Next-Day Plan**")
        ed_ns = st.data_editor(_to_df(d.get("next_steps", []), ["planned_activity", "dependency", "evidence_quote", "provenance"]), num_rows="dynamic", width="stretch", key="tbl_ns")

    if st.button("💾 Save All Table Edits & Re-validate", type="secondary", width="stretch", key="btn_save_tbls"):
        new_data = {
            "activities": _from_df(ed_act, float_cols=["quantity", "planned_quantity"], is_activity=True),
            "manpower": _from_df(ed_mp, int_cols=["headcount"]),
            "equipment": _from_df(ed_eq, int_cols=["count"]),
            "materials": _from_df(ed_mat, float_cols=["quantity"]),
            "delays": _from_df(ed_dl),
            "issues": _from_df(ed_is),
            "next_steps": _from_df(ed_ns),
            "llm_conflicts": [],
            "llm_missing_fields": [],
        }
        new_data = normalize_extracted_display_values(new_data)
        st.session_state["dpr_data"] = new_data
        invalidate_approval_if_changed("Table edits saved.")
        st.session_state["validation_flags"] = validate_report(st.session_state["project_meta"], new_data, st.session_state["photos"])
        st.toast("Edits saved & validated.", icon="✅")
        st.rerun()

    # B07 + F02: Live Photo Linking using STABLE activity IDs + non-binding suggestion
    st.markdown("---")
    st.markdown(f"#### 📸 Photo Links ({len(photos) - unassigned_live} linked • {unassigned_live} unassigned)")
    if photos:
        id_options = [UNASSIGNED_ID] + [a["id"] for a in d.get("activities", []) if a.get("id")]
        label_map = {UNASSIGNED_ID: "Unassigned Photo Bucket"}
        for a in d.get("activities", []):
            if a.get("id"):
                label_map[a["id"]] = format_activity_label(a)

        for idx, p in enumerate(photos):
            with st.container(border=True):
                pc1, pc2 = st.columns([1.0, 2.2])
                with pc1:
                    st.image(p["bytes"], caption=f"{p['id']} • {p['filename']}", width="stretch")
                with pc2:
                    cur_aid = p.get("activity_id") or UNASSIGNED_ID
                    if cur_aid not in id_options:
                        cur_aid = UNASSIGNED_ID
                        p["activity_id"] = UNASSIGNED_ID
                    wk_sel = f"ph_link_{p['id']}_{idx}"
                    st.selectbox(
                        f"Link {p['id']} to Activity",
                        options=id_options,
                        index=id_options.index(cur_aid),
                        format_func=lambda aid: label_map.get(aid, aid),
                        key=wk_sel,
                        on_change=_on_photo_link_change,
                        args=(idx, wk_sel),
                    )
                    # F02: Optional non-binding AI/keyword suggestion (never auto-assigns!)
                    if cur_aid == UNASSIGNED_ID:
                        sugg = suggest_activity_for_photo(p, d.get("activities", []))
                        if sugg:
                            if st.button(f"Suggested match: {sugg['label']} (Click to confirm)", key=f"ph_sugg_{p['id']}_{idx}", width="stretch"):
                                p["activity_id"] = sugg["id"]
                                invalidate_approval_if_changed("Photo link confirmed from suggestion.")
                                st.rerun()
                    wk_cap = f"ph_cap_{p['id']}_{idx}"
                    st.text_input("Caption", value=p.get("caption", ""), key=wk_cap, on_change=_on_photo_meta_change, args=(idx, "caption", wk_cap))
                    wk_dt = f"ph_dt_{p['id']}_{idx}"
                    st.text_input("Capture Date", value=p.get("capture_date", ""), key=wk_dt, on_change=_on_photo_meta_change, args=(idx, "capture_date", wk_dt))
    else:
        st.caption("No photos attached. Add photos in Capture.")

    # Approval Gate (B01 + B02 + F04)
    st.markdown("---")
    st.markdown("#### ✅ Engineer Sign-off & Approval")
    wk_rev = "rev_comments_input"
    st.text_area(
        "Reviewer Notes (Optional)",
        value=st.session_state.get("reviewer_comments", ""),
        placeholder="e.g., Quantities checked against batching plant ticket.",
        key=wk_rev,
        on_change=lambda: (
            st.session_state.update({"reviewer_comments": st.session_state.get(wk_rev, "")}),
            invalidate_approval_if_changed("Reviewer notes updated."),
        ),
    )

    st.session_state["confirm_eng_ack"] = st.checkbox(
        "I confirm as the responsible engineer that I have reviewed these site facts and understand AI does NOT certify structural safety, quality, or contractual compliance.",
        value=bool(st.session_state.get("confirm_eng_ack", False)),
        key="chk_approve_ack",
    )

    can_approve = (not header_errs) and (not conflicts) and bool(st.session_state["confirm_eng_ack"])
    if not can_approve:
        blockers = []
        if header_errs:
            blockers.append("missing required Project Details")
        if conflicts:
            blockers.append(f"{len(conflicts)} unresolved conflict(s)")
        if not st.session_state["confirm_eng_ack"]:
            blockers.append("engineer confirmation checkbox")
        st.caption(f"Approval blocked until resolved: {', '.join(blockers)}.")

    ab1, ab2 = st.columns([1.0, 1.5])
    with ab1:
        if st.button("← Back: AI Draft", type="secondary", width="stretch", key="s4_back"):
            navigate_to("AI Draft")
            st.rerun()
    with ab2:
        if st.button("✅ Approve DPR & Open PDF Preview →", type="primary", width="stretch", key="s4_approve"):
            if header_errs:
                st.session_state["show_header_errors"] = True
                st.error("Cannot approve: complete required Project Details first.")
            elif conflicts:
                st.error("Cannot approve: resolve all conflicting values above first.")
            elif not st.session_state["confirm_eng_ack"]:
                st.error("Cannot approve: check the engineer accountability confirmation box.")
            else:
                st.session_state["approval_status"] = "Approved"
                st.session_state["approval_timestamp"] = dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                st.session_state["approved_fingerprint"] = compute_dpr_fingerprint()
                st.session_state["approval_reset_notice"] = ""
                st.session_state["just_approved"] = True
                save_report_to_history()
                navigate_to("PDF Preview")
                st.rerun()


def _tbl_html(headers: List[str], rows: List[List[str]]) -> str:
    ths = "".join(f"<th>{html.escape(h)}</th>" for h in headers)
    trs = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div class="tbl-wrap"><table class="dpr-tbl"><thead><tr>{ths}</tr></thead><tbody>{trs}</tbody></table></div>'


def render_screen5_pdf_preview() -> None:
    """Screen 5: Enforce B01 approval lock on Final PDF; allow clearly watermarked DRAFT PDF."""
    invalidate_approval_if_changed("Content modified after approval.")
    approved_now = is_currently_approved()

    if st.session_state.get("just_approved") and approved_now:
        st.balloons()
        st.success(f"DPR Approved at {st.session_state['approval_timestamp']} (Rev {st.session_state['revision_no']}). Ready for final PDF export.")
        st.session_state["just_approved"] = False

    meta = st.session_state["project_meta"]
    d = st.session_state["dpr_data"]
    photos = st.session_state["photos"]
    flags = validate_report(meta, d, photos)
    st.session_state["validation_flags"] = flags

    if not approved_now:
        st.markdown('<div class="flag-box flag-warning"><b>DRAFT MODE — NOT APPROVED.</b> Final Approved PDF export is locked until the responsible engineer reviews and approves this revision. You may download a clearly watermarked Draft PDF for review.</div>', unsafe_allow_html=True)

    pdf_bytes, pdf_err, rtl_used = generate_pdf(meta, d, photos, flags, is_final_approved=approved_now)
    base_name = re.sub(r"[^A-Za-z0-9_-]+", "_", f"{meta.get('report_no') or 'DPR'}_Rev{st.session_state.get('revision_no', 1)}")

    c1, c2, c3, c4 = st.columns([1.4, 1.0, 1.0, 0.9])
    with c1:
        if pdf_bytes:
            if approved_now:
                st.download_button("⬇ Download PDF (Final Approved)", data=pdf_bytes, file_name=f"{base_name}_APPROVED.pdf", mime="application/pdf", type="primary", width="stretch", key="dl_final_pdf")
            else:
                st.button("🔒 Final Approved PDF Locked (Approve First)", disabled=True, width="stretch", key="btn_locked_pdf")
                st.download_button("⬇ Download PDF (Draft Watermark)", data=pdf_bytes, file_name=f"{base_name}_DRAFT.pdf", mime="application/pdf", width="stretch", key="dl_draft_pdf")
            if not rtl_used:
                st.caption("PDF renders English fields; original-script quotes stay preserved in app view.")
        else:
            st.error(pdf_err or "PDF could not be generated. Try downloading again.")
            if st.button("🔄 Retry PDF Export", key="retry_pdf_btn", width="stretch"):
                st.rerun()
    with c2:
        st.download_button("⬇ Download JSON", data=build_dpr_json().encode("utf-8"), file_name=f"{base_name}.json", mime="application/json", width="stretch", key="dl_json")
    with c3:
        st.download_button("⬇ Download CSV", data=build_dpr_csv().encode("utf-8"), file_name=f"{base_name}.csv", mime="text/csv", width="stretch", key="dl_csv")
    with c4:
        if st.button("← Edit in Review", type="secondary", width="stretch", key="s5_edit"):
            navigate_to("Review")
            st.rerun()

    # Structured Preview
    st.markdown(
        '<div class="card"><div class="card-title">1. Header & Status</div>'
        + _tbl_html(
            ["Field", "Value", "Field", "Value"],
            [
                ["<b>Project</b>", safe_esc(meta.get("project_name")), "<b>Report ID</b>", f"{safe_esc(meta.get('report_no'))} (Rev {st.session_state.get('revision_no', 1)})"],
                ["<b>Location</b>", safe_esc(meta.get("site_location")), "<b>Date</b>", safe_esc(meta.get("report_date"))],
                ["<b>Prepared By</b>", safe_esc(meta.get("prepared_by")), "<b>Reviewed By</b>", safe_esc(meta.get("reviewed_by"))],
                ["<b>Status</b>", status_badge_html("Approved" if approved_now else "Draft"), "<b>Approved At</b>", safe_esc(st.session_state.get("approval_timestamp") if approved_now else "", "Pending Approval")],
            ],
        )
        + f'<div style="margin-top:0.5rem;font-size:0.86rem;"><b>Weather:</b> {safe_esc(meta.get("weather"))}</div></div>',
        unsafe_allow_html=True,
    )

    acts = d.get("activities", [])
    st.markdown(
        '<div class="card"><div class="card-title">2. Work Progress</div>'
        + (_tbl_html(
            ["ID", "Activity", "Location", "Qty", "Unit", "Status", "Remarks", "Source Quote"],
            [[safe_esc(a.get("id")), safe_esc(a.get("activity"), "Needs Confirmation"), safe_esc(a.get("location"), "Needs Confirmation"), f"{a['quantity']:g}" if a.get("quantity") is not None else "Needs Conf.", safe_esc(a.get("unit"), "—"), safe_esc(a.get("status")), safe_esc(a.get("remarks"), "—"), render_quote_html(a.get("evidence_quote"))] for a in acts],
        ) if acts else "<i>Not Reported</i>")
        + "</div>",
        unsafe_allow_html=True,
    )

    mps = d.get("manpower", [])
    eqs = d.get("equipment", [])
    st.markdown(
        '<div class="card"><div class="card-title">3. Manpower & Equipment</div>'
        + (_tbl_html(["Trade", "Headcount", "Shift", "Source"], [[safe_esc(m.get("trade")), safe_esc(m.get("headcount"), "Needs Conf."), safe_esc(m.get("shift")), safe_esc(m.get("provenance"))] for m in mps]) if mps else "<i>Manpower: Not Reported</i>")
        + "<br>"
        + (_tbl_html(["Equipment", "Count", "Hours / Status", "Source"], [[safe_esc(e.get("type")), safe_esc(e.get("count")), safe_esc(" / ".join(x for x in [e.get("hours"), e.get("status")] if x)), safe_esc(e.get("provenance"))] for e in eqs]) if eqs else "<i>Equipment: Not Reported</i>")
        + "</div>",
        unsafe_allow_html=True,
    )

    dls = d.get("delays", [])
    iss = d.get("issues", [])
    st.markdown(
        '<div class="card"><div class="card-title">4. Delays, Materials & Issues</div>'
        + (_tbl_html(["Affected Activity", "Duration (EN)", "Stated Cause", "Action", "Original Quote"], [[safe_esc(dl.get("activity"), "Needs Conf."), safe_esc(dl.get("duration"), "Needs Conf."), safe_esc(dl.get("cause"), "Needs Conf."), safe_esc(dl.get("action")), render_quote_html(dl.get("evidence_quote"))] for dl in dls]) if dls else "<i>Delays: None reported.</i>")
        + (("<br>" + _tbl_html(["Issue / Observation", "Location", "Action", "Responsible"], [[safe_esc(i.get("observation")), safe_esc(i.get("location")), safe_esc(i.get("action")), safe_esc(i.get("responsible"))] for i in iss])) if iss else "")
        + "</div>",
        unsafe_allow_html=True,
    )

    st.markdown('<div class="card"><div class="card-title">5. Photographic Record</div>', unsafe_allow_html=True)
    if photos:
        linked = [p for p in photos if (p.get("activity_id") or UNASSIGNED_ID) != UNASSIGNED_ID]
        unlinked = [p for p in photos if (p.get("activity_id") or UNASSIGNED_ID) == UNASSIGNED_ID]
        if linked:
            st.markdown(f"**Linked Photos ({len(linked)}):**")
            cols = st.columns(2)
            for idx, p in enumerate(linked):
                act = get_activity_by_id(p["activity_id"])
                lbl = format_activity_label(act) if act else p["activity_id"]
                with cols[idx % 2]:
                    st.image(p["bytes"], caption=f"{p['id']} → {lbl}", width="stretch")
                    st.caption(f"{p.get('caption') or '—'} | Date: {p.get('capture_date') or 'Not Reported'}")
                    if p.get("ai_description"):
                        st.markdown("**AI observation (engineer confirmation required):**")
                        st.write(p["ai_description"])
        if unlinked:
            st.markdown(f"**Unassigned Photo Bucket ({len(unlinked)}):**")
            cols = st.columns(2)
            for idx, p in enumerate(unlinked):
                with cols[idx % 2]:
                    st.image(p["bytes"], caption=f"{p['id']} ({p['filename']}) — Unassigned", width="stretch")
                    if p.get("ai_description"):
                        st.write(p["ai_description"])
    else:
        st.caption("No photographs attached.")
    st.markdown("</div>", unsafe_allow_html=True)

    with st.expander("6. Appendix: Original Transcript & Validation Flags", expanded=False):
        orig = st.session_state.get("original_transcript") or "No transcript recorded."
        if is_rtl_text(orig):
            st.markdown(f'<div class="rtl-quote" dir="rtl">{html.escape(orig)}</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="ltr-quote">{html.escape(orig)}</div>', unsafe_allow_html=True)
        if flags:
            for fl in flags:
                st.markdown(f"- **[{fl['id']}] {fl['type']} ({'Required' if fl['required'] else 'Optional'})** — {fl['field']}: {fl['message']}")
        else:
            st.success("No open validation flags.")


# ==============================================================================
# 13. UTILITY VIEWS: DASHBOARD (F05), REPORT HISTORY (F01), SETTINGS (F07)
# ==============================================================================
def render_dashboard() -> None:
    """F05: Real metrics, quantities strictly grouped BY UNIT, trends across saved reports."""
    st.markdown('<div class="card"><div class="card-title">🏠 Dashboard & Site Insights</div><div style="font-size:0.86rem;color:#CBD5E1;">Live metrics derived strictly from verified/extracted facts (zero invented numbers).</div></div>', unsafe_allow_html=True)
    d = st.session_state["dpr_data"]
    hist = st.session_state.get("report_history", [])
    total_mp = sum(int(m.get("headcount") or 0) for m in d.get("manpower", []))
    st.markdown(
        f"""
        <div class="kpi-row">
            <div class="kpi-box"><div class="kpi-lbl">Saved Reports</div><div class="kpi-val">{len(hist)}</div><div class="kpi-sub">In history</div></div>
            <div class="kpi-box orange"><div class="kpi-lbl">Activities (Current)</div><div class="kpi-val">{len(d.get("activities", []))}</div><div class="kpi-sub">Extracted items</div></div>
            <div class="kpi-box green"><div class="kpi-lbl">Manpower (Current)</div><div class="kpi-val">{total_mp}</div><div class="kpi-sub">{len(d.get("manpower", []))} trade rows</div></div>
            <div class="kpi-box red"><div class="kpi-lbl">Delays / Issues</div><div class="kpi-val">{len(d.get("delays", []))} / {len(d.get("issues", []))}</div><div class="kpi-sub">Active report</div></div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    c1, c2 = st.columns(2)
    with c1:
        if d.get("manpower"):
            mdf = pd.DataFrame([{"Trade": m.get("trade") or "Unconfirmed", "Headcount": int(m.get("headcount") or 0)} for m in d["manpower"]]).groupby("Trade", as_index=False)["Headcount"].sum()
            fig = px.bar(mdf, x="Trade", y="Headcount", title="Manpower by Trade", text_auto=True, color_discrete_sequence=["#F59E0B"])
            fig.update_layout(height=320, template="plotly_dark", paper_bgcolor="#1E293B", plot_bgcolor="#0F172A", font_color="#F8FAFC")
            st.plotly_chart(fig, width="stretch")
        else:
            st.info("No manpower data in current report.")
    with c2:
        # F05: Quantities strictly grouped BY UNIT (never mix m³ with sqft!)
        qty_rows = [
            {"Unit": a["unit"], "Executed": float(a["quantity"]), "Planned": float(a["planned_quantity"]) if a.get("planned_quantity") is not None else None}
            for a in d.get("activities", [])
            if a.get("quantity") is not None and a.get("unit")
        ]
        if qty_rows:
            qdf = pd.DataFrame(qty_rows)
            summary = []
            for unit, grp in qdf.groupby("Unit"):
                exec_sum = grp["Executed"].sum()
                has_plan = grp["Planned"].notna().all() and grp["Planned"].sum() > 0
                pct_str = f"{min(100.0, (exec_sum / grp['Planned'].sum()) * 100):.1f}%" if has_plan else "No valid planned qty"
                summary.append({"Unit": unit, "Executed Total": round(exec_sum, 2), "Progress %": pct_str})
            st.markdown("**Activity Quantities by Unit**")
            st.dataframe(pd.DataFrame(summary), width="stretch", hide_index=True)
        else:
            st.info("No quantities with explicit units in current report.")

    if len(hist) >= 2:
        hdf = pd.DataFrame(hist).sort_values("report_date")
        fig_tr = go.Figure()
        fig_tr.add_trace(go.Bar(name="Manpower", x=hdf["key"], y=hdf["manpower_total"], marker_color="#122B3D"))
        fig_tr.add_trace(go.Bar(name="Delays", x=hdf["key"], y=hdf["delays_count"], marker_color="#F97316"))
        fig_tr.update_layout(barmode="group", title="Manpower & Delays Trend Across Saved Revisions", height=320, template="plotly_dark", paper_bgcolor="#1E293B", plot_bgcolor="#0F172A", font_color="#F8FAFC")
        st.plotly_chart(fig_tr, width="stretch")


def render_report_history() -> None:
    """F01: Persistent runtime report archive with reopen, JSON backup & restore."""
    st.markdown('<div class="card"><div class="card-title">📂 Report History & Revisions</div><div style="font-size:0.86rem;color:#CBD5E1;">Reopen saved drafts or approved revisions. Export a JSON backup for permanent archival outside Streamlit Cloud sessions.</div></div>', unsafe_allow_html=True)

    hist = st.session_state.get("report_history", [])
    hc1, hc2, hc3 = st.columns([1.2, 1.0, 1.0])
    with hc1:
        if st.button("💾 Save Report", type="primary", width="stretch", key="hist_save_now"):
            save_report_to_history()
            st.success("Snapshot saved.")
            st.rerun()
    with hc2:
        st.download_button("⬇ Export Full History JSON", data=json.dumps(hist, ensure_ascii=False, indent=2).encode("utf-8"), file_name="dpr_history_backup.json", mime="application/json", width="stretch", key="hist_exp")
    with hc3:
        if st.button("🔄 Clear / Reset (New Blank Report)", type="secondary", width="stretch", key="hist_new"):
            reset_current_report()
            navigate_to("Project Details")
            st.rerun()

    imp = st.file_uploader("Restore History Backup (.json)", type=["json"], key="hist_imp")
    if imp is not None:
        try:
            loaded = json.loads(imp.getvalue().decode("utf-8"))
            if isinstance(loaded, list):
                st.session_state["report_history"] = loaded
                save_history_to_disk(loaded)
                st.success(f"Restored {len(loaded)} record(s).")
        except Exception:
            st.error("Invalid history JSON file.")

    if hist:
        summary_df = pd.DataFrame([{
            "Key": r["key"], "Date": r["report_date"], "Project": r["project_name"],
            "Status": r["status"], "Source": r["data_origin"], "Activities": r["activities_count"],
            "Manpower": r["manpower_total"], "Delays": r["delays_count"],
        } for r in hist])
        st.dataframe(summary_df, width="stretch", hide_index=True)

        sel_key = st.selectbox("Open Saved Report Revision", [r["key"] for r in hist], key="hist_open_sel")
        if st.button("📂 Open Selected Revision", type="secondary", key="hist_open_btn"):
            rec = next((r for r in hist if r["key"] == sel_key), None)
            if rec and rec.get("snapshot"):
                snap = rec["snapshot"]
                sm = dict(snap["project_meta"])
                try:
                    sm["report_date"] = dt.date.fromisoformat(str(sm["report_date"]))
                except Exception:
                    sm["report_date"] = dt.date.today()
                st.session_state["project_meta"] = sm
                st.session_state["original_transcript"] = snap.get("original_transcript", "")
                st.session_state["corrected_transcript"] = snap.get("corrected_transcript", "")
                st.session_state["transcript"] = st.session_state["corrected_transcript"]
                st.session_state["video_transcript"] = snap.get("video_transcript", "")
                st.session_state["typed_site_notes"] = snap.get("typed_site_notes", "")
                st.session_state["combined_source_text"] = snap.get("combined_source_text", "")
                for wk in ("cap_typed_text", "capture_real_transcript", "video_transcript_edit", "s3_edit_tr"):
                    st.session_state.pop(wk, None)
                st.session_state["dpr_data"] = snap.get("dpr_data", empty_dpr_data())
                st.session_state["reviewer_comments"] = snap.get("reviewer_comments", "")
                st.session_state["revision_no"] = int(rec.get("revision_no", 1))
                st.session_state["approval_status"] = rec.get("status", "Draft")
                st.session_state["approval_timestamp"] = rec.get("approval_timestamp", "")
                st.session_state["approved_fingerprint"] = snap.get("approved_fingerprint", "")
                st.session_state["data_origin"] = rec.get("data_origin", "manual")
                navigate_to("Review")
                st.rerun()
    else:
        st.info("No saved reports yet. Approve a report or click 'Save Current Report Snapshot'.")


def render_settings() -> None:
    """Restricted Settings screen: API key, free-tier models, demos, & F07 diagnostic log."""
    st.markdown('<div class="card"><div class="card-title">⚙ Settings & API Configuration (Free Tier)</div><div style="font-size:0.86rem;color:#CBD5E1;">Configure Groq free-tier API settings outside the everyday field workflow. Never commit secrets to GitHub.</div></div>', unsafe_allow_html=True)

    key_in = st.text_input(
        "Groq API Key (Free Account — console.groq.com)",
        type="password",
        value=st.session_state["groq_api_key_input"],
        placeholder="gsk_... (or set GROQ_API_KEY in Streamlit Secrets)",
        key="set_api_key",
    )
    st.session_state["groq_api_key_input"] = key_in
    active_key = get_groq_api_key()
    if active_key:
        st.success("Groq API key is active (stored in memory / secrets only).")
        if st.button("🔍 Detect Free Models for My Key", type="secondary", key="set_detect_models"):
            stt_m, llm_m, err = fetch_available_groq_models(active_key)
            if err:
                st.warning(err)
            else:
                st.session_state["available_whisper_models"] = stt_m
                st.session_state["available_llm_models"] = llm_m
                st.session_state["whisper_model"] = stt_m[0]
                st.session_state["llm_model"] = llm_m[0]
                st.success(f"Detected {len(stt_m)} STT and {len(llm_m)} LLM models.")
    else:
        st.info("No Groq key configured — app runs smoothly using offline Rule-Based Fallback and preloaded demo presets.")

    w_opts = [m for m in st.session_state["available_whisper_models"] if m in FREE_WHISPER_MODELS] or list(FREE_WHISPER_MODELS)
    st.caption(f"🌐 Voice & video always use Groq audio.translations with {TRANSLATION_WHISPER_MODEL} (English output). The model below is informational; turbo models cannot translate.")
    st.session_state["whisper_model"] = st.selectbox("Whisper STT Model (Free Tier)", w_opts, index=w_opts.index(st.session_state["whisper_model"]) if st.session_state["whisper_model"] in w_opts else 0, key="set_w_model")
    l_opts = [m for m in st.session_state["available_llm_models"] if m in FREE_LLM_MODELS] or list(FREE_LLM_MODELS)
    st.caption(f"📷 Photo analysis uses {VISION_MODEL}. DPR extraction uses {TEXT_MODEL} (fallback {TEXT_MODEL_FAST}).")
    st.session_state["llm_model"] = st.selectbox("Extraction LLM (Free Open-Weight)", l_opts, index=l_opts.index(st.session_state["llm_model"]) if st.session_state["llm_model"] in l_opts else 0, key="set_l_model")

    st.markdown("---")
    st.markdown("#### 🧪 Demo Presets & Testing")
    dc1, dc2, dc3, dc4 = st.columns(4)
    with dc1:
        if st.button("🧪 Load Audit Demo Story", type="primary", width="stretch", key="set_d1"):
            load_demo_preset("audit_demo")
            navigate_to("AI Draft")
            st.rerun()
    with dc2:
        if st.button("🧪 Load Urdu Mixed Demo", width="stretch", key="set_d2"):
            load_demo_preset("urdu_missing")
            navigate_to("AI Draft")
            st.rerun()
    with dc3:
        if st.button("🧪 Load Conflict Test Demo", width="stretch", key="set_d3"):
            load_demo_preset("conflict")
            navigate_to("Review")
            st.rerun()
    with dc4:
        if st.button("🔄 Clear / Reset Active Report", width="stretch", key="set_clr"):
            reset_current_report()
            navigate_to("Project Details")
            st.rerun()

    st.markdown("---")
    st.markdown("#### Diagnostic Event Log (No Secrets or Raw Audio)")
    logs = st.session_state.get("diagnostic_log", [])
    if logs:
        st.dataframe(pd.DataFrame(logs), width="stretch", hide_index=True)
    else:
        st.caption("No events logged yet.")


# ==============================================================================
# 14. MAIN ROUTER (Single Source of Truth — B04)
# ==============================================================================
render_sidebar()
render_top_header_and_progress()

screen = st.session_state["current_screen"]
try:
    if screen == "Project Details":
        render_screen1_project_details()
    elif screen == "Capture":
        render_screen2_capture()
    elif screen == "AI Draft":
        render_screen3_ai_draft()
    elif screen == "Review":
        render_screen4_review()
    elif screen == "PDF Preview":
        render_screen5_pdf_preview()
    elif screen == "Dashboard":
        render_dashboard()
    elif screen == "Report History":
        render_report_history()
    elif screen == "Settings":
        render_settings()
except Exception as exc:
    log_event("ui", "unexpected_error", str(exc)[:180])
    st.error("An unexpected error occurred, but your draft data is preserved in session memory.")
    if st.button("🔄 Reload Current Screen"):
        st.rerun()
