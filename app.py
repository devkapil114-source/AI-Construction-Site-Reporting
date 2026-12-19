"""
================================================================================
AI Construction Site Reporting Assistant (Prototype / MVP)
PakAngels Generative & Agentic AI Training - Cohort 12 Mid-Term Hackathon
Document: PRD/Hackathon/Aspire/01/Rev.01
================================================================================
Core Product Principle (NEVER VIOLATE):
  AI prepares and organizes the report; the responsible engineer remains
  accountable. Missing values stay blank / "Not Reported" / "Needs Confirmation".
  Every extracted fact carries provenance: [Source Transcript | User-Edited | Unconfirmed].
  No report is final until a human reviews and approves it. This MVP does NOT
  certify structural safety, quality, or make contractual decisions.

Run locally with:
    streamlit run app.py
================================================================================
"""

# ==============================================================================
# 1. IMPORTS + PAGE CONFIG + CUSTOM CSS (COLOURFUL SAAS THEME + ANIMATIONS)
# ==============================================================================
from __future__ import annotations

import csv
import datetime as dt
import html
import io
import json
import math
import os
import re
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import requests
import streamlit as st
from fpdf import FPDF
from PIL import Image, ImageDraw, ImageFont
from pydantic import BaseModel, Field, ValidationError

# Optional libraries with graceful fallbacks / Graceful imports takay app kabhi crash na ho
try:
    from dotenv import load_dotenv

    load_dotenv()
except Exception:
    pass

try:
    from groq import Groq

    GROQ_SDK_AVAILABLE = True
except Exception:
    Groq = None  # type: ignore
    GROQ_SDK_AVAILABLE = False

try:
    from streamlit_mic_recorder import mic_recorder

    MIC_RECORDER_AVAILABLE = True
except Exception:
    mic_recorder = None
    MIC_RECORDER_AVAILABLE = False

try:
    from streamlit_lottie import st_lottie

    LOTTIE_AVAILABLE = True
except Exception:
    st_lottie = None
    LOTTIE_AVAILABLE = False

try:
    from streamlit_option_menu import option_menu

    OPTION_MENU_AVAILABLE = True
except Exception:
    option_menu = None
    OPTION_MENU_AVAILABLE = False

try:
    from streamlit_extras.metric_cards import style_metric_cards

    EXTRAS_AVAILABLE = True
except Exception:
    style_metric_cards = None
    EXTRAS_AVAILABLE = False

try:
    import uharfbuzz  # noqa: F401

    HARFBUZZ_AVAILABLE = True
except Exception:
    HARFBUZZ_AVAILABLE = False


# --- App Metadata & Configuration ---
APP_TITLE = "AI Construction Site Reporting Assistant"
APP_SUBTITLE = "Multilingual Voice + Site Photos → Validated Daily Progress Reports"
PRD_DOC_REF = "PRD/Hackathon/Aspire/01/Rev.01"
MAX_AUDIO_MB = 25
MAX_AUDIO_BYTES = MAX_AUDIO_MB * 1024 * 1024
ALLOWED_AUDIO_EXTS = ["mp3", "m4a", "wav", "webm", "ogg", "flac"]
ALLOWED_IMAGE_EXTS = ["jpg", "jpeg", "png", "webp"]
MAX_CLARIFICATION_ROUNDS = 3
# 100% Free-Tier Groq Open-Weight / Active Models (No Credit Card Required)
FREE_WHISPER_MODELS = [
    "whisper-large-v3-turbo",  # Fastest & lightest on free quota, multilingual
    "whisper-large-v3",        # Highest accuracy, multilingual
]
FREE_LLM_MODELS = [
    "openai/gpt-oss-120b",     # Best quality free-tier open-weight model (JSON mode)
    "openai/gpt-oss-20b",      # Ultra-fast free-tier open-weight model
    "qwen/qwen3.8-27b",        # Strong multilingual / Arabic-script free-tier model
]
DEFAULT_WHISPER_MODEL = "whisper-large-v3-turbo"
DEFAULT_LLM_MODEL = "openai/gpt-oss-120b"

PROVENANCE_OPTIONS = ["Source Transcript", "User-Edited", "Unconfirmed"]
APPROVAL_STATES = ["Draft", "Needs Clarification", "Reviewed", "Approved"]

# Pakistan-Focused Language Registry (PRD Section 5.4)
LANGUAGES: Dict[str, Dict[str, Any]] = {
    "Auto-Detect": {
        "flag": "🌐",
        "native": "Auto",
        "code": None,
        "tier": "Auto",
        "rtl": False,
        "hint": "Whisper will detect spoken language automatically.",
    },
    "Urdu": {
        "flag": "🇵🇰",
        "native": "اردو",
        "code": "ur",
        "tier": "Tier 1",
        "rtl": True,
        "hint": "Primary test language (Urdu / اردو).",
    },
    "English": {
        "flag": "🇬🇧",
        "native": "English",
        "code": "en",
        "tier": "Tier 1",
        "rtl": False,
        "hint": "Primary test language (English).",
    },
    "Sindhi": {
        "flag": "🇵🇰",
        "native": "سنڌي",
        "code": "sd",
        "tier": "Tier 1",
        "rtl": True,
        "hint": "Primary test language (Sindhi / سنڌي). Review transcript carefully.",
    },
    "Punjabi": {
        "flag": "🇵🇰",
        "native": "پنجابی",
        "code": "pa",
        "tier": "Tier 1",
        "rtl": True,
        "hint": "Primary test language (Punjabi / پنجابی). Review transcript carefully.",
    },
    "Pashto": {
        "flag": "🇵🇰",
        "native": "پښتو",
        "code": "ps",
        "tier": "Tier 1",
        "rtl": True,
        "hint": "Primary test language (Pashto / پښتو). Review transcript carefully.",
    },
    "Saraiki": {
        "flag": "🇵🇰",
        "native": "سرائیکی",
        "code": "ur",
        "tier": "Tier 2 (Best-Effort)",
        "rtl": True,
        "hint": "Best-effort via closest language (Urdu). Verify transcript or type manually.",
    },
    "Balochi": {
        "flag": "🇵🇰",
        "native": "بلوچی",
        "code": "ur",
        "tier": "Tier 2 (Best-Effort)",
        "rtl": True,
        "hint": "Best-effort via closest language (Urdu). Verify transcript or type manually.",
    },
    "Hindko": {
        "flag": "🇵🇰",
        "native": "ہندکو",
        "code": "pa",
        "tier": "Tier 2 (Best-Effort)",
        "rtl": True,
        "hint": "Best-effort via closest language (Punjabi/Urdu). Verify transcript or type manually.",
    },
    "Brahui": {
        "flag": "🇵🇰",
        "native": "براہوئی",
        "code": "ur",
        "tier": "Tier 2 (Best-Effort)",
        "rtl": True,
        "hint": "Best-effort only. Typed fallback strongly recommended.",
    },
    "Kashmiri": {
        "flag": "🇵🇰",
        "native": "کٲشُر",
        "code": "ur",
        "tier": "Tier 2 (Best-Effort)",
        "rtl": True,
        "hint": "Best-effort only. Typed fallback strongly recommended.",
    },
    "Shina": {
        "flag": "🇵🇰",
        "native": "شینا",
        "code": "ur",
        "tier": "Tier 2 (Best-Effort)",
        "rtl": True,
        "hint": "Best-effort only. Typed fallback strongly recommended.",
    },
}

# Small Construction Glossary for Normalization (Roman Urdu + Urdu + English)
CONSTRUCTION_GLOSSARY: Dict[str, str] = {
    "slab": "slab",
    "سلیب": "slab",
    "beam": "beam",
    "بیم": "beam",
    "column": "column",
    "کالم": "column",
    "shuttering": "shuttering",
    "شٹرنگ": "shuttering",
    "formwork": "shuttering",
    "curing": "curing",
    "کیورنگ": "curing",
    "tarai": "curing",
    "steel fixing": "steel fixing",
    "sariya": "steel fixing",
    "سریا": "steel fixing",
    "rebar": "steel fixing",
    "concrete": "concrete pouring",
    "concrete pour": "concrete pouring",
    "concrete hua": "concrete pouring",
    "کنکریٹ": "concrete pouring",
    "brickwork": "brickwork",
    "chunaai": "brickwork",
    "چنائی": "brickwork",
    "masonry": "brickwork",
    "plaster": "plaster",
    "پلاسٹر": "plaster",
    "excavation": "excavation",
    "khudai": "excavation",
    "کھدائی": "excavation",
    "backfilling": "backfilling",
    "bharai": "backfilling",
    "pcc": "PCC",
    "rcc": "RCC",
    "cum": "m³",
    "cubic meter": "m³",
    "cubic meters": "m³",
    "cubic metre": "m³",
    "m3": "m³",
    "cft": "cft",
    "cubic feet": "cft",
    "sqft": "sqft",
    "square feet": "sqft",
    "sqm": "m²",
    "m2": "m²",
    "square meter": "m²",
    "mazdoor": "Labor / Mazdoor",
    "mazdur": "Labor / Mazdoor",
    "مزدور": "Labor / Mazdoor",
    "workers": "Labor / Mazdoor",
    "worker": "Labor / Mazdoor",
    "labour": "Labor / Mazdoor",
    "labor": "Labor / Mazdoor",
    "mistri": "Mason / Mistri",
    "مستری": "Mason / Mistri",
    "mason": "Mason / Mistri",
    "masons": "Mason / Mistri",
    "thekedar": "Contractor / Thekedar",
    "ٹھیکیدار": "Contractor / Thekedar",
    "helper": "Helper",
    "helpers": "Helper",
    "carpenter": "Carpenter",
    "bar bender": "Bar Bender",
    "electrician": "Electrician",
    "plumber": "Plumber",
    "pump": "Concrete Pump",
    "پمپ": "Concrete Pump",
    "mixer": "Concrete Mixer",
    "vibrator": "Concrete Vibrator",
    "crane": "Crane",
    "excavator": "Excavator",
    "dumper": "Dumper Truck",
    "jcb": "Backhoe / JCB",
    "generator": "Generator",
}

NUMBER_WORDS: Dict[str, str] = {
    "ek": "1",
    "aik": "1",
    "ایک": "1",
    "do": "2",
    "دو": "2",
    "teen": "3",
    "تین": "3",
    "char": "4",
    "chaar": "4",
    "چار": "4",
    "panch": "5",
    "paanch": "5",
    "پانچ": "5",
    "chay": "6",
    "چھ": "6",
    "saat": "7",
    "سات": "7",
    "aath": "8",
    "آٹھ": "8",
    "nau": "9",
    "نو": "9",
    "das": "10",
    "دس": "10",
    "gyarah": "11",
    "barah": "12",
    "بارہ": "12",
    "pandrah": "15",
    "پندرہ": "15",
    "bees": "20",
    "بیس": "20",
    "pachees": "25",
    "پچیس": "25",
    "tees": "30",
    "تیس": "30",
    "chalis": "40",
    "چالیس": "40",
    "pentalis": "45",
    "پینتالیس": "45",
    "pachas": "50",
    "پچاس": "50",
    "sau": "100",
    "سو": "100",
    "one": "1",
    "two": "2",
    "three": "3",
    "four": "4",
    "five": "5",
    "six": "6",
    "seven": "7",
    "eight": "8",
    "nine": "9",
    "ten": "10",
    "twelve": "12",
    "twenty": "20",
    "thirty": "30",
    "forty": "40",
    "fifty": "50",
}

# Lottie Animation URLs (Free public LottieFiles JSONs; safely falls back offline)
LOTTIE_URLS = {
    "transcribe": "https://assets9.lottiefiles.com/packages/lf20_uu0x8lqv.json",
    "extract": "https://assets2.lottiefiles.com/packages/lf20_qp1q7mct.json",
    "success": "https://assets4.lottiefiles.com/packages/lf20_jbrw3hcz.json",
    "build": "https://assets10.lottiefiles.com/packages/lf20_w51pcehl.json",
}

# Navigation pages (Desktop Sidebar & Mobile Tabs share the exact same keys)
NAV_ITEMS = [
    "New Report",
    "Capture",
    "Transcript & AI Draft",
    "Review & Validate",
    "DPR Preview & Export",
    "Dashboard",
]
NAV_ICONS = [
    "file-earmark-plus",
    "mic-fill",
    "cpu-fill",
    "clipboard-check",
    "file-earmark-pdf-fill",
    "bar-chart-line-fill",
]

# --- Page Config (Must be the very first Streamlit command) ---
st.set_page_config(
    page_title=APP_TITLE,
    page_icon="🏗️",
    layout="wide",
    initial_sidebar_state="auto",
)


def inject_custom_css() -> None:
    """Inject premium colourful theme, glassmorphism cards, RTL fonts, and mobile 360px CSS."""
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Poppins:wght@500;600;700;800&family=Noto+Naskh+Arabic:wght@400;500;600;700&display=swap');

        :root {
            --primary: #FF6B35;
            --primary-dark: #E05320;
            --secondary: #004E89;
            --accent: #00C853;
            --warning: #FFB300;
            --danger: #D32F2F;
            --info: #0288D1;
            --purple: #7B2CBF;
            --teal: #00897B;
            --pink: #E91E63;
            --indigo: #3F51B5;
            --navy: #0F2027;
            --ink: #14213D;
            --muted: #52607A;
            --card-bg: rgba(255, 255, 255, 0.90);
            --radius: 18px;
            --shadow: 0 10px 30px rgba(15, 32, 39, 0.08);
            --shadow-hover: 0 16px 40px rgba(0, 78, 137, 0.14);
        }

        /* Global light-gradient canvas with subtle warmth & readability */
        .stApp {
            background: linear-gradient(135deg, #FFF8E7 0%, #E0F7FA 48%, #FFF3E0 100%);
            font-family: 'Inter', 'Segoe UI', sans-serif;
            color: var(--ink);
            overflow-x: hidden;
        }

        html, body, [class*="css"] {
            font-family: 'Inter', 'Segoe UI', sans-serif;
        }

        h1, h2, h3, h4 {
            font-family: 'Poppins', 'Inter', sans-serif !important;
            color: var(--navy) !important;
            letter-spacing: -0.02em;
        }

        /* Container spacing */
        .block-container {
            padding-top: 1.1rem !important;
            padding-bottom: 5.5rem !important;
            max-width: 1380px !important;
        }

        /* Animated Hero Gradient Banner */
        @keyframes gradientShift {
            0% { background-position: 0% 50%; }
            50% { background-position: 100% 50%; }
            100% { background-position: 0% 50%; }
        }
        @keyframes floatSlow {
            0%, 100% { transform: translateY(0px) rotate(0deg); }
            50% { transform: translateY(-9px) rotate(4deg); }
        }
        @keyframes fadeSlideUp {
            from { opacity: 0; transform: translateY(14px); }
            to { opacity: 1; transform: translateY(0px); }
        }
        @keyframes pulseDot {
            0%, 100% { opacity: 1; transform: scale(1); }
            50% { opacity: 0.35; transform: scale(1.3); }
        }

        .hero-banner {
            position: relative;
            overflow: hidden;
            border-radius: 22px;
            padding: 1.65rem 2rem;
            margin-bottom: 1.15rem;
            background: linear-gradient(120deg, #0F2027, #004E89, #1A659E, #FF6B35);
            background-size: 260% 260%;
            animation: gradientShift 11s ease infinite, fadeSlideUp 0.55s ease;
            box-shadow: 0 18px 42px rgba(0, 78, 137, 0.24);
            color: #FFFFFF !important;
        }
        .hero-banner h1 {
            color: #FFFFFF !important;
            margin: 0.15rem 0 0.35rem 0 !important;
            font-size: clamp(1.35rem, 2.7vw, 2.15rem) !important;
            font-weight: 800 !important;
            line-height: 1.18 !important;
        }
        .hero-subtitle {
            color: rgba(255, 255, 255, 0.92);
            font-size: clamp(0.9rem, 1.5vw, 1.05rem);
            margin: 0;
            font-weight: 500;
        }
        .hero-meta-row {
            display: flex;
            flex-wrap: wrap;
            gap: 0.5rem;
            margin-top: 0.85rem;
            align-items: center;
        }
        .hero-chip {
            display: inline-flex;
            align-items: center;
            gap: 0.35rem;
            padding: 0.28rem 0.72rem;
            border-radius: 999px;
            background: rgba(255, 255, 255, 0.16);
            backdrop-filter: blur(8px);
            border: 1px solid rgba(255, 255, 255, 0.24);
            color: #FFFFFF;
            font-size: 0.78rem;
            font-weight: 600;
        }
        .floating-icons {
            position: absolute;
            right: 1.5rem;
            top: 50%;
            transform: translateY(-50%);
            display: flex;
            gap: 0.85rem;
            font-size: 2.3rem;
            opacity: 0.22;
            pointer-events: none;
        }
        .floating-icon-1 { animation: floatSlow 4.2s ease-in-out infinite; }
        .floating-icon-2 { animation: floatSlow 5.1s ease-in-out infinite 0.7s; }
        .floating-icon-3 { animation: floatSlow 4.6s ease-in-out infinite 1.3s; }

        /* Principle / Accountability Disclaimer Strip */
        .principle-strip {
            background: rgba(255, 255, 255, 0.92);
            border-left: 5px solid #004E89;
            border-radius: 14px;
            padding: 0.72rem 1rem;
            margin-bottom: 1rem;
            box-shadow: 0 6px 20px rgba(0, 78, 137, 0.06);
            font-size: 0.88rem;
            color: #1B2A4A;
        }

        /* Glassmorphism Cards with Hover Lift */
        .glass-card {
            background: var(--card-bg);
            backdrop-filter: blur(12px);
            border-radius: var(--radius);
            padding: 1.15rem 1.3rem;
            margin-bottom: 0.95rem;
            box-shadow: var(--shadow);
            border: 1px solid rgba(255, 255, 255, 0.85);
            transition: transform 0.2s ease, box-shadow 0.2s ease;
            animation: fadeSlideUp 0.4s ease;
            color: var(--ink);
        }
        .glass-card:hover {
            transform: translateY(-2px);
            box-shadow: var(--shadow-hover);
        }

        /* Colour-Coded DPR Section Cards */
        .sec-card { border-left: 6px solid var(--primary); }
        .sec-progress { border-left-color: #FF6B35 !important; }
        .sec-manpower { border-left-color: #004E89 !important; }
        .sec-equipment { border-left-color: #7B2CBF !important; }
        .sec-materials { border-left-color: #00897B !important; }
        .sec-delays { border-left-color: #D32F2F !important; }
        .sec-safety { border-left-color: #00C853 !important; }
        .sec-photos { border-left-color: #E91E63 !important; }
        .sec-plan { border-left-color: #3F51B5 !important; }
        .sec-header { border-left-color: #0F2027 !important; }
        .sec-weather { border-left-color: #0288D1 !important; }
        .sec-signoff { border-left-color: #2E7D32 !important; }
        .sec-appendix { border-left-color: #607D8B !important; }

        .sec-title {
            font-family: 'Poppins', sans-serif;
            font-weight: 700;
            font-size: 1.05rem;
            color: #0F2027;
            margin-bottom: 0.35rem;
            display: flex;
            align-items: center;
            gap: 0.45rem;
        }

        /* Animated Workflow Stepper */
        .stepper-wrap {
            display: grid;
            grid-template-columns: repeat(6, 1fr);
            gap: 0.45rem;
            margin: 0.7rem 0 1.05rem 0;
        }
        .step-pill {
            text-align: center;
            padding: 0.52rem 0.3rem;
            border-radius: 12px;
            font-size: 0.76rem;
            font-weight: 700;
            background: rgba(255, 255, 255, 0.78);
            color: #52607A;
            border: 1.5px solid #D9E2EC;
            transition: all 0.2s ease;
        }
        .step-pill.done {
            background: linear-gradient(135deg, #00C853, #009624);
            color: #FFFFFF;
            border-color: transparent;
            box-shadow: 0 4px 12px rgba(0, 200, 83, 0.25);
        }
        .step-pill.active {
            background: linear-gradient(135deg, #FF6B35, #FF8E53);
            color: #FFFFFF;
            border-color: transparent;
            box-shadow: 0 4px 14px rgba(255, 107, 53, 0.32);
        }

        /* Status & Provenance Badges */
        .badge {
            display: inline-flex;
            align-items: center;
            gap: 0.3rem;
            padding: 0.22rem 0.65rem;
            border-radius: 999px;
            font-size: 0.75rem;
            font-weight: 700;
            white-space: nowrap;
        }
        .badge-draft { background: #E3F2FD; color: #004E89; border: 1px solid #90CAF9; }
        .badge-clarify { background: #FFF8E1; color: #B26A00; border: 1px solid #FFE082; }
        .badge-reviewed { background: #EDE7F6; color: #4A148C; border: 1px solid #B39DDB; }
        .badge-approved { background: #E8F5E9; color: #1B5E20; border: 1px solid #81C784; }
        .badge-source { background: #E0F2F1; color: #004D40; border: 1px solid #80CBC4; }
        .badge-edited { background: #E8EAF6; color: #1A237E; border: 1px solid #9FA8DA; }
        .badge-unconfirmed { background: #FFF3E0; color: #E65100; border: 1px solid #FFCC80; }
        .badge-conflict { background: #FFEBEE; color: #B71C1C; border: 1px solid #EF9A9A; }
        .badge-live { background: #FFEBEE; color: #C62828; border: 1px solid #EF9A9A; }
        .live-dot {
            width: 8px; height: 8px; border-radius: 50%;
            background: #D32F2F; display: inline-block;
            animation: pulseDot 1.2s infinite;
        }
        .proc-dot {
            width: 8px; height: 8px; border-radius: 50%;
            background: #0288D1; display: inline-block;
            animation: pulseDot 1s infinite;
        }

        /* Flag Cards */
        .flag-card {
            border-radius: 13px;
            padding: 0.78rem 1rem;
            margin-bottom: 0.6rem;
            font-size: 0.88rem;
            line-height: 1.45;
            color: #1A202C;
        }
        .flag-error { background: #FFEBEE; border-left: 5px solid #D32F2F; }
        .flag-warning { background: #FFF8E1; border-left: 5px solid #FFB300; }
        .flag-info { background: #E1F5FE; border-left: 5px solid #0288D1; }

        /* KPI Cards */
        .kpi-grid {
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 0.85rem;
            margin-bottom: 1rem;
        }
        .kpi-card {
            border-radius: 18px;
            padding: 1.05rem 1.15rem;
            color: #FFFFFF;
            box-shadow: 0 10px 24px rgba(15, 32, 39, 0.12);
            animation: fadeSlideUp 0.45s ease;
            transition: transform 0.2s ease;
        }
        .kpi-card:hover { transform: translateY(-3px); }
        .kpi-orange { background: linear-gradient(135deg, #FF6B35, #F7931E); }
        .kpi-blue { background: linear-gradient(135deg, #004E89, #0288D1); }
        .kpi-red { background: linear-gradient(135deg, #D32F2F, #E53935); }
        .kpi-teal { background: linear-gradient(135deg, #00897B, #00C853); }
        .kpi-label { font-size: 0.8rem; font-weight: 600; opacity: 0.92; }
        .kpi-value { font-family: 'Poppins', sans-serif; font-size: 2rem; font-weight: 800; line-height: 1.15; margin-top: 0.2rem; }
        .kpi-sub { font-size: 0.74rem; opacity: 0.88; margin-top: 0.18rem; }

        /* RTL & Multilingual Typography */
        .rtl-box {
            direction: rtl;
            unicode-bidi: isolate;
            text-align: right;
            font-family: 'Noto Naskh Arabic', 'Segoe UI', Tahoma, Arial, sans-serif;
            font-size: 1.06rem;
            line-height: 1.85;
            background: #F8FAFC;
            border-right: 4px solid #004E89;
            padding: 0.72rem 0.95rem;
            border-radius: 10px;
            color: #0F2027;
        }
        .ltr-quote {
            font-size: 0.9rem;
            background: #F8FAFC;
            border-left: 4px solid #00897B;
            padding: 0.62rem 0.85rem;
            border-radius: 10px;
            color: #14213D;
        }
        .quote-inline {
            font-family: 'Noto Naskh Arabic', 'Inter', sans-serif;
            font-size: 0.88rem;
            color: #37474F;
            background: #F1F5F9;
            padding: 0.16rem 0.45rem;
            border-radius: 6px;
        }

        /* Sidebar polish */
        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, #0F2027 0%, #1B3A4B 55%, #004E89 100%) !important;
        }
        section[data-testid="stSidebar"] * {
            color: #F8FAFC;
        }
        section[data-testid="stSidebar"] input,
        section[data-testid="stSidebar"] select,
        section[data-testid="stSidebar"] textarea {
            color: #0F2027 !important;
        }
        section[data-testid="stSidebar"] .stSelectbox div[data-baseweb="select"] span {
            color: #0F2027 !important;
        }
        section[data-testid="stSidebar"] button {
            color: #FFFFFF !important;
        }
        section[data-testid="stSidebar"] .stDownloadButton button {
            color: #FFFFFF !important;
        }

        /* Touch-friendly Gradient Buttons (min 48px height) */
        .stButton > button, .stDownloadButton > button {
            min-height: 48px !important;
            border-radius: 13px !important;
            font-weight: 700 !important;
            font-family: 'Poppins', 'Inter', sans-serif !important;
            transition: transform 0.15s ease, box-shadow 0.15s ease !important;
            border: none !important;
            box-shadow: 0 6px 16px rgba(15, 32, 39, 0.10) !important;
        }
        .stButton > button[kind="primary"] {
            background: linear-gradient(135deg, #FF6B35, #E05320) !important;
            color: #FFFFFF !important;
        }
        .stButton > button[kind="secondary"], .stDownloadButton > button {
            background: linear-gradient(135deg, #004E89, #0288D1) !important;
            color: #FFFFFF !important;
        }
        .stButton > button:hover, .stDownloadButton > button:hover {
            transform: translateY(-2px) !important;
            box-shadow: 0 10px 24px rgba(0, 78, 137, 0.22) !important;
        }

        /* Tabs polish */
        div[data-baseweb="tab-list"] {
            gap: 0.4rem;
            flex-wrap: wrap;
        }
        button[data-baseweb="tab"] {
            border-radius: 12px !important;
            padding: 0.55rem 0.9rem !important;
            font-weight: 600 !important;
            background: rgba(255, 255, 255, 0.78) !important;
            border: 1px solid #D9E2EC !important;
            color: #14213D !important;
            min-height: 44px !important;
        }
        button[data-baseweb="tab"][aria-selected="true"] {
            background: linear-gradient(135deg, #FF6B35, #FF8E53) !important;
            color: #FFFFFF !important;
            border-color: transparent !important;
        }

        /* Inputs & textareas crisp readability */
        .stTextInput input, .stTextArea textarea, .stDateInput input, .stSelectbox div[data-baseweb="select"] {
            border-radius: 12px !important;
            background-color: #FFFFFF !important;
            color: #0F2027 !important;
            font-size: 15.5px !important;
        }

        /* Clean DPR preview table */
        .dpr-table-wrap {
            width: 100%;
            overflow-x: auto;
            -webkit-overflow-scrolling: touch;
        }
        table.dpr-table {
            width: 100%;
            border-collapse: collapse;
            font-size: 0.88rem;
            background: #FFFFFF;
            border-radius: 10px;
            overflow: hidden;
        }
        table.dpr-table th {
            background: #0F2027;
            color: #FFFFFF;
            text-align: left;
            padding: 0.55rem 0.65rem;
            font-weight: 600;
            white-space: nowrap;
        }
        table.dpr-table td {
            border-bottom: 1px solid #E2E8F0;
            padding: 0.5rem 0.65rem;
            vertical-align: top;
            color: #1A202C;
        }
        table.dpr-table tr:nth-child(even) td {
            background: #F8FAFC;
        }

        /* Responsive Mobile 360px Support (FR-19) */
        @media (max-width: 768px) {
            .block-container {
                padding-left: 0.75rem !important;
                padding-right: 0.75rem !important;
                padding-top: 0.65rem !important;
                padding-bottom: 5rem !important;
            }
            .hero-banner {
                padding: 1.15rem 1.05rem;
                border-radius: 16px;
            }
            .floating-icons { display: none; }
            .stepper-wrap {
                grid-template-columns: repeat(3, 1fr);
                gap: 0.35rem;
            }
            .kpi-grid {
                grid-template-columns: repeat(2, 1fr);
                gap: 0.6rem;
            }
            .kpi-value { font-size: 1.55rem; }
            .glass-card {
                padding: 0.9rem 0.9rem;
                border-radius: 14px;
            }
            .stButton > button, .stDownloadButton > button {
                width: 100% !important;
                min-height: 50px !important;
            }
            div[data-testid="stHorizontalBlock"] {
                flex-wrap: wrap !important;
            }
        }
        @media (max-width: 420px) {
            .stepper-wrap {
                grid-template-columns: repeat(2, 1fr);
            }
            .step-pill { font-size: 0.7rem; padding: 0.42rem 0.25rem; }
            .hero-chip { font-size: 0.7rem; padding: 0.22rem 0.55rem; }
        }

        /* Mobile Sticky Bottom Quick-Action Bar */
        .mobile-sticky-note {
            display: none;
        }
        @media (max-width: 768px) {
            .mobile-sticky-note {
                display: block;
                position: fixed;
                bottom: 0; left: 0; right: 0;
                z-index: 999;
                background: rgba(15, 32, 39, 0.95);
                color: #FFFFFF;
                text-align: center;
                padding: 0.55rem 0.8rem;
                font-size: 0.8rem;
                font-weight: 600;
                border-top: 2px solid #FF6B35;
                backdrop-filter: blur(8px);
            }
        }

        /* Hide default footer clutter cleanly */
        footer { visibility: hidden; }
        </style>
        """,
        unsafe_allow_html=True,
    )


inject_custom_css()


# ==============================================================================
# 2. PYDANTIC SCHEMAS FOR STRICT LLM JSON VALIDATION
# ==============================================================================
class ActivityItem(BaseModel):
    activity: Optional[str] = None
    location: Optional[str] = None
    quantity: Optional[float] = None
    unit: Optional[str] = None
    status: Optional[str] = "Needs Confirmation"
    remarks: Optional[str] = None
    evidence_quote: Optional[str] = None
    provenance: str = "Source Transcript"
    category: str = "activity"


class ManpowerItem(BaseModel):
    trade: Optional[str] = None
    headcount: Optional[int] = None
    shift: Optional[str] = None
    evidence_quote: Optional[str] = None
    provenance: str = "Source Transcript"
    category: str = "resource"


class EquipmentItem(BaseModel):
    type: Optional[str] = None
    count: Optional[int] = None
    hours: Optional[str] = None
    status: Optional[str] = None
    evidence_quote: Optional[str] = None
    provenance: str = "Source Transcript"
    category: str = "resource"


class MaterialItem(BaseModel):
    material: Optional[str] = None
    quantity: Optional[float] = None
    unit: Optional[str] = None
    evidence_quote: Optional[str] = None
    provenance: str = "Source Transcript"
    category: str = "resource"


class DelayItem(BaseModel):
    activity: Optional[str] = None
    duration: Optional[str] = None
    cause: Optional[str] = None
    action: Optional[str] = None
    follow_up: Optional[str] = None
    evidence_quote: Optional[str] = None
    provenance: str = "Source Transcript"
    category: str = "delay"


class IssueItem(BaseModel):
    observation: Optional[str] = None
    location: Optional[str] = None
    duration: Optional[str] = None
    action: Optional[str] = None
    follow_up: Optional[str] = None
    responsible: Optional[str] = None
    evidence_quote: Optional[str] = None
    provenance: str = "Source Transcript"
    category: str = "issue"


class NextStepItem(BaseModel):
    planned_activity: Optional[str] = None
    dependency: Optional[str] = None
    evidence_quote: Optional[str] = None
    provenance: str = "Source Transcript"
    category: str = "next-step"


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
# 3. SESSION STATE INITIALIZATION (Auto-save across reruns)
# ==============================================================================
def make_report_no(report_date: dt.date, seq: int = 1) -> str:
    """Auto-generate unique DPR reference number e.g. DPR-2026-12-19-001."""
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


def init_session_state() -> None:
    """Initialize all session state variables cleanly so report never disappears on rerun."""
    today = dt.date.today()
    defaults: Dict[str, Any] = {
        "nav_page": "New Report",
        "project_meta": {
            "project_name": "",
            "site_location": "",
            "report_date": today,
            "report_no": make_report_no(today, 1),
            "prepared_by": "",
            "reviewed_by": "",
            "weather": "",
        },
        "selected_language": "Auto-Detect",
        "detected_language": "Not detected yet",
        "transcript_confidence": None,  # None means not supplied by API
        "whisper_model": DEFAULT_WHISPER_MODEL,
        "llm_model": DEFAULT_LLM_MODEL,
        "available_whisper_models": list(FREE_WHISPER_MODELS),
        "available_llm_models": list(FREE_LLM_MODELS),
        "model_used_last": "",
        "audio_bytes": None,
        "audio_filename": "",
        "audio_source": "",  # "upload" | "recorded" | "demo"
        "audio_error": None,
        "original_transcript": "",
        "corrected_transcript": "",
        "normalized_transcript": "",
        "transcription_mode": "",  # "groq" | "manual" | "demo"
        "extraction_mode": "",  # "groq" | "fallback" | "demo"
        "last_api_error": None,
        "photos": [],  # list of dicts: {id, filename, bytes, ext, caption, activity_ref, capture_date, is_demo}
        "dpr_data": empty_dpr_data(),
        "validation_flags": [],
        "clarification_round": 0,
        "clarification_history": [],  # list of {round, q_list, answers}
        "approval_status": "Draft",
        "approval_timestamp": "",
        "reviewer_comments": "",
        "is_demo_loaded": False,
        "saved_reports": [],  # Session archive for Dashboard two-date comparison
        "groq_api_key_input": "",
        "just_approved": False,
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


init_session_state()


# ==============================================================================
# 4. HELPER FUNCTIONS: UI, RTL, NORMALIZE, TRANSCRIBE, EXTRACT, VALIDATE, PDF
# ==============================================================================
def get_groq_api_key() -> str:
    """Safely load Groq API key from st.secrets, env var, or sidebar input (never hardcoded)."""
    user_key = st.session_state.get("groq_api_key_input", "").strip()
    if user_key:
        return user_key
    try:
        secret_key = st.secrets.get("GROQ_API_KEY", "")
        if secret_key:
            return str(secret_key).strip()
    except Exception:
        pass
    env_key = os.getenv("GROQ_API_KEY", "").strip()
    return env_key


def is_rtl_text(text: str) -> bool:
    """Detect Arabic/Urdu/Sindhi/Punjabi Shahmukhi/Pashto script characters."""
    if not text:
        return False
    arabic_chars = len(re.findall(r"[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF]", text))
    return arabic_chars >= 2


def safe_esc(value: Any, fallback: str = "Not Reported") -> str:
    """HTML-escape any dynamic text to prevent broken markup or XSS."""
    if value is None:
        return fallback
    s = str(value).strip()
    if not s or s.lower() in {"none", "nan", "null"}:
        return fallback
    return html.escape(s)


def render_quote_html(quote: Optional[str]) -> str:
    """Render original-language quote cleanly with RTL support for Arabic-script text."""
    if not quote or not str(quote).strip():
        return '<span style="color:#78909C;">—</span>'
    q = html.escape(str(quote).strip())
    if is_rtl_text(quote):
        return f'<div dir="rtl" class="quote-inline" style="text-align:right;">“{q}”</div>'
    return f'<span class="quote-inline">“{q}”</span>'


def provenance_badge_html(prov: str) -> str:
    """Return colour-coded provenance pill HTML."""
    p = (prov or "Unconfirmed").strip()
    if p == "Source Transcript":
        return '<span class="badge badge-source">🎙 Source Transcript</span>'
    if p == "User-Edited":
        return '<span class="badge badge-edited">✏️ User-Edited</span>'
    return '<span class="badge badge-unconfirmed">❔ Unconfirmed</span>'


def status_badge_html(status: str) -> str:
    """Return approval status badge HTML."""
    s = status or "Draft"
    if s == "Approved":
        return '<span class="badge badge-approved">✅ Approved</span>'
    if s == "Reviewed":
        return '<span class="badge badge-reviewed">👁 Reviewed</span>'
    if s == "Needs Clarification":
        return '<span class="badge badge-clarify">⚠️ Needs Clarification</span>'
    return '<span class="badge badge-draft">📝 Draft</span>'


@st.cache_data(ttl=3600, show_spinner=False)
def load_lottie_url(url: str) -> Optional[Dict[str, Any]]:
    """Fetch Lottie animation JSON safely with short timeout; return None if offline."""
    try:
        r = requests.get(url, timeout=3)
        if r.status_code == 200:
            return r.json()
    except Exception:
        return None
    return None


def show_lottie(anim_key: str, height: int = 120, fallback_emoji: str = "🏗️", caption: str = "") -> None:
    """Display Lottie animation if available, otherwise clean animated emoji fallback."""
    if LOTTIE_AVAILABLE and anim_key in LOTTIE_URLS:
        data = load_lottie_url(LOTTIE_URLS[anim_key])
        if data:
            st_lottie(data, height=height, key=f"lottie_{anim_key}_{id(data)}_{time.time_ns() % 10000}")
            if caption:
                st.caption(caption)
            return
    st.markdown(
        f"""
        <div style="text-align:center; padding:0.4rem;">
            <span style="font-size:2.4rem; display:inline-block; animation:floatSlow 2.5s infinite;">{fallback_emoji}</span>
            <div style="font-size:0.85rem; font-weight:600; color:#004E89;">{html.escape(caption)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def compute_workflow_progress() -> Tuple[int, List[Tuple[str, str]]]:
    """Compute step completion states & overall % for the 6-step bounded workflow."""
    has_capture = bool(
        st.session_state["project_meta"].get("project_name", "").strip()
        or st.session_state["audio_bytes"]
        or st.session_state["photos"]
        or st.session_state["original_transcript"].strip()
    )
    has_transcript = bool(st.session_state["corrected_transcript"].strip() or st.session_state["original_transcript"].strip())
    d = st.session_state["dpr_data"]
    has_extract = any(d.get(k) for k in ("activities", "manpower", "equipment", "materials", "delays", "issues", "next_steps"))
    has_validate = bool(has_extract or st.session_state["validation_flags"])
    is_approved = st.session_state["approval_status"] == "Approved"
    is_reviewed = st.session_state["approval_status"] in {"Reviewed", "Approved"}

    states = [
        ("1. Capture", "done" if has_capture else "active"),
        ("2. Transcribe", "done" if has_transcript else ("active" if has_capture else "")),
        ("3. Extract", "done" if has_extract else ("active" if has_transcript else "")),
        ("4. Validate", "done" if has_validate and has_extract else ("active" if has_extract else "")),
        ("5. Approve", "done" if is_approved else ("active" if is_reviewed or has_validate else "")),
        ("6. Generate", "done" if is_approved else ("active" if has_extract else "")),
    ]
    pct = 0
    if has_capture:
        pct = 20
    if has_transcript:
        pct = 40
    if has_extract:
        pct = 60
    if has_validate:
        pct = 80
    if is_approved:
        pct = 100
    return pct, states


def render_hero_and_stepper() -> None:
    """Render animated gradient hero banner, accountability note, and 6-step progress stepper."""
    status = st.session_state["approval_status"]
    rno = st.session_state["project_meta"].get("report_no", "—")
    pct, states = compute_workflow_progress()

    st.markdown(
        f"""
        <div class="hero-banner">
            <div class="floating-icons">
                <span class="floating-icon-1">🏗️</span>
                <span class="floating-icon-2">📋</span>
                <span class="floating-icon-3">🦺</span>
            </div>
            <div style="font-size:0.76rem; font-weight:700; letter-spacing:0.08em; text-transform:uppercase; opacity:0.9;">
                PakAngels Cohort 12 • {PRD_DOC_REF}
            </div>
            <h1>🏗️ {APP_TITLE}</h1>
            <p class="hero-subtitle">{APP_SUBTITLE}</p>
            <div class="hero-meta-row">
                <span class="hero-chip">📄 {html.escape(rno)}</span>
                <span class="hero-chip">🏷️ Status: {html.escape(status)}</span>
                <span class="hero-chip">🇵🇰 Tier 1: UR • EN • SD • PA • PS</span>
                <span class="hero-chip">⚡ Progress: {pct}%</span>
            </div>
        </div>
        <div class="principle-strip">
            <strong>🛡️ Accountability & Safety Notice (MVP Prototype):</strong>
            AI prepares &amp; organizes site facts — the <b>responsible engineer remains accountable</b>.
            Missing facts stay blank / <i>"Not Reported"</i> / <i>"Needs Confirmation"</i>.
            This app does <b>NOT</b> certify structural safety, quality, or make contractual decisions.
            Session-only storage (no permanent database).
        </div>
        """,
        unsafe_allow_html=True,
    )

    pills_html = "".join(f'<div class="step-pill {cls}">{label}</div>' for label, cls in states)
    st.markdown(f'<div class="stepper-wrap">{pills_html}</div>', unsafe_allow_html=True)
    st.progress(pct / 100.0)


def normalize_transcript(raw_text: str) -> str:
    """
    Stage B: Normalization.
    Preserve original text separately; generate a normalized helper copy that maps
    common Roman Urdu/Urdu numeric words and construction terminology for cleaner extraction.
    """
    if not raw_text:
        return ""
    text = raw_text.strip()
    # Replace whole numeric words safely
    tokens = text.split()
    out_tokens: List[str] = []
    for tok in tokens:
        clean = tok.strip(",.;:،۔!?\"'()").lower()
        if clean in NUMBER_WORDS:
            out_tokens.append(tok.replace(tok.strip(",.;:،۔!?\"'()"), NUMBER_WORDS[clean]))
        else:
            out_tokens.append(tok)
    norm = " ".join(out_tokens)

    # Append glossary normalization hints (without destroying original words!)
    hits: List[str] = []
    low = norm.lower()
    for term, canonical in CONSTRUCTION_GLOSSARY.items():
        if term in low and canonical not in hits:
            hits.append(f"{term}->{canonical}")
    if hits:
        return f"{norm}\n[Glossary Terms Detected: {', '.join(hits[:20])}]"
    return norm


def transcribe_audio(
    audio_bytes: bytes,
    filename: str,
    language_label: str,
    api_key: str,
    whisper_model: str = DEFAULT_WHISPER_MODEL,
) -> Dict[str, Any]:
    """
    Stage A: Groq Whisper Speech-to-Text.
    Returns dict: {ok, text, language, confidence, error, retryable}
    Never crashes; gracefully catches HTTP 429, timeout, invalid key, bad audio.
    """
    if not GROQ_SDK_AVAILABLE:
        return {
            "ok": False,
            "error": "Groq SDK not installed. Install `groq` or type/paste transcript manually.",
            "retryable": False,
        }
    if not api_key:
        return {
            "ok": False,
            "error": "Groq API key missing! Sidebar mein apni key dalein ya manual/demo transcript use karein.",
            "retryable": False,
        }
    if not audio_bytes:
        return {"ok": False, "error": "No audio data found. Please record or upload an audio file.", "retryable": False}
    if len(audio_bytes) > MAX_AUDIO_BYTES:
        return {
            "ok": False,
            "error": f"File exceeds {MAX_AUDIO_MB} MB Groq limit ({len(audio_bytes)/(1024*1024):.1f} MB). Please compress or trim.",
            "retryable": False,
        }

    ext = Path(filename).suffix.lower().lstrip(".") or "webm"
    if ext not in ALLOWED_AUDIO_EXTS:
        return {
            "ok": False,
            "error": f"Unsupported audio format '.{ext}'. Allowed: {', '.join(ALLOWED_AUDIO_EXTS)}.",
            "retryable": False,
        }

    lang_meta = LANGUAGES.get(language_label, LANGUAGES["Auto-Detect"])
    lang_code = lang_meta.get("code")

    try:
        client = Groq(api_key=api_key, timeout=60.0)
        kwargs: Dict[str, Any] = {
            "model": whisper_model,
            "file": (filename or f"voice_note.{ext}", audio_bytes),
            "response_format": "verbose_json",
            "temperature": 0.0,
        }
        if lang_code:
            kwargs["language"] = lang_code

        transcription = client.audio.transcriptions.create(**kwargs)
        text = getattr(transcription, "text", None) or (transcription.get("text") if isinstance(transcription, dict) else "")
        detected_lang = (
            getattr(transcription, "language", None)
            or (transcription.get("language") if isinstance(transcription, dict) else None)
            or language_label
        )

        # Derive confidence honestly from segment avg_logprob when returned by verbose_json
        segments = getattr(transcription, "segments", None)
        if segments is None and isinstance(transcription, dict):
            segments = transcription.get("segments")
        confidence_str: Optional[str] = None
        if segments and isinstance(segments, list):
            logprobs = []
            for seg in segments:
                lp = seg.get("avg_logprob") if isinstance(seg, dict) else getattr(seg, "avg_logprob", None)
                if isinstance(lp, (int, float)):
                    logprobs.append(lp)
            if logprobs:
                avg_lp = sum(logprobs) / len(logprobs)
                pct = max(0.0, min(100.0, math.exp(avg_lp) * 100.0))
                confidence_str = f"{pct:.0f}%"

        if not text or not str(text).strip():
            return {
                "ok": False,
                "error": "Whisper returned an empty transcript. Audio may be silent or noisy — try re-recording or typing manually.",
                "retryable": True,
            }

        return {
            "ok": True,
            "text": str(text).strip(),
            "language": str(detected_lang),
            "confidence": confidence_str,
            "error": None,
            "retryable": False,
        }

    except Exception as exc:
        msg = str(exc)
        low = msg.lower()
        if "429" in msg or "rate limit" in low or "quota" in low:
            return {
                "ok": False,
                "error": "Groq API rate limit / quota exceeded (HTTP 429). Wait a moment and click Retry, or paste transcript manually.",
                "retryable": True,
            }
        if "401" in msg or "invalid api key" in low or "authentication" in low:
            return {
                "ok": False,
                "error": "Invalid Groq API Key (HTTP 401). Please double-check your key in sidebar or Streamlit secrets.",
                "retryable": False,
            }
        if "timeout" in low or "timed out" in low:
            return {
                "ok": False,
                "error": "Groq API request timed out. Check your internet connection and click Retry, or use manual transcript.",
                "retryable": True,
            }
        return {
            "ok": False,
            "error": f"Transcription failed: {msg[:240]}. You can Retry or paste the transcript manually.",
            "retryable": True,
        }


def _safe_float(val: Any) -> Optional[float]:
    if val is None or val == "" or str(val).lower() in {"null", "none", "nan"}:
        return None
    try:
        return float(str(val).replace(",", "").strip())
    except Exception:
        return None


def _safe_int(val: Any) -> Optional[int]:
    f = _safe_float(val)
    return int(round(f)) if f is not None else None


def fetch_available_groq_models(api_key: str) -> Tuple[List[str], List[str], Optional[str]]:
    """
    Query Groq's free `models.list()` endpoint to detect active STT & LLM models
    enabled on the user's own Groq Free-Tier account (zero paid assumptions).
    """
    if not GROQ_SDK_AVAILABLE:
        return list(FREE_WHISPER_MODELS), list(FREE_LLM_MODELS), "Groq SDK not installed."
    if not api_key:
        return list(FREE_WHISPER_MODELS), list(FREE_LLM_MODELS), "Add your free Groq API key first."
    try:
        client = Groq(api_key=api_key, timeout=20.0)
        resp = client.models.list()
        ids = sorted({m.id for m in getattr(resp, "data", []) if getattr(m, "id", None)})
        stt = [m for m in ids if "whisper" in m.lower() and "distil" not in m.lower()]
        # Exclude audio/guard/moderation/embedding-only models from extraction dropdown
        skip_kw = ("whisper", "tts", "guard", "safeguard", "embed", "rerank", "moderation", "playai", "orpheus")
        llm = [m for m in ids if not any(k in m.lower() for k in skip_kw)]
        # Keep preferred free-tier models at top if present
        stt_sorted = [m for m in FREE_WHISPER_MODELS if m in stt] + [m for m in stt if m not in FREE_WHISPER_MODELS]
        llm_sorted = [m for m in FREE_LLM_MODELS if m in llm] + [m for m in llm if m not in FREE_LLM_MODELS]
        return (
            stt_sorted or list(FREE_WHISPER_MODELS),
            llm_sorted or list(FREE_LLM_MODELS),
            None,
        )
    except Exception as exc:
        return list(FREE_WHISPER_MODELS), list(FREE_LLM_MODELS), f"Could not fetch models: {str(exc)[:140]}"


def _clean_json_text(raw: str) -> str:
    """Strip optional <think>...</think> reasoning tags and ```json markdown fences."""
    s = (raw or "").strip()
    s = re.sub(r"<think>.*?</think>", "", s, flags=re.DOTALL | re.IGNORECASE).strip()
    if s.startswith("```"):
        s = re.sub(r"^```(?:json)?\s*", "", s, flags=re.IGNORECASE)
        s = re.sub(r"\s*```$", "", s)
    # Extract outermost JSON object if surrounded by extra prose
    first_brace = s.find("{")
    last_brace = s.rfind("}")
    if first_brace != -1 and last_brace > first_brace:
        s = s[first_brace : last_brace + 1]
    return s.strip()


def extract_with_groq(
    transcript: str,
    language_label: str,
    api_key: str,
    llm_model: str = DEFAULT_LLM_MODEL,
) -> Dict[str, Any]:
    """
    Stage C: Strict JSON-Schema Extraction via Groq Free-Tier Open-Weight LLM.
    Automatically rotates to backup free-tier models if the selected model is
    rate-limited (429), unavailable (404), or restricted (403).
    Validates output with Pydantic v2 so malformed JSON never breaks the UI.
    """
    if not GROQ_SDK_AVAILABLE:
        return {"ok": False, "error": "Groq SDK not installed. Using offline fallback extractor.", "retryable": False}
    if not api_key:
        return {"ok": False, "error": "No Groq API key provided. Using free offline rule-based fallback extractor.", "retryable": False}
    if not transcript or not transcript.strip():
        return {"ok": False, "error": "Transcript is empty. Capture voice or type a site update first.", "retryable": False}

    normalized = normalize_transcript(transcript)

    system_prompt = (
        "You are a construction DPR extraction engine. "
        "Extract ONLY facts explicitly present in the transcript. "
        "NEVER infer, guess, estimate, or invent missing quantities, locations, units, causes, dates, shifts, trades, or progress percentages. "
        "If a field is not stated in the transcript, use null. "
        "If the transcript contains TWO DIFFERENT or conflicting values for the same activity quantity or same trade headcount, "
        "KEEP BOTH entries in the respective array AND add an entry in `conflicts` describing both values. Never silently pick one. "
        "Preserve original-language words verbatim inside `evidence_quote` (e.g. Urdu/Sindhi/Punjabi/Pashto/Roman Urdu). "
        "Write activity descriptions, causes, and observations in concise English while keeping original quotes intact. "
        "Do NOT certify safety, structural adequacy, or quality. "
        "Return ONLY valid JSON matching this exact schema:\n"
        "{\n"
        '  "activities": [{"activity": str|null, "location": str|null, "quantity": number|null, "unit": str|null, "status": str|null, "remarks": str|null, "evidence_quote": str|null}],\n'
        '  "manpower": [{"trade": str|null, "headcount": integer|null, "shift": str|null, "evidence_quote": str|null}],\n'
        '  "equipment": [{"type": str|null, "count": integer|null, "hours": str|null, "status": str|null, "evidence_quote": str|null}],\n'
        '  "materials": [{"material": str|null, "quantity": number|null, "unit": str|null, "evidence_quote": str|null}],\n'
        '  "delays": [{"activity": str|null, "duration": str|null, "cause": str|null, "action": str|null, "follow_up": str|null, "evidence_quote": str|null}],\n'
        '  "issues": [{"observation": str|null, "location": str|null, "duration": str|null, "action": str|null, "follow_up": str|null, "responsible": str|null, "evidence_quote": str|null}],\n'
        '  "next_steps": [{"planned_activity": str|null, "dependency": str|null, "evidence_quote": str|null}],\n'
        '  "missing_fields": [str],\n'
        '  "conflicts": [{"field": str, "description": str, "values": [str], "evidence_quote": str|null}],\n'
        '  "detected_language": str,\n'
        '  "confidence": str|null\n'
        "}"
    )

    user_prompt = (
        f"Selected language hint: {language_label}\n"
        f"ORIGINAL TRANSCRIPT:\n\"\"\"\n{transcript}\n\"\"\"\n\n"
        f"NORMALIZED REFERENCE (for terms/numbers only — quote original text in evidence_quote):\n\"\"\"\n{normalized}\n\"\"\""
    )

    # Try selected model first, then remaining free-tier models as automatic fallback
    candidates = [llm_model] + [m for m in FREE_LLM_MODELS if m != llm_model]
    last_err = ""

    try:
        client = Groq(api_key=api_key, timeout=60.0)
    except Exception as exc:
        return {"ok": False, "error": f"Groq client init error: {str(exc)[:180]}", "retryable": True}

    for model_id in candidates:
        try:
            resp = client.chat.completions.create(
                model=model_id,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=0.0,
                response_format={"type": "json_object"},
            )
            raw_json = _clean_json_text(resp.choices[0].message.content or "{}")
            parsed = json.loads(raw_json)

            # Clean empty/string numeric coercions prior to strict Pydantic check
            for a in parsed.get("activities", []) or []:
                a["quantity"] = _safe_float(a.get("quantity"))
            for m in parsed.get("manpower", []) or []:
                m["headcount"] = _safe_int(m.get("headcount"))
            for e in parsed.get("equipment", []) or []:
                e["count"] = _safe_int(e.get("count"))
            for mat in parsed.get("materials", []) or []:
                mat["quantity"] = _safe_float(mat.get("quantity"))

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
            return {
                "ok": True,
                "data": data,
                "model_used": model_id,
                "detected_language": validated.detected_language or language_label,
                "confidence": validated.confidence,
                "error": None,
                "retryable": False,
            }
        except ValidationError as ve:
            last_err = f"Model `{model_id}` JSON failed strict schema ({ve.error_count()} errors)."
            continue
        except json.JSONDecodeError:
            last_err = f"Model `{model_id}` returned invalid JSON."
            continue
        except Exception as exc:
            msg = str(exc)
            low = msg.lower()
            if "401" in msg or "invalid api key" in low or "authentication" in low:
                return {
                    "ok": False,
                    "error": "Invalid Groq API Key (HTTP 401). Please update your free key in sidebar or Streamlit secrets.",
                    "retryable": False,
                }
            if "429" in msg or "rate limit" in low or "quota" in low:
                last_err = f"`{model_id}` hit free-tier rate limit (HTTP 429)."
                continue
            if "404" in msg or "403" in msg or "decommission" in low or "not found" in low or "does not exist" in low:
                last_err = f"`{model_id}` unavailable on this free-tier key."
                continue
            if "timeout" in low or "timed out" in low:
                last_err = f"`{model_id}` timed out."
                continue
            last_err = f"`{model_id}` error: {msg[:180]}"
            continue

    return {
        "ok": False,
        "error": f"All free-tier Groq models unavailable ({last_err}). Switched to offline Rule-Based Fallback Extractor.",
        "retryable": True,
    }


def _normalize_unit(unit_raw: str) -> str:
    u = unit_raw.strip().lower()
    mapping = {
        "cubic meter": "m³",
        "cubic meters": "m³",
        "cubic metre": "m³",
        "cubic metres": "m³",
        "cum": "m³",
        "m3": "m³",
        "m³": "m³",
        "cft": "cft",
        "cubic feet": "cft",
        "cubic foot": "cft",
        "sqft": "sqft",
        "sq ft": "sqft",
        "square feet": "sqft",
        "sqm": "m²",
        "m2": "m²",
        "m²": "m²",
        "square meter": "m²",
        "square meters": "m²",
        "bag": "bags",
        "bags": "bags",
        "ton": "ton",
        "tons": "ton",
        "kg": "kg",
        "kgs": "kg",
        "liter": "L",
        "liters": "L",
        "litre": "L",
        "litres": "L",
        "rft": "rft",
        "meter": "m",
        "meters": "m",
        "nos": "nos",
    }
    return mapping.get(u, unit_raw.strip())


def fallback_extractor(transcript: str, language_label: str = "Auto-Detect") -> Dict[str, Any]:
    """
    Deterministic Rule-Based Fallback Extractor (NO API KEY NEEDED!).
    Uses regex + glossary keywords to extract ONLY explicitly stated facts:
    activities, quantities, units, locations, manpower, equipment, delays, issues, next steps.
    Preserves conflicting values instead of silently choosing one.
    """
    text = (transcript or "").strip()
    if not text:
        return empty_dpr_data()

    # Create a light number-word replaced copy for matching while quoting original
    norm_text = text
    for word, digit in NUMBER_WORDS.items():
        if is_rtl_text(word):
            norm_text = norm_text.replace(word, digit)
        else:
            norm_text = re.sub(rf"\b{re.escape(word)}\b", digit, norm_text, flags=re.IGNORECASE)

    # Split into rough clauses for localized evidence quotes
    clauses = [c.strip() for c in re.split(r"[\n\.۔;]+", text) if c.strip()]

    def find_quote(pattern: str) -> str:
        for c in clauses:
            if re.search(pattern, c, flags=re.IGNORECASE):
                return c[:220]
        return text[:220]

    # --- 1. Location detection (strict: leave None if not stated!) ---
    loc_parts: List[str] = []
    block_m = re.search(r"\b(Block\s+[A-Z0-9-]+|Sector\s+[A-Z0-9-]+|Zone\s+[A-Z0-9-]+|Grid\s+[A-Z0-9-]+|Plot\s+[A-Z0-9-]+)\b", norm_text, re.IGNORECASE)
    if block_m:
        loc_parts.append(block_m.group(1).title())
    floor_m = re.search(r"\b(ground floor|basement|\d+(?:st|nd|rd|th)\s*floor|roof\s*slab)\b", norm_text, re.IGNORECASE)
    if floor_m:
        fl_raw = floor_m.group(1).strip()
        fl_clean = re.sub(r"(\d+)(ST|ND|RD|TH)\b", lambda mm: mm.group(1) + mm.group(2).lower(), fl_raw.title())
        loc_parts.append(fl_clean)
    location_val = ", ".join(loc_parts) if loc_parts else None

    # --- 2. Activity & Quantity detection (preserve multiple/conflicting quantities!) ---
    activity_patterns = [
        (r"slab.{0,25}concrete|concrete.{0,25}slab|سلیب.{0,20}کنکریٹ", "Slab concrete pouring"),
        (r"concrete\s*pour\w*|concrete\s+hua|کنکریٹ", "Concrete pouring"),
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
    detected_activity_name: Optional[str] = None
    detected_activity_quote = ""
    for pat, name in activity_patterns:
        if re.search(pat, norm_text, re.IGNORECASE):
            detected_activity_name = name
            detected_activity_quote = find_quote(pat)
            break

    qty_pattern = re.compile(
        r"(\d+(?:\.\d+)?)\s*(cubic\s*meters?|cubic\s*metres?|cubic\s*feet|cubic\s*foot|square\s*meters?|square\s*feet|sq\s*ft|cum|cft|sqft|sqm|m3|m³|m2|m²|rft|bags?|tons?|kgs?|liters?|litres?)\b",
        re.IGNORECASE,
    )
    qty_matches = list(qty_pattern.finditer(norm_text))

    activities: List[Dict[str, Any]] = []
    materials: List[Dict[str, Any]] = []

    if qty_matches:
        for m in qty_matches:
            qty_val = float(m.group(1))
            unit_val = _normalize_unit(m.group(2))
            snippet = norm_text[max(0, m.start() - 35) : min(len(norm_text), m.end() + 35)].strip()
            # Separate clear material items (cement bags, steel tons/kg) from progress activity
            if unit_val in {"bags", "ton", "kg"} and re.search(r"cement|steel|sand|crush|aggregate|simit|سیمنٹ|سریا", snippet, re.IGNORECASE):
                mat_m = re.search(r"(cement|steel|sand|crush|aggregate|rebar|سیمنٹ|سریا)", snippet, re.IGNORECASE)
                materials.append(
                    {
                        "material": mat_m.group(1).title() if mat_m else "Material (Confirm)",
                        "quantity": qty_val,
                        "unit": unit_val,
                        "evidence_quote": snippet,
                        "provenance": "Source Transcript",
                        "category": "resource",
                    }
                )
            else:
                status_val = "Completed" if re.search(r"\bhua\b|completed|done|poured|finished|ہوا|مکمل|کیا", norm_text, re.IGNORECASE) else "Needs Confirmation"
                activities.append(
                    {
                        "activity": detected_activity_name,
                        "location": location_val,
                        "quantity": qty_val,
                        "unit": unit_val,
                        "status": status_val,
                        "remarks": None,
                        "evidence_quote": snippet if snippet else detected_activity_quote,
                        "provenance": "Source Transcript",
                        "category": "activity",
                    }
                )
    elif detected_activity_name:
        status_val = "Completed" if re.search(r"\bhua\b|completed|done|poured|finished|ہوا|مکمل|کیا", norm_text, re.IGNORECASE) else "Needs Confirmation"
        activities.append(
            {
                "activity": detected_activity_name,
                "location": location_val,
                "quantity": None,
                "unit": None,
                "status": status_val,
                "remarks": None,
                "evidence_quote": detected_activity_quote,
                "provenance": "Source Transcript",
                "category": "activity",
            }
        )

    # --- 3. Manpower detection (English, Roman Urdu, Urdu) ---
    manpower_patterns = [
        (r"(\d+)\s*(mazdoor|mazdur|workers?|labour|labor|مزدور)", "Labor / Mazdoor"),
        (r"(\d+)\s*(mistri|masons?|مستری)", "Mason / Mistri"),
        (r"(\d+)\s*(helpers?|ہیلپر)", "Helper"),
        (r"(\d+)\s*(thekedar|contractors?|ٹھیکیدار)", "Contractor / Thekedar"),
        (r"(\d+)\s*(carpenters?)", "Carpenter"),
        (r"(\d+)\s*(bar\s*benders?|steel\s*fixers?)", "Bar Bender"),
        (r"(\d+)\s*(electricians?)", "Electrician"),
        (r"(\d+)\s*(plumbers?)", "Plumber"),
        (r"(\d+)\s*(engineers?)", "Engineer"),
    ]
    manpower: List[Dict[str, Any]] = []
    shift_val = None
    if re.search(r"\bnight\s*shift\b|رات", norm_text, re.IGNORECASE):
        shift_val = "Night"
    elif re.search(r"\bday\s*shift\b|morning\s*shift\b|دن", norm_text, re.IGNORECASE):
        shift_val = "Day"

    for pat, trade_name in manpower_patterns:
        for m in re.finditer(pat, norm_text, re.IGNORECASE):
            snippet = norm_text[max(0, m.start() - 25) : min(len(norm_text), m.end() + 25)].strip()
            manpower.append(
                {
                    "trade": trade_name,
                    "headcount": int(m.group(1)),
                    "shift": shift_val,
                    "evidence_quote": snippet,
                    "provenance": "Source Transcript",
                    "category": "resource",
                }
            )

    # --- 4. Equipment detection ---
    equip_patterns = [
        (r"(\d+)\s*(concrete\s*pumps?|pumps?|پمپ)", "Concrete Pump"),
        (r"(\d+)\s*(mixers?|مکسر)", "Concrete Mixer"),
        (r"(\d+)\s*(vibrators?|وائبریٹر)", "Concrete Vibrator"),
        (r"(\d+)\s*(cranes?|کرین)", "Crane"),
        (r"(\d+)\s*(excavators?)", "Excavator"),
        (r"(\d+)\s*(dumpers?|trucks?)", "Dumper Truck"),
        (r"(\d+)\s*(jcb|backhoes?)", "Backhoe / JCB"),
        (r"(\d+)\s*(generators?|جنریٹر)", "Generator"),
    ]
    equipment: List[Dict[str, Any]] = []
    for pat, eq_name in equip_patterns:
        for m in re.finditer(pat, norm_text, re.IGNORECASE):
            snippet = norm_text[max(0, m.start() - 25) : min(len(norm_text), m.end() + 25)].strip()
            equipment.append(
                {
                    "type": eq_name,
                    "count": int(m.group(1)),
                    "hours": None,
                    "status": "Reported On Site",
                    "evidence_quote": snippet,
                    "provenance": "Source Transcript",
                    "category": "resource",
                }
            )

    # --- 5. Delay / Blocker detection ---
    delays: List[Dict[str, Any]] = []
    has_delay_kw = bool(re.search(r"delay|stop|band\s*raha|ruka|interrupt|hold|بند\s*رہا|تاخیر|خرابی", norm_text, re.IGNORECASE))
    if has_delay_kw:
        dur_m = re.search(r"(\d+(?:\.\d+)?)\s*(ghanta|ghante|ghantay|hours?|hrs?|min|minutes?|گھنٹے|گھنٹہ)", norm_text, re.IGNORECASE)
        duration_val = f"{dur_m.group(1)} {'hours' if any(k in dur_m.group(2).lower() for k in ['ghant', 'hour', 'hr', 'گھنٹ']) else 'minutes'}" if dur_m else None

        cause_val: Optional[str] = None
        if re.search(r"rain|baarish|barish|بارش", norm_text, re.IGNORECASE):
            cause_val = "Rain"
        elif re.search(r"electricity|power|bijli|light|بجلی", norm_text, re.IGNORECASE):
            cause_val = "Electricity / power failure"
        elif re.search(r"material\s*short|cement\s*short|late\s*delivery", norm_text, re.IGNORECASE):
            cause_val = "Material delivery / shortage"
        elif re.search(r"machine|pump\s*fail|breakdown", norm_text, re.IGNORECASE):
            cause_val = "Equipment breakdown"
        elif re.search(r"strike|labour\s*short", norm_text, re.IGNORECASE):
            cause_val = "Labor shortage / stoppage"

        delay_quote = find_quote(r"delay|rain|baarish|electricity|bijli|band\s*raha|بارش|بجلی|گھنٹے|تاخیر")
        delays.append(
            {
                "activity": detected_activity_name if (location_val and detected_activity_name) else None,
                "duration": duration_val,
                "cause": cause_val,
                "action": None,
                "follow_up": None,
                "evidence_quote": delay_quote,
                "provenance": "Source Transcript",
                "category": "delay",
            }
        )

    # --- 6. Quality / Safety / Other Issues (NO certification) ---
    issues: List[Dict[str, Any]] = []
    if re.search(r"\b(crack|leakage|water\s*log|ppe|helmet|hazard|unsafe|damage|honeycomb|shortage|missing)\b", norm_text, re.IGNORECASE):
        q = find_quote(r"crack|leakage|water\s*log|ppe|helmet|hazard|unsafe|damage|honeycomb|shortage|missing")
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
                "category": "issue",
            }
        )

    # --- 7. Next-Day Plan detection ---
    next_steps: List[Dict[str, Any]] = []
    next_m = re.search(r"\b(kal|tomorrow|next\s*day)\b([^.۔\n]*)", text, re.IGNORECASE)
    if next_m:
        plan_text = f"{next_m.group(0).strip()}"
        next_steps.append(
            {
                "planned_activity": plan_text,
                "dependency": None,
                "evidence_quote": plan_text,
                "provenance": "Source Transcript",
                "category": "next-step",
            }
        )

    return {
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


def validate_report(
    project_meta: Dict[str, Any],
    dpr_data: Dict[str, Any],
    photos: List[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    """
    Stage E: Deterministic Python Rule-Based Validation (FR-11 & FR-12).
    Flags:
      - Missing Required vs Optional metadata fields
      - Quantity without unit / Unit without quantity / Quantity without activity
      - Unit mismatch (e.g., concrete pouring measured in m²/sqft)
      - Conflicting quantities for the same activity (PRESERVES BOTH values!)
      - Conflicting headcounts for the same trade (PRESERVES BOTH values!)
      - Delays missing affected activity, duration, or stated cause
      - Unassigned photos in Unassigned Photo Bucket
    """
    flags: List[Dict[str, Any]] = []
    fid = 1

    def add_flag(
        severity: str,
        ftype: str,
        field: str,
        message: str,
        suggestion: str,
        required: bool = True,
    ) -> None:
        nonlocal fid
        flags.append(
            {
                "id": f"FLAG-{fid:02d}",
                "severity": severity,  # "error" | "warning" | "info"
                "type": ftype,  # "Conflict" | "Missing" | "Unit Mismatch" | "Photo" | "Ambiguous"
                "field": field,
                "message": message,
                "suggestion": suggestion,
                "required": required,
            }
        )
        fid += 1

    # 1. Metadata checks (Required vs Optional)
    for key, label in [
        ("project_name", "Project Name"),
        ("site_location", "Site / Location"),
        ("prepared_by", "Prepared By"),
    ]:
        if not str(project_meta.get(key, "")).strip():
            add_flag("warning", "Missing", f"Header: {label}", f"Required field '{label}' is empty.", f"Enter {label} in New Report / Header.", required=True)

    if not str(project_meta.get("weather", "")).strip():
        add_flag("info", "Missing", "Header: Weather", "Optional Weather field is not provided (will display 'Not Reported').", "Add weather only if verified.", required=False)

    activities = dpr_data.get("activities", [])
    manpower = dpr_data.get("manpower", [])
    equipment = dpr_data.get("equipment", [])
    delays = dpr_data.get("delays", [])

    # 2. Activity checks
    if not activities:
        add_flag("warning", "Missing", "Work Progress", "No work activities extracted yet.", "Record/type a site update or add an activity manually.", required=True)

    qty_by_activity: Dict[str, List[Tuple[str, Optional[str]]]] = {}
    for idx, act in enumerate(activities, 1):
        name = (act.get("activity") or "").strip()
        loc = (act.get("location") or "").strip()
        qty = act.get("quantity")
        unit = (act.get("unit") or "").strip()

        if qty is not None and not name:
            add_flag("error", "Missing", f"Activity #{idx}", f"Quantity ({qty} {unit}) is reported but Activity description is missing.", "Specify which construction activity this quantity belongs to.", required=True)
        if name and qty is None:
            add_flag("warning", "Missing", f"Activity #{idx} ({name})", f"Missing quantity for '{name}'. Marked as 'Needs Confirmation' (no number invented).", "Confirm executed quantity or leave blank if not measurable.", required=True)
        if qty is not None and not unit:
            add_flag("error", "Missing", f"Activity #{idx} ({name or 'Unknown'})", f"Quantity ({qty}) has NO unit.", "Add explicit unit (e.g., m³, cft, sqft, m²).", required=True)
        if name and not loc:
            add_flag("warning", "Missing", f"Activity #{idx} ({name})", f"Work location / structural element not stated for '{name}'.", "Specify block, floor, zone, or grid reference.", required=True)

        # Unit mismatch check (deterministic!)
        if name and unit:
            low_name = name.lower()
            low_unit = unit.lower()
            if any(k in low_name for k in ["concrete", "pcc", "rcc", "excavation", "backfill"]) and low_unit in {"m²", "m2", "sqm", "sqft", "sq ft"}:
                add_flag("error", "Unit Mismatch", f"Activity #{idx} ({name})", f"Volume activity '{name}' uses area unit '{unit}'.", "Verify whether unit should be m³ / cft or keep as stated with remark.", required=True)
            if any(k in low_name for k in ["plaster", "painting", "tiling"]) and low_unit in {"m³", "m3", "cum", "cft", "l", "liter"}:
                add_flag("error", "Unit Mismatch", f"Activity #{idx} ({name})", f"Area activity '{name}' uses non-area unit '{unit}'.", "Confirm unit (expected m² / sqft).", required=True)

        if name and qty is not None:
            norm_key = re.sub(r"\s+", " ", name.lower()).strip()
            qty_by_activity.setdefault(norm_key, []).append((f"{qty} {unit}".strip(), act.get("location")))

    # Conflict check: different quantities for same activity (preserve BOTH!)
    for norm_key, vals in qty_by_activity.items():
        distinct = sorted(set(v[0] for v in vals))
        if len(distinct) > 1:
            add_flag(
                "error",
                "Conflict",
                f"Activity: {norm_key.title()}",
                f"CONFLICTING QUANTITIES detected — BOTH preserved: {'  vs  '.join(distinct)}. Never silently pick one!",
                "Review source transcript quotes and confirm the verified quantity with site engineer.",
                required=True,
            )

    # 3. Manpower checks & conflict detection
    trade_counts: Dict[str, List[int]] = {}
    for idx, mp in enumerate(manpower, 1):
        trade = (mp.get("trade") or "").strip()
        hc = mp.get("headcount")
        if not trade:
            add_flag("warning", "Missing", f"Manpower #{idx}", f"Headcount ({hc}) reported without trade/category.", "Specify trade (e.g., Mazdoor, Mistri, Total Crew).", required=True)
        if trade and hc is None:
            add_flag("warning", "Missing", f"Manpower #{idx} ({trade})", f"Headcount missing for '{trade}'.", "Enter confirmed worker count.", required=True)
        if trade and hc is not None:
            trade_counts.setdefault(trade.lower(), []).append(int(hc))

    for trade_key, counts in trade_counts.items():
        distinct_c = sorted(set(counts))
        if len(distinct_c) > 1:
            add_flag(
                "error",
                "Conflict",
                f"Manpower: {trade_key.title()}",
                f"CONFLICTING HEADCOUNTS detected — BOTH preserved: {'  vs  '.join(str(x) for x in distinct_c)}.",
                "Verify which count is total site manpower vs trade-specific crew.",
                required=True,
            )

    # 4. Equipment optional checks
    for idx, eq in enumerate(equipment, 1):
        if eq.get("type") and not eq.get("hours"):
            add_flag("info", "Missing", f"Equipment #{idx} ({eq.get('type')})", "Operating hours not stated (optional).", "Add operating hours/status if available.", required=False)

    # 5. Delay checks
    for idx, dl in enumerate(delays, 1):
        if not (dl.get("activity") or "").strip():
            add_flag("warning", "Missing", f"Delay #{idx}", "Reported delay is NOT explicitly linked to an affected activity.", "Confirm which activity was delayed or stopped.", required=True)
        if not (dl.get("duration") or "").strip():
            add_flag("warning", "Missing", f"Delay #{idx}", "Delay duration is missing / not stated.", "Confirm how long work was affected.", required=True)
        if not (dl.get("cause") or "").strip():
            add_flag("warning", "Missing", f"Delay #{idx}", "Stated cause for delay is missing.", "Record stated reason only (do not assume).", required=True)

    # 6. LLM-detected conflicts preserved verbatim
    for lc in dpr_data.get("llm_conflicts", []):
        vals_str = " vs ".join(lc.get("values", [])) if lc.get("values") else lc.get("description", "")
        add_flag(
            "error",
            "Conflict",
            lc.get("field") or "Source Conflict",
            f"AI Conflict Flag: {lc.get('description') or vals_str}",
            "Resolve manually in Review & Validate step — both values preserved.",
            required=True,
        )

    # 7. Photo Association check (FR-07)
    unassigned = [p for p in photos if not p.get("activity_ref") or p.get("activity_ref") == "Unassigned Photo Bucket"]
    if unassigned:
        add_flag(
            "info",
            "Photo",
            "Photographic Record",
            f"{len(unassigned)} photo(s) currently in 'Unassigned Photo Bucket'.",
            "Assign each photo to an activity via dropdown in Review & Validate.",
            required=False,
        )

    return flags


def generate_clarification_questions(
    flags: List[Dict[str, Any]],
    dpr_data: Dict[str, Any],
    language_label: str = "English",
) -> List[Dict[str, str]]:
    """
    Bounded Clarification Loop (max 3 rounds):
    Generate targeted, plain-language questions ONLY from detected gaps/conflicts.
    Supports English + Urdu / Roman Urdu prompts.
    """
    questions: List[Dict[str, str]] = []
    use_ur = language_label in {"Urdu", "Saraiki", "Kashmiri"}

    for fl in flags:
        if not fl.get("required", True):
            continue
        fld = fl["field"]
        ftype = fl["type"]
        if ftype == "Conflict":
            target_kind = "conflict"
            q_text = (
                f"تضاد ملا ({fld}): {fl['message']} — براہ کرم درست قدر کی تصدیق کریں یا دونوں محفوظ رکھیں۔"
                if use_ur
                else f"Conflict in {fld}: {fl['message']} Which value is verified by the site engineer?"
            )
        elif "location" in fl["message"].lower():
            target_kind = "location"
            q_text = (
                f"({fld}) کے لیے کام کی جگہ / بلاک / فلور نہیں بتایا گیا۔ براہ کرم درست لوکیشن لکھیں؟"
                if use_ur
                else f"No work location was stated for {fld}. Which block, floor, zone, or structural element does it relate to?"
            )
        elif "unit" in fl["message"].lower() or ftype == "Unit Mismatch":
            target_kind = "unit"
            q_text = (
                f"({fld}) کی یونٹ درست نہیں یا غائب ہے۔ درست پیمائش کی اکائی کیا ہے (مثلاً m³, cft, sqft)؟"
                if use_ur
                else f"Please confirm the correct unit for {fld} (e.g., m³, cft, sqft, m²)."
            )
        elif "quantity" in fl["message"].lower():
            target_kind = "quantity"
            q_text = (
                f"({fld}) کی مقدار نہیں بتائی گئی۔ براہ کرم مکمل شدہ مقدار بتائیں؟"
                if use_ur
                else f"What executed quantity should be recorded for {fld}? (Leave blank if not yet measured.)"
            )
        elif "affected activity" in fl["message"].lower() or fld.startswith("Delay"):
            target_kind = "delay"
            q_text = (
                f"تاخیر ({fld}) سے کون سی سرگرمی متاثر ہوئی، کتنی دیر کے لیے، اور کیا وجہ تھی؟"
                if use_ur
                else f"For {fld}: Which activity was affected and was work fully stopped or partially impacted?"
            )
        elif fld.startswith("Header:"):
            target_kind = "header"
            q_text = (
                f"رپورٹ ہیڈر کی معلومات غائب ہے: {fld.replace('Header: ', '')} لکھیں؟"
                if use_ur
                else f"Please provide missing required report field: {fld.replace('Header: ', '')}."
            )
        else:
            target_kind = "other"
            q_text = f"Please confirm details for {fld}: {fl['message']}"

        questions.append(
            {
                "flag_id": fl["id"],
                "field": fld,
                "type": ftype,
                "target_kind": target_kind,
                "question": q_text,
            }
        )
        if len(questions) >= 6:  # Keep loop tightly bounded & easy on mobile
            break

    return questions


def apply_clarification_answers(answers: Dict[str, str], questions: List[Dict[str, str]]) -> int:
    """Incorporate user answers cleanly into project_meta / dpr_data and mark provenance User-Edited."""
    updated = 0
    meta = st.session_state["project_meta"]
    d = st.session_state["dpr_data"]

    for q in questions:
        ans = (answers.get(q["flag_id"], "") or "").strip()
        if not ans:
            continue
        fld = q["field"]
        if fld == "Header: Project Name":
            meta["project_name"] = ans
            updated += 1
        elif fld == "Header: Site / Location":
            meta["site_location"] = ans
            updated += 1
        elif fld == "Header: Prepared By":
            meta["prepared_by"] = ans
            updated += 1
        elif fld.startswith("Activity #"):
            idx_m = re.search(r"#(\d+)", fld)
            if idx_m:
                i = int(idx_m.group(1)) - 1
                if 0 <= i < len(d["activities"]):
                    act = d["activities"][i]
                    kind = q.get("target_kind", "")
                    if kind == "location" or "location" in q["question"].lower():
                        act["location"] = ans
                    elif kind == "unit" or "unit" in q["question"].lower():
                        act["unit"] = _normalize_unit(ans)
                    elif kind == "quantity" or "quantity" in q["question"].lower():
                        num_m = re.search(r"(\d+(?:\.\d+)?)\s*([a-zA-Z³²]+)?", ans)
                        if num_m:
                            act["quantity"] = float(num_m.group(1))
                            if num_m.group(2):
                                act["unit"] = _normalize_unit(num_m.group(2))
                        else:
                            act["remarks"] = ((act.get("remarks") or "") + f" | Clarification: {ans}").strip(" |")
                    else:
                        act["activity"] = act.get("activity") or ans
                    act["provenance"] = "User-Edited"
                    updated += 1
        elif fld.startswith("Delay #"):
            idx_m = re.search(r"#(\d+)", fld)
            if idx_m:
                i = int(idx_m.group(1)) - 1
                if 0 <= i < len(d["delays"]):
                    dl = d["delays"][i]
                    if not dl.get("activity"):
                        dl["activity"] = ans
                    else:
                        dl["action"] = ((dl.get("action") or "") + f" {ans}").strip()
                    dl["provenance"] = "User-Edited"
                    updated += 1
        elif q["type"] == "Conflict":
            # Record resolution remark without deleting audit history
            if fld.lower().startswith("activity:"):
                target = fld.split(":", 1)[1].strip().lower()
                num_m = re.search(r"(\d+(?:\.\d+)?)\s*([a-zA-Z³²]+)?", ans)
                if num_m:
                    new_q = float(num_m.group(1))
                    new_u = _normalize_unit(num_m.group(2)) if num_m.group(2) else None
                    kept = None
                    others = []
                    for act in d["activities"]:
                        if (act.get("activity") or "").strip().lower() == target:
                            if kept is None:
                                kept = act
                            else:
                                others.append(act)
                    if kept is not None:
                        prev_vals = [f"{kept.get('quantity')} {kept.get('unit') or ''}".strip()] + [
                            f"{o.get('quantity')} {o.get('unit') or ''}".strip() for o in others
                        ]
                        kept["quantity"] = new_q
                        if new_u:
                            kept["unit"] = new_u
                        kept["remarks"] = f"Resolved from conflicting values ({' vs '.join(prev_vals)}) -> engineer confirmed {ans}"
                        kept["provenance"] = "User-Edited"
                        d["activities"] = [a for a in d["activities"] if a not in others]
                        updated += 1
            elif fld.lower().startswith("manpower:"):
                target = fld.split(":", 1)[1].strip().lower()
                num_m = re.search(r"(\d+)", ans)
                if num_m:
                    new_c = int(num_m.group(1))
                    kept_m = None
                    others_m = []
                    for mp in d["manpower"]:
                        if (mp.get("trade") or "").strip().lower() == target:
                            if kept_m is None:
                                kept_m = mp
                            else:
                                others_m.append(mp)
                    if kept_m is not None:
                        kept_m["headcount"] = new_c
                        kept_m["provenance"] = "User-Edited"
                        d["manpower"] = [m for m in d["manpower"] if m not in others_m]
                        updated += 1

    return updated


def generate_placeholder_photo(title: str, subtitle: str, accent_rgb: Tuple[int, int, int]) -> bytes:
    """Create a realistic synthetic demo construction placeholder image (PNG bytes) via Pillow."""
    w, h = 800, 520
    img = Image.new("RGB", (w, h), (226, 236, 245))
    draw = ImageDraw.Draw(img)

    # Sky gradient background
    for y in range(h):
        ratio = y / h
        r = int(210 - 90 * ratio)
        g = int(228 - 90 * ratio)
        b = int(245 - 85 * ratio)
        draw.line([(0, y), (w, y)], fill=(r, g, b))

    # Stylized concrete slab deck & rebar grid
    draw.rectangle([0, 295, w, h], fill=(148, 156, 166))
    for gx in range(0, w, 55):
        draw.line([(gx, 295), (gx - 60, h)], fill=(108, 118, 128), width=3)
    for gy in range(320, h, 38):
        draw.line([(0, gy), (w, gy)], fill=(120, 128, 138), width=2)

    # Stylized structural columns / formwork
    for cx in [120, 320, 520, 680]:
        draw.rectangle([cx, 155, cx + 32, 315], fill=(95, 110, 125), outline=(60, 72, 85), width=2)
    draw.rectangle([90, 135, 730, 162], fill=accent_rgb)

    # Warning stripe banner at bottom
    draw.rectangle([0, h - 108, w, h], fill=(15, 32, 39))
    draw.rectangle([0, h - 114, w, h - 108], fill=accent_rgb)

    font_lg = ImageFont.load_default()
    draw.text((28, 24), "DEMO SAMPLE PHOTO — NOT REAL SITE EVIDENCE", fill=(15, 32, 39), font=font_lg)
    draw.text((28, h - 88), title, fill=(255, 255, 255), font=font_lg)
    draw.text((28, h - 58), subtitle, fill=(200, 220, 235), font=font_lg)
    draw.text((28, h - 30), f"Generated: {dt.date.today().isoformat()} | PakAngels Cohort 12 MVP", fill=(255, 180, 120), font=font_lg)

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def load_demo_sample(preset: str = "prompt") -> None:
    """FR-18: One-click realistic demo loader (works 100% offline with zero API key!)."""
    today = dt.date.today()
    p1 = generate_placeholder_photo(
        "Site Photo 1 — Concrete Slab Deck & Formwork",
        "Demo placeholder image for Activity association & PDF export test",
        (255, 107, 53),
    )
    p2 = generate_placeholder_photo(
        "Site Photo 2 — Concrete Pump & Rain Delay View",
        "Demo placeholder image showing site conditions",
        (0, 137, 123),
    )

    if preset == "prompt":
        transcript = "Aaj Block A me 2nd floor ki slab ka concrete hua, 45 cubic meter, 12 mazdoor, 2 mistri, 1 pump, rain ki wajah se 2 ghanta delay hua"
        st.session_state["project_meta"] = {
            "project_name": "Aspire Commercial Plaza",
            "site_location": "Block A, Gulberg III, Lahore",
            "report_date": today,
            "report_no": make_report_no(today, 1),
            "prepared_by": "Engr. Usama Khalil",
            "reviewed_by": "Engr. Muhammad Waqar",
            "weather": "Rainy / Overcast (reported during pour)",
        }
        st.session_state["selected_language"] = "Urdu"
        st.session_state["detected_language"] = "Urdu-English Mixed (Roman Urdu)"
        st.session_state["transcript_confidence"] = "Demo Sample"
        st.session_state["dpr_data"] = fallback_extractor(transcript, "Urdu")
        # Add realistic next-day note only explicitly left blank to keep honesty strict!

    elif preset == "prd_urdu":
        transcript = "آج 30 cubic meter concrete pour کیا، 12 مزدور کام کر رہے تھے، لیکن بجلی کی خرابی کی وجہ سے دو گھنٹے کام بند رہا۔"
        st.session_state["project_meta"] = {
            "project_name": "Sample Building Project (PRD Appendix A)",
            "site_location": "",  # Intentionally missing to demonstrate Missing flag!
            "report_date": today,
            "report_no": make_report_no(today, 2),
            "prepared_by": "Engr. Kapel Dev",
            "reviewed_by": "Engr. Muhammad Ahmad",
            "weather": "",
        }
        st.session_state["selected_language"] = "Urdu"
        st.session_state["detected_language"] = "Urdu + English (Mixed Script)"
        st.session_state["transcript_confidence"] = "Demo Sample"
        st.session_state["dpr_data"] = fallback_extractor(transcript, "Urdu")

    elif preset == "conflict":
        transcript = (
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
        st.session_state["transcript_confidence"] = "Demo Sample"
        st.session_state["dpr_data"] = fallback_extractor(transcript, "English")

    st.session_state["original_transcript"] = transcript
    st.session_state["corrected_transcript"] = transcript
    st.session_state["normalized_transcript"] = normalize_transcript(transcript)
    st.session_state["transcription_mode"] = "demo"
    st.session_state["extraction_mode"] = "demo"
    st.session_state["is_demo_loaded"] = True
    st.session_state["last_api_error"] = None
    st.session_state["clarification_round"] = 0
    st.session_state["clarification_history"] = []
    st.session_state["approval_status"] = "Needs Clarification"
    st.session_state["approval_timestamp"] = ""
    st.session_state["photos"] = [
        {
            "id": "PH-01",
            "filename": "demo_slab_deck.png",
            "bytes": p1,
            "ext": "png",
            "caption": "Slab concrete pour — Block A demo placeholder",
            "activity_ref": "Unassigned Photo Bucket",  # Never auto-assign! (FR-07)
            "capture_date": today.isoformat(),
            "is_demo": True,
        },
        {
            "id": "PH-02",
            "filename": "demo_pump_weather.png",
            "bytes": p2,
            "ext": "png",
            "caption": "Pump setup & site weather demo placeholder",
            "activity_ref": "Unassigned Photo Bucket",
            "capture_date": today.isoformat(),
            "is_demo": True,
        },
    ]
    st.session_state["validation_flags"] = validate_report(
        st.session_state["project_meta"],
        st.session_state["dpr_data"],
        st.session_state["photos"],
    )

    # Seed one historical comparison snapshot for Dashboard demo ONLY if archive is empty
    if not st.session_state["saved_reports"]:
        yest = today - dt.timedelta(days=1)
        st.session_state["saved_reports"].append(
            {
                "report_date": yest.isoformat(),
                "report_no": make_report_no(yest, 1),
                "project_name": st.session_state["project_meta"]["project_name"],
                "activities": 2,
                "manpower": 11,
                "equipment": 1,
                "delays": 0,
                "issues": 1,
                "status": "Approved",
            }
        )


def clear_all_data() -> None:
    """Reset the active DPR cleanly back to blank Draft."""
    today = dt.date.today()
    st.session_state["project_meta"] = {
        "project_name": "",
        "site_location": "",
        "report_date": today,
        "report_no": make_report_no(today, 1),
        "prepared_by": "",
        "reviewed_by": "",
        "weather": "",
    }
    st.session_state["audio_bytes"] = None
    st.session_state["audio_filename"] = ""
    st.session_state["audio_source"] = ""
    st.session_state["original_transcript"] = ""
    st.session_state["corrected_transcript"] = ""
    st.session_state["normalized_transcript"] = ""
    st.session_state["detected_language"] = "Not detected yet"
    st.session_state["transcript_confidence"] = None
    st.session_state["transcription_mode"] = ""
    st.session_state["extraction_mode"] = ""
    st.session_state["last_api_error"] = None
    st.session_state["photos"] = []
    st.session_state["dpr_data"] = empty_dpr_data()
    st.session_state["validation_flags"] = []
    st.session_state["clarification_round"] = 0
    st.session_state["clarification_history"] = []
    st.session_state["approval_status"] = "Draft"
    st.session_state["approval_timestamp"] = ""
    st.session_state["reviewer_comments"] = ""
    st.session_state["is_demo_loaded"] = False


def save_current_snapshot() -> None:
    """Save current report summary to session archive for Dashboard date comparison."""
    meta = st.session_state["project_meta"]
    d = st.session_state["dpr_data"]
    rdate = str(meta.get("report_date", dt.date.today()))
    total_mp = sum(int(m.get("headcount") or 0) for m in d.get("manpower", []))
    snap = {
        "report_date": rdate,
        "report_no": meta.get("report_no", ""),
        "project_name": meta.get("project_name", "") or "Untitled Project",
        "activities": len(d.get("activities", [])),
        "manpower": total_mp,
        "equipment": len(d.get("equipment", [])),
        "delays": len(d.get("delays", [])),
        "issues": len(d.get("issues", [])),
        "status": st.session_state["approval_status"],
    }
    archive = [r for r in st.session_state["saved_reports"] if r.get("report_no") != snap["report_no"]]
    archive.append(snap)
    st.session_state["saved_reports"] = sorted(archive, key=lambda x: x["report_date"])


def find_unicode_arabic_font() -> Tuple[Optional[str], bool]:
    """
    Search local system paths for a Unicode font supporting Arabic/Urdu/Latin.
    Returns (font_path, supports_arabic_script).
    """
    candidates_arabic = [
        # Linux / Streamlit Cloud common paths
        "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Regular.ttf",
        "/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf",
        "/usr/share/fonts/truetype/freefont/FreeSans.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        # Windows common fonts
        "C:/Windows/Fonts/tahoma.ttf",
        "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/Nirmala.ttf",
        "C:/Windows/Fonts/segoeui.ttf",
        # macOS
        "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/Library/Fonts/Arial Unicode.ttf",
    ]
    for p in candidates_arabic:
        if os.path.isfile(p):
            # Tahoma, Arial, Noto Arabic, DejaVuSans, FreeSans all include Arabic block glyphs
            return p, True
    return None, False


def pdf_safe_text(text: Any, allow_unicode: bool) -> str:
    """Ensure text won't crash FPDF2 if Unicode/Arabic font is unavailable."""
    if text is None or str(text).strip() == "" or str(text).lower() in {"none", "nan", "null"}:
        return "Not Reported"
    s = str(text).replace("\r", " ").strip()
    # Replace superscript symbols if falling back to core latin-1 Helvetica
    if not allow_unicode:
        s = s.replace("m³", "m3").replace("m²", "m2").replace("—", "-").replace("–", "-").replace("“", '"').replace("”", '"').replace("→", "->")
        # Keep ASCII/latin-1 safely; denote omitted RTL characters transparently
        if is_rtl_text(s):
            latin_part = re.sub(r"[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF]+", "[original script in app]", s)
            s = latin_part
        return s.encode("latin-1", errors="replace").decode("latin-1")
    return s


def generate_pdf(
    project_meta: Dict[str, Any],
    dpr_data: Dict[str, Any],
    photos: List[Dict[str, Any]],
    validation_flags: List[Dict[str, Any]],
) -> Tuple[Optional[bytes], Optional[str], bool]:
    """
    FR-15: Generate clean, legible DPR PDF with header banner, metadata table,
    all 12 exact DPR sections, embedded photo thumbnails, validation flags, and
    traceability footer. Uses fpdf2 + uharfbuzz for RTL Urdu/Sindhi/Pashto when
    a Unicode Arabic-capable font is available; safely falls back to English + note otherwise.
    Returns: (pdf_bytes, error_message, rtl_used)
    """
    try:
        font_path, font_found = find_unicode_arabic_font()
        use_unicode = False
        rtl_used = False

        class DPRPDF(FPDF):
            def footer(self) -> None:
                self.set_y(-14)
                try:
                    self.set_font(self._active_font_name, size=7.5)
                except Exception:
                    self.set_font("Helvetica", size=7.5)
                self.set_text_color(95, 108, 123)
                footer_txt = (
                    f"AI Construction Site Reporting Assistant ({PRD_DOC_REF}) | "
                    f"Page {self.page_no()}/{{nb}} | "
                    "AI drafts; Engineer approves. No safety/structural/contractual certification."
                )
                self.cell(0, 8, footer_txt, align="C")

        pdf = DPRPDF(orientation="P", unit="mm", format="A4")
        pdf.alias_nb_pages()
        pdf.set_auto_page_break(auto=True, margin=18)
        pdf.add_page()

        if font_found and font_path:
            try:
                pdf.add_font("UniFont", style="", fname=font_path)
                pdf.add_font("UniFont", style="B", fname=font_path)
                pdf._active_font_name = "UniFont"  # type: ignore
                use_unicode = True
                if HARFBUZZ_AVAILABLE:
                    pdf.set_text_shaping(True)
                    rtl_used = True
            except Exception:
                pdf._active_font_name = "Helvetica"  # type: ignore
        else:
            pdf._active_font_name = "Helvetica"  # type: ignore

        F = pdf._active_font_name  # type: ignore

        def t(v: Any) -> str:
            return pdf_safe_text(v, use_unicode)

        def section_bar(num_title: str, rgb: Tuple[int, int, int]) -> None:
            if pdf.get_y() > 255:
                pdf.add_page()
            pdf.ln(3.5)
            pdf.set_fill_color(*rgb)
            pdf.set_text_color(255, 255, 255)
            pdf.set_font(F, style="B", size=10.5)
            pdf.cell(0, 7.5, f"  {t(num_title)}", fill=True, new_x="LMARGIN", new_y="NEXT")
            pdf.set_text_color(20, 33, 61)
            pdf.ln(1.5)

        def kv_row(k1: str, v1: Any, k2: str = "", v2: Any = "") -> None:
            pdf.set_font(F, style="B", size=8.5)
            pdf.set_fill_color(240, 245, 250)
            if k2:
                pdf.cell(35, 6.5, t(k1), border=1, fill=True)
                pdf.set_font(F, size=8.5)
                pdf.cell(60, 6.5, t(v1)[:42], border=1)
                pdf.set_font(F, style="B", size=8.5)
                pdf.cell(35, 6.5, t(k2), border=1, fill=True)
                pdf.set_font(F, size=8.5)
                pdf.cell(60, 6.5, t(v2)[:42], border=1, new_x="LMARGIN", new_y="NEXT")
            else:
                pdf.cell(40, 6.5, t(k1), border=1, fill=True)
                pdf.set_font(F, size=8.5)
                pdf.multi_cell(150, 6.5, t(v1), border=1, new_x="LMARGIN", new_y="NEXT")

        def table_header(cols: List[Tuple[str, float]], fill_rgb: Tuple[int, int, int] = (232, 238, 245)) -> None:
            pdf.set_font(F, style="B", size=8)
            pdf.set_fill_color(*fill_rgb)
            pdf.set_text_color(15, 32, 39)
            for label, width in cols:
                pdf.cell(width, 6.5, t(label), border=1, fill=True)
            pdf.ln()

        def table_row(values: List[Tuple[Any, float]]) -> None:
            pdf.set_font(F, size=7.8)
            pdf.set_text_color(26, 32, 44)
            y_start = pdf.get_y()
            x_start = pdf.get_x()
            # Estimate row height safely
            line_counts = []
            for val, width in values:
                txt = t(val)
                approx_chars = max(8, int(width * 0.56))
                lines = max(1, math.ceil(len(txt) / approx_chars))
                line_counts.append(lines)
            row_h = max(6.0, max(line_counts) * 4.5 + 1.5)
            if y_start + row_h > 272:
                pdf.add_page()
                y_start = pdf.get_y()
            cur_x = x_start
            for val, width in values:
                pdf.set_xy(cur_x, y_start)
                pdf.rect(cur_x, y_start, width, row_h)
                pdf.set_xy(cur_x + 1, y_start + 0.8)
                pdf.multi_cell(width - 2, 4.2, t(val), border=0)
                cur_x += width
            pdf.set_xy(x_start, y_start + row_h)

        # --- Top Branded Header Banner ---
        pdf.set_fill_color(15, 32, 39)
        pdf.rect(0, 0, 210, 29, style="F")
        pdf.set_fill_color(255, 107, 53)
        pdf.rect(0, 29, 210, 2.5, style="F")
        pdf.set_xy(10, 6)
        pdf.set_text_color(255, 255, 255)
        pdf.set_font(F, style="B", size=15)
        pdf.cell(0, 8, t("DAILY PROGRESS REPORT (DPR)"), new_x="LMARGIN", new_y="NEXT")
        pdf.set_font(F, size=9)
        pdf.set_text_color(220, 232, 244)
        pdf.cell(0, 6, t(f"AI Construction Site Reporting Assistant | {PRD_DOC_REF} | MVP Prototype"), new_x="LMARGIN", new_y="NEXT")
        pdf.set_y(35)

        if not rtl_used:
            pdf.set_fill_color(255, 248, 225)
            pdf.set_text_color(140, 82, 0)
            pdf.set_font(F, size=7.5)
            pdf.multi_cell(
                0,
                4.5,
                t("Note: RTL shaping font unavailable on this host. English DPR fields are shown in full; original Arabic-script quotes remain preserved verbatim inside the app view."),
                border=1,
                fill=True,
                new_x="LMARGIN",
                new_y="NEXT",
            )
            pdf.ln(1.5)

        # Section 1: Header
        section_bar("1. PROJECT & REPORT HEADER", (15, 32, 39))
        kv_row("Project Name", project_meta.get("project_name"), "Report No", project_meta.get("report_no"))
        kv_row("Site / Location", project_meta.get("site_location"), "Report Date", str(project_meta.get("report_date", "")))
        kv_row("Prepared By", project_meta.get("prepared_by"), "Reviewed By", project_meta.get("reviewed_by"))
        kv_row("Approval Status", st.session_state["approval_status"], "Language Input", st.session_state["detected_language"])

        # Section 2: Weather / Site Conditions
        section_bar("2. WEATHER / SITE CONDITIONS", (2, 136, 209))
        weather = project_meta.get("weather") or "Not Reported (only included when explicitly provided)"
        pdf.set_font(F, size=8.8)
        pdf.multi_cell(0, 5.5, t(weather), new_x="LMARGIN", new_y="NEXT")

        # Section 3: Manpower
        section_bar("3. MANPOWER", (0, 78, 137))
        mp_list = dpr_data.get("manpower", [])
        if mp_list:
            cols = [("Trade / Category", 55), ("Headcount", 25), ("Shift", 25), ("Provenance", 35), ("Evidence Quote", 50)]
            table_header(cols)
            for m in mp_list:
                table_row([
                    (m.get("trade") or "Needs Confirmation", 55),
                    (m.get("headcount") if m.get("headcount") is not None else "Needs Conf.", 25),
                    (m.get("shift") or "Not Reported", 25),
                    (m.get("provenance") or "Unconfirmed", 35),
                    (m.get("evidence_quote") or "-", 50),
                ])
        else:
            pdf.set_font(F, size=8.5)
            pdf.cell(0, 6, t("Not Reported"), new_x="LMARGIN", new_y="NEXT")

        # Section 4: Equipment
        section_bar("4. EQUIPMENT", (123, 44, 191))
        eq_list = dpr_data.get("equipment", [])
        if eq_list:
            cols = [("Equipment Type", 50), ("Count", 20), ("Hours / Status", 40), ("Provenance", 35), ("Evidence Quote", 45)]
            table_header(cols)
            for e in eq_list:
                hs = " / ".join([x for x in [e.get("hours"), e.get("status")] if x]) or "Not Reported"
                table_row([
                    (e.get("type") or "Needs Confirmation", 50),
                    (e.get("count") if e.get("count") is not None else "-", 20),
                    (hs, 40),
                    (e.get("provenance") or "Unconfirmed", 35),
                    (e.get("evidence_quote") or "-", 45),
                ])
        else:
            pdf.set_font(F, size=8.5)
            pdf.cell(0, 6, t("Not Reported"), new_x="LMARGIN", new_y="NEXT")

        # Section 5: Work Progress
        section_bar("5. WORK PROGRESS", (255, 107, 53))
        act_list = dpr_data.get("activities", [])
        if act_list:
            cols = [("Activity Description", 46), ("Location", 30), ("Qty", 18), ("Unit", 16), ("Status", 25), ("Remarks / Source", 55)]
            table_header(cols)
            for a in act_list:
                qty_s = f"{a.get('quantity')}" if a.get("quantity") is not None else "Needs Conf."
                rem_src = f"[{a.get('provenance', 'Unconfirmed')}] {a.get('remarks') or ''} {a.get('evidence_quote') or ''}".strip()
                table_row([
                    (a.get("activity") or "Needs Confirmation", 46),
                    (a.get("location") or "Needs Conf.", 30),
                    (qty_s, 18),
                    (a.get("unit") or "-", 16),
                    (a.get("status") or "Needs Conf.", 25),
                    (rem_src, 55),
                ])
        else:
            pdf.set_font(F, size=8.5)
            pdf.cell(0, 6, t("Not Reported"), new_x="LMARGIN", new_y="NEXT")

        # Section 6: Materials
        section_bar("6. MATERIALS", (0, 137, 123))
        mat_list = dpr_data.get("materials", [])
        if mat_list:
            cols = [("Material Type", 65), ("Quantity", 25), ("Unit", 25), ("Provenance", 35), ("Source Quote", 40)]
            table_header(cols)
            for mt in mat_list:
                table_row([
                    (mt.get("material") or "Needs Confirmation", 65),
                    (mt.get("quantity") if mt.get("quantity") is not None else "Needs Conf.", 25),
                    (mt.get("unit") or "-", 25),
                    (mt.get("provenance") or "Unconfirmed", 35),
                    (mt.get("evidence_quote") or "-", 40),
                ])
        else:
            pdf.set_font(F, size=8.5)
            pdf.cell(0, 6, t("Not Reported (only listed when explicitly stated)"), new_x="LMARGIN", new_y="NEXT")

        # Section 7: Delays / Blockers
        section_bar("7. DELAYS / BLOCKERS", (211, 47, 47))
        dl_list = dpr_data.get("delays", [])
        if dl_list:
            cols = [("Affected Activity", 38), ("Duration", 24), ("Stated Cause", 38), ("Action / Follow-up", 45), ("Evidence Quote", 45)]
            table_header(cols)
            for dl in dl_list:
                af = " | ".join([x for x in [dl.get("action"), dl.get("follow_up")] if x]) or "Not Reported"
                table_row([
                    (dl.get("activity") or "Needs Conf.", 38),
                    (dl.get("duration") or "Needs Conf.", 24),
                    (dl.get("cause") or "Needs Conf.", 38),
                    (af, 45),
                    (dl.get("evidence_quote") or "-", 45),
                ])
        else:
            pdf.set_font(F, size=8.5)
            pdf.cell(0, 6, t("No delays reported."), new_x="LMARGIN", new_y="NEXT")

        # Section 8: Quality / Safety / Other Issues (NO certification)
        section_bar("8. QUALITY / SAFETY / OTHER ISSUES (NO CERTIFICATION)", (0, 168, 70))
        iss_list = dpr_data.get("issues", [])
        if iss_list:
            cols = [("Observation", 62), ("Location", 28), ("Action Taken", 42), ("Responsible", 28), ("Source", 30)]
            table_header(cols)
            for is_ in iss_list:
                table_row([
                    (is_.get("observation") or "Needs Confirmation", 62),
                    (is_.get("location") or "Not Reported", 28),
                    (is_.get("action") or "Not Reported", 42),
                    (is_.get("responsible") or "Not Reported", 28),
                    (is_.get("provenance") or "Unconfirmed", 30),
                ])
        else:
            pdf.set_font(F, size=8.5)
            pdf.cell(0, 6, t("No quality/safety observations reported. (Prototype does NOT certify compliance.)"), new_x="LMARGIN", new_y="NEXT")

        # Section 9: Photographic Record (with embedded thumbnails)
        section_bar("9. PHOTOGRAPHIC RECORD", (233, 30, 99))
        if photos:
            for p in photos:
                if pdf.get_y() > 218:
                    pdf.add_page()
                y_before = pdf.get_y()
                try:
                    im = Image.open(io.BytesIO(p["bytes"])).convert("RGB")
                    im.thumbnail((520, 340))
                    img_buf = io.BytesIO()
                    im.save(img_buf, format="JPEG", quality=82)
                    img_buf.seek(0)
                    pdf.image(img_buf, x=12, y=y_before + 1, w=58)
                except Exception:
                    pdf.set_xy(12, y_before + 1)
                    pdf.cell(58, 30, t("[Image preview error]"), border=1, align="C")

                pdf.set_xy(74, y_before + 2)
                pdf.set_font(F, style="B", size=8.5)
                pdf.multi_cell(124, 5, t(f"{p.get('id', 'PH')} — {p.get('filename', 'photo')}"), new_x="LMARGIN", new_y="NEXT")
                pdf.set_x(74)
                pdf.set_font(F, size=8.2)
                pdf.multi_cell(
                    124,
                    4.8,
                    t(
                        f"Assigned Activity: {p.get('activity_ref') or 'Unassigned Photo Bucket'}\n"
                        f"Caption: {p.get('caption') or 'No caption'}\n"
                        f"Capture Date: {p.get('capture_date') or 'Not Reported'}"
                    ),
                    new_x="LMARGIN",
                    new_y="NEXT",
                )
                pdf.set_y(max(y_before + 42, pdf.get_y() + 4))
                pdf.set_draw_color(220, 226, 232)
                pdf.line(10, pdf.get_y() - 1.5, 200, pdf.get_y() - 1.5)
        else:
            pdf.set_font(F, size=8.5)
            pdf.cell(0, 6, t("No photographs attached."), new_x="LMARGIN", new_y="NEXT")

        # Section 10: Next-Day Plan
        section_bar("10. NEXT-DAY PLAN", (63, 81, 181))
        ns_list = dpr_data.get("next_steps", [])
        if ns_list:
            cols = [("Planned Activity", 95), ("Dependencies", 55), ("Provenance", 40)]
            table_header(cols)
            for ns in ns_list:
                table_row([
                    (ns.get("planned_activity") or "Needs Confirmation", 95),
                    (ns.get("dependency") or "Not Reported", 55),
                    (ns.get("provenance") or "Unconfirmed", 40),
                ])
        else:
            pdf.set_font(F, size=8.5)
            pdf.cell(0, 6, t("Not Reported"), new_x="LMARGIN", new_y="NEXT")

        # Section 11: Review / Sign-off
        section_bar("11. REVIEW / SIGN-OFF", (46, 125, 50))
        kv_row("Prepared By", project_meta.get("prepared_by"), "Reviewed By", project_meta.get("reviewed_by"))
        kv_row("Approval Status", st.session_state["approval_status"], "Timestamp", st.session_state["approval_timestamp"] or "Pending Approval")
        if st.session_state.get("reviewer_comments"):
            kv_row("Reviewer Notes", st.session_state["reviewer_comments"])

        # Section 12: Appendix — Original Transcript & Validation Flags
        section_bar("12. APPENDIX: ORIGINAL TRANSCRIPT & VALIDATION FLAGS", (96, 125, 139))
        pdf.set_font(F, style="B", size=8.5)
        pdf.cell(0, 5.5, t("Original Source Transcript (Verbatim):"), new_x="LMARGIN", new_y="NEXT")
        pdf.set_font(F, size=8)
        pdf.multi_cell(0, 4.8, t(st.session_state.get("original_transcript") or "No transcript recorded."), border=1, new_x="LMARGIN", new_y="NEXT")
        pdf.ln(2)
        if st.session_state.get("corrected_transcript") and st.session_state.get("corrected_transcript") != st.session_state.get("original_transcript"):
            pdf.set_font(F, style="B", size=8.5)
            pdf.cell(0, 5.5, t("Engineer-Corrected Transcript:"), new_x="LMARGIN", new_y="NEXT")
            pdf.set_font(F, size=8)
            pdf.multi_cell(0, 4.8, t(st.session_state.get("corrected_transcript")), border=1, new_x="LMARGIN", new_y="NEXT")
            pdf.ln(2)

        pdf.set_font(F, style="B", size=8.5)
        pdf.cell(0, 5.5, t(f"Validation Flags ({len(validation_flags)}):"), new_x="LMARGIN", new_y="NEXT")
        if validation_flags:
            cols = [("ID", 18), ("Type", 24), ("Field", 42), ("Detail / Action Needed", 106)]
            table_header(cols)
            for fl in validation_flags:
                table_row([
                    (fl["id"], 18),
                    (fl["type"], 24),
                    (fl["field"], 42),
                    (fl["message"], 106),
                ])
        else:
            pdf.set_font(F, size=8)
            pdf.cell(0, 5.5, t("No open validation flags."), new_x="LMARGIN", new_y="NEXT")

        out = pdf.output()
        if isinstance(out, bytearray):
            out = bytes(out)
        elif isinstance(out, str):
            out = out.encode("latin-1")
        return out, None, rtl_used
    except Exception as exc:
        return None, f"PDF export failed: {exc}", False


def build_dpr_json() -> str:
    """Build complete machine-readable DPR JSON export with traceability."""
    meta = st.session_state["project_meta"]
    payload = {
        "document_ref": PRD_DOC_REF,
        "generated_at": dt.datetime.now().isoformat(timespec="seconds"),
        "approval_status": st.session_state["approval_status"],
        "approval_timestamp": st.session_state["approval_timestamp"],
        "disclaimer": "Prototype MVP. AI prepares draft; responsible engineer remains accountable. No structural/safety/contractual certification.",
        "header": {**meta, "report_date": str(meta.get("report_date", ""))},
        "language": {
            "selected": st.session_state["selected_language"],
            "detected": st.session_state["detected_language"],
            "confidence": st.session_state["transcript_confidence"],
        },
        "transcript": {
            "original": st.session_state["original_transcript"],
            "corrected": st.session_state["corrected_transcript"],
            "normalized": st.session_state["normalized_transcript"],
        },
        "dpr_sections": st.session_state["dpr_data"],
        "photos": [
            {
                "id": p["id"],
                "filename": p["filename"],
                "activity_ref": p["activity_ref"],
                "caption": p["caption"],
                "capture_date": p["capture_date"],
                "is_demo": p.get("is_demo", False),
            }
            for p in st.session_state["photos"]
        ],
        "validation_flags": st.session_state["validation_flags"],
        "clarification_history": st.session_state["clarification_history"],
        "reviewer_comments": st.session_state["reviewer_comments"],
    }
    return json.dumps(payload, ensure_ascii=False, indent=2)


def build_dpr_csv() -> str:
    """Build flattened CSV export covering all extracted DPR items & provenance."""
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["Section", "Item / Trade / Equipment", "Location", "Quantity / Count", "Unit / Shift / Duration", "Status / Cause", "Remarks / Action", "Provenance", "Evidence Quote"])
    d = st.session_state["dpr_data"]

    for a in d.get("activities", []):
        writer.writerow(["Work Progress", a.get("activity") or "Needs Confirmation", a.get("location") or "", a.get("quantity") if a.get("quantity") is not None else "", a.get("unit") or "", a.get("status") or "", a.get("remarks") or "", a.get("provenance") or "", a.get("evidence_quote") or ""])
    for m in d.get("manpower", []):
        writer.writerow(["Manpower", m.get("trade") or "", "", m.get("headcount") if m.get("headcount") is not None else "", m.get("shift") or "", "", "", m.get("provenance") or "", m.get("evidence_quote") or ""])
    for e in d.get("equipment", []):
        writer.writerow(["Equipment", e.get("type") or "", "", e.get("count") if e.get("count") is not None else "", e.get("hours") or "", e.get("status") or "", "", e.get("provenance") or "", e.get("evidence_quote") or ""])
    for mt in d.get("materials", []):
        writer.writerow(["Materials", mt.get("material") or "", "", mt.get("quantity") if mt.get("quantity") is not None else "", mt.get("unit") or "", "", "", mt.get("provenance") or "", mt.get("evidence_quote") or ""])
    for dl in d.get("delays", []):
        writer.writerow(["Delays", dl.get("activity") or "Needs Confirmation", "", "", dl.get("duration") or "", dl.get("cause") or "", f"{dl.get('action') or ''} {dl.get('follow_up') or ''}".strip(), dl.get("provenance") or "", dl.get("evidence_quote") or ""])
    for is_ in d.get("issues", []):
        writer.writerow(["Issues / Safety", is_.get("observation") or "", is_.get("location") or "", "", is_.get("duration") or "", is_.get("responsible") or "", is_.get("action") or "", is_.get("provenance") or "", is_.get("evidence_quote") or ""])
    for ns in d.get("next_steps", []):
        writer.writerow(["Next-Day Plan", ns.get("planned_activity") or "", "", "", "", "", ns.get("dependency") or "", ns.get("provenance") or "", ns.get("evidence_quote") or ""])
    return buf.getvalue()


def get_activity_dropdown_options() -> List[str]:
    """Return list of current activities for manual photo association dropdown (FR-07)."""
    opts = ["Unassigned Photo Bucket"]
    for idx, a in enumerate(st.session_state["dpr_data"].get("activities", []), 1):
        label = a.get("activity") or f"Activity #{idx}"
        loc = f" ({a.get('location')})" if a.get("location") else ""
        qty = f" — {a.get('quantity')} {a.get('unit') or ''}".strip() if a.get("quantity") is not None else ""
        full = f"{idx}. {label}{loc}{qty}"
        if full not in opts:
            opts.append(full)
    return opts


# ==============================================================================
# 5. SIDEBAR NAVIGATION + API SETTINGS + ONE-CLICK DEMO CONTROLS
# ==============================================================================
def render_sidebar() -> None:
    with st.sidebar:
        st.markdown(
            """
            <div style="text-align:center; padding:0.4rem 0 0.6rem 0;">
                <div style="font-size:2.3rem;">🏗️</div>
                <div style="font-family:'Poppins',sans-serif; font-weight:800; font-size:1.08rem; color:#FFFFFF;">SiteReport AI</div>
                <div style="font-size:0.74rem; color:#B0C4DE;">PakAngels Cohort 12 MVP</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # Navigation Menu using streamlit-option-menu
        default_idx = NAV_ITEMS.index(st.session_state["nav_page"]) if st.session_state["nav_page"] in NAV_ITEMS else 0
        if OPTION_MENU_AVAILABLE:
            selected = option_menu(
                menu_title=None,
                options=NAV_ITEMS,
                icons=NAV_ICONS,
                default_index=default_idx,
                key="sidebar_opt_menu",
                styles={
                    "container": {"padding": "0!important", "background-color": "transparent"},
                    "icon": {"color": "#FFB300", "font-size": "16px"},
                    "nav-link": {
                        "font-size": "13.5px",
                        "font-weight": "600",
                        "color": "#E2E8F0",
                        "text-align": "left",
                        "margin": "3px 0px",
                        "border-radius": "10px",
                    },
                    "nav-link-selected": {"background-color": "#FF6B35", "color": "#FFFFFF"},
                },
            )
            if selected != st.session_state["nav_page"]:
                st.session_state["nav_page"] = selected
                st.rerun()
        else:
            choice = st.radio("Navigate", NAV_ITEMS, index=default_idx, key="sidebar_radio_nav")
            if choice != st.session_state["nav_page"]:
                st.session_state["nav_page"] = choice
                st.rerun()

        st.markdown("---")
        st.markdown("### 🆓 Groq Free-Tier API")
        key_val = st.text_input(
            "Groq API Key (Free Account)",
            type="password",
            value=st.session_state["groq_api_key_input"],
            placeholder="gsk_... (or blank for offline Demo)",
            help="Free key from console.groq.com (no credit card needed). On Streamlit Cloud, add GROQ_API_KEY in App Settings → Secrets.",
            key="sidebar_api_key",
        )
        st.session_state["groq_api_key_input"] = key_val
        active_key = get_groq_api_key()
        if active_key:
            st.success("✅ Groq Free API Key Active")
            if st.button("🔄 Detect Free Models for My Key", width="stretch", key="sb_detect_models"):
                stt_m, llm_m, err_m = fetch_available_groq_models(active_key)
                if err_m:
                    st.warning(err_m)
                else:
                    st.session_state["available_whisper_models"] = stt_m
                    st.session_state["available_llm_models"] = llm_m
                    st.session_state["whisper_model"] = stt_m[0]
                    st.session_state["llm_model"] = llm_m[0]
                    st.toast(f"Detected {len(llm_m)} text + {len(stt_m)} Whisper models!", icon="✅")
                    st.rerun()
        else:
            st.info("ℹ️ 100% Free Offline / Demo Mode (No Key)")

        w_opts = st.session_state.get("available_whisper_models") or list(FREE_WHISPER_MODELS)
        w_idx = w_opts.index(st.session_state["whisper_model"]) if st.session_state["whisper_model"] in w_opts else 0
        st.session_state["whisper_model"] = st.selectbox(
            "Whisper STT Model (Free Tier)",
            w_opts,
            index=w_idx,
            help="whisper-large-v3-turbo is fastest & lightest on Groq's free quota; whisper-large-v3 offers higher accuracy.",
        )

        l_opts = st.session_state.get("available_llm_models") or list(FREE_LLM_MODELS)
        l_idx = l_opts.index(st.session_state["llm_model"]) if st.session_state["llm_model"] in l_opts else 0
        st.session_state["llm_model"] = st.selectbox(
            "Extraction LLM (Free Open-Weight)",
            l_opts,
            index=l_idx,
            help="Only free-tier open-weight models by default. Auto-rotates cleanly if a model hits quota.",
        )
        st.caption("💚 Zero paid APIs or paid models. Works on Streamlit Community Cloud (Free).")

        st.markdown("---")
        st.markdown("### ⚡ Quick Actions")
        if st.button("🚀 Load Demo Sample", type="primary", width="stretch", key="sb_load_demo"):
            load_demo_sample("prompt")
            st.session_state["nav_page"] = "Transcript & AI Draft"
            st.toast("Demo sample loaded with 2 placeholder site photos!", icon="🎉")
            st.rerun()

        c_d1, c_d2 = st.columns(2)
        with c_d1:
            if st.button("🇵🇰 Urdu Demo", width="stretch", key="sb_urdu_demo"):
                load_demo_sample("prd_urdu")
                st.session_state["nav_page"] = "Transcript & AI Draft"
                st.rerun()
        with c_d2:
            if st.button("⚠️ Conflict Demo", width="stretch", key="sb_conflict_demo"):
                load_demo_sample("conflict")
                st.session_state["nav_page"] = "Review & Validate"
                st.rerun()

        sample_script = (
            "=== SAMPLE CONSTRUCTION VOICE NOTE SCRIPTS (FOR DEMO/TESTING) ===\n\n"
            "1) Mixed Roman Urdu (Default Demo):\n"
            "Aaj Block A me 2nd floor ki slab ka concrete hua, 45 cubic meter, 12 mazdoor, 2 mistri, 1 pump, rain ki wajah se 2 ghanta delay hua.\n\n"
            "2) Urdu + English (PRD Appendix A - Missing Location Test):\n"
            "آج 30 cubic meter concrete pour کیا، 12 مزدور کام کر رہے تھے، لیکن بجلی کی خرابی کی وجہ سے دو گھنٹے کام بند رہا۔\n\n"
            "3) English Conflict Test (FR-12):\n"
            "Morning update: Block B ground floor slab concrete pouring 45 cubic meter completed, 12 mazdoor working, 1 pump. "
            "Afternoon update: Supervisor said slab concrete pouring 38 cubic meter completed, 15 mazdoor present. "
            "Electricity failure caused 2 hours delay.\n"
        )
        st.download_button(
            "📥 Sample Audio Text",
            data=sample_script.encode("utf-8"),
            file_name="sample_site_voice_scripts.txt",
            mime="text/plain",
            width="stretch",
            key="sb_dl_sample",
        )

        if st.button("🗑️ Clear All", width="stretch", key="sb_clear"):
            clear_all_data()
            st.toast("Report reset to blank Draft.", icon="🧹")
            st.rerun()

        st.markdown("---")
        st.caption(
            "🔒 **Privacy Notice (PRD §10.1):** Audio & text are sent to Groq API only when you click Transcribe/Extract. "
            "Site photos are NOT sent to Groq LLM in this MVP. Avoid uploading confidential drawings or worker CNICs."
        )


render_sidebar()


# ==============================================================================
# 6. PAGE RENDERERS (Steps 1–5 + Dashboard)
# ==============================================================================
def render_step1_new_report() -> None:
    """FR-01: Create Report Metadata + Quick Demo Launchpad."""
    st.markdown(
        '<div class="glass-card sec-card sec-header">'
        '<div class="sec-title">📋 Step 1: Create New Daily Progress Report (Project Header)</div>'
        '<div style="font-size:0.88rem; color:#52607A;">Apne project ki bunyadi maloomat darj karein — optional fields khali chhodein to "Not Reported" show hoga.</div>'
        "</div>",
        unsafe_allow_html=True,
    )

    meta = st.session_state["project_meta"]
    col1, col2 = st.columns(2)
    with col1:
        project_name = st.text_input(
            "Project Name * (Required)",
            value=meta["project_name"],
            placeholder="e.g., Aspire Commercial Plaza",
            help="Yahan apna project ka naam likhein / Enter the official project title.",
            key="inp_proj_name",
        )
        site_location = st.text_input(
            "Site / Location * (Required)",
            value=meta["site_location"],
            placeholder="e.g., Block A, Gulberg III, Lahore",
            help="Site ka address ya block likhein / Physical construction site location.",
            key="inp_site_loc",
        )
        prepared_by = st.text_input(
            "Prepared By * (Required)",
            value=meta["prepared_by"],
            placeholder="e.g., Engr. Ali Raza",
            help="Report banane wale engineer ka naam / Name of site engineer preparing DPR.",
            key="inp_prep_by",
        )
    with col2:
        report_date = st.date_input(
            "Report Date * (Required)",
            value=meta["report_date"],
            help="Kis din ki progress report hai / Report date (never inferred by AI).",
            key="inp_rep_date",
        )
        auto_no = make_report_no(report_date, 1)
        if report_date != meta["report_date"]:
            meta["report_no"] = auto_no
        report_no = st.text_input(
            "Report No (Auto-generated)",
            value=meta["report_no"] or auto_no,
            help="Auto format: DPR-YYYY-MM-DD-001. Edit if your project uses a custom sequence.",
            key="inp_rep_no",
        )
        reviewed_by = st.text_input(
            "Reviewed By (Optional)",
            value=meta["reviewed_by"],
            placeholder="e.g., Project Manager / Resident Engineer",
            help="Review karne wale senior engineer ka naam (optional).",
            key="inp_rev_by",
        )

    weather = st.text_input(
        "Weather / Site Conditions (Optional — leave blank if unknown)",
        value=meta["weather"],
        placeholder="e.g., Clear, 22°C OR Rainy afternoon",
        help="Sirf verified mausam likhein; khali ho to 'Not Reported' dikhega.",
        key="inp_weather",
    )

    # Auto-save live into session_state
    meta.update(
        {
            "project_name": project_name,
            "site_location": site_location,
            "report_date": report_date,
            "report_no": report_no,
            "prepared_by": prepared_by,
            "reviewed_by": reviewed_by,
            "weather": weather,
        }
    )

    # Language Overview Card (Tier 1 & Tier 2)
    st.markdown(
        """
        <div class="glass-card sec-card sec-weather">
            <div class="sec-title">🌍 Pakistan-Focused Multilingual Support (PRD §5.4)</div>
            <div style="font-size:0.86rem; color:#2C3E50; line-height:1.55;">
                <b>Tier 1 (Primary Test Set):</b> 🇵🇰 Urdu (اردو) • 🇬🇧 English • 🇵🇰 Sindhi (سنڌي) • 🇵🇰 Punjabi (پنجابی) • 🇵🇰 Pashto (پښتو)<br>
                <b>Tier 2 (Best-Effort):</b> Saraiki • Balochi • Hindko • Brahui • Kashmiri • Shina<br>
                <b>Code-Switched Speech:</b> Urdu-English, Sindhi-English, Punjabi-Urdu supported as test objective.<br>
                <b>Output:</b> DPR drafted in English by default; original-language quotes preserved alongside extracted facts.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    b1, b2, b3 = st.columns([1.4, 1.1, 1.1])
    with b1:
        if st.button("Next → Step 2: Capture Voice & Photos", type="primary", width="stretch", key="btn_go_capture"):
            st.session_state["nav_page"] = "Capture"
            st.rerun()
    with b2:
        if st.button("🚀 Load Roman Urdu Demo", width="stretch", key="btn_home_demo"):
            load_demo_sample("prompt")
            st.session_state["nav_page"] = "Transcript & AI Draft"
            st.rerun()
    with b3:
        if st.button("🇵🇰 Load Urdu Mixed Demo", width="stretch", key="btn_home_urdu_demo"):
            load_demo_sample("prd_urdu")
            st.session_state["nav_page"] = "Transcript & AI Draft"
            st.rerun()


def render_step2_capture() -> None:
    """FR-02, FR-03, FR-04, FR-06, FR-20: Language + Voice + Photos + Typed Fallback."""
    st.markdown(
        '<div class="glass-card sec-card sec-progress">'
        '<div class="sec-title">🎙️ Step 2: Capture Field Inputs (Voice + Photos + Text Fallback)</div>'
        '<div style="font-size:0.88rem; color:#52607A;">Mobile ya laptop mic se awaaz record karein, audio file upload karein, camera/gallery se photos lagayein — ya seedha type karein!</div>'
        "</div>",
        unsafe_allow_html=True,
    )

    # --- Language Selector (FR-04) ---
    lang_keys = list(LANGUAGES.keys())
    lang_display = {k: f"{v['flag']} {k} ({v['native']}) — {v['tier']}" for k, v in LANGUAGES.items()}
    sel_lang = st.selectbox(
        "Spoken / Input Language (Boli muntakhib karein)",
        options=lang_keys,
        index=lang_keys.index(st.session_state["selected_language"]) if st.session_state["selected_language"] in lang_keys else 0,
        format_func=lambda k: lang_display[k],
        help="Auto-Detect chunein ya Tier 1 language select karein. Tier 2 languages best-effort hain.",
        key="capture_lang_select",
    )
    st.session_state["selected_language"] = sel_lang
    l_meta = LANGUAGES[sel_lang]
    if "Tier 2" in l_meta["tier"]:
        st.warning(f"⚠️ **{sel_lang} ({l_meta['native']})** is Tier 2 (Best-Effort). {l_meta['hint']}")
    else:
        st.caption(f"ℹ️ {l_meta['hint']}")

    col_voice, col_photos = st.columns(2)

    # --- LEFT: Voice Record / Upload ---
    with col_voice:
        st.markdown(
            '<div class="glass-card sec-card sec-manpower">'
            '<div class="sec-title">🎤 Voice Update (Record or Upload Audio)</div>'
            '<div style="font-size:0.82rem; color:#52607A;">Supports: mp3, m4a, wav, webm, ogg, flac (max 25 MB)</div>'
            "</div>",
            unsafe_allow_html=True,
        )

        # In-browser voice recording (FR-03 & FR-20)
        if MIC_RECORDER_AVAILABLE:
            st.markdown('<span class="badge badge-live"><span class="live-dot"></span> Mic Ready — Tap to Record</span>', unsafe_allow_html=True)
            try:
                rec = mic_recorder(
                    start_prompt="🎙️ Start Recording",
                    stop_prompt="⏹️ Stop Recording",
                    just_once=False,
                    use_container_width=True,
                    key="dpr_mic_recorder",
                )
                if rec and isinstance(rec, dict) and rec.get("bytes"):
                    fmt = rec.get("format") or "webm"
                    st.session_state["audio_bytes"] = rec["bytes"]
                    st.session_state["audio_filename"] = f"recorded_note.{fmt}"
                    st.session_state["audio_source"] = "recorded"
                    st.session_state["audio_error"] = None
                    st.success(f"✅ Voice recorded ({len(rec['bytes'])/1024:.1f} KB, .{fmt})")
            except Exception as exc:
                st.warning(f"Mic recorder unavailable on this browser ({exc}). Please use Audio Upload below.")
        else:
            st.info("Install `streamlit-mic-recorder` for live browser recording. Use Audio File Upload below.")

        # Audio file upload fallback (FR-02)
        uploaded_audio = st.file_uploader(
            "Or Upload Audio File (Max 25 MB)",
            type=None,  # Validate manually so invalid types produce friendly error!
            help="Allowed: mp3, m4a, wav, webm, ogg, flac. Invalid/oversized files are handled gracefully.",
            key="capture_audio_upload",
        )
        if uploaded_audio is not None:
            ext = Path(uploaded_audio.name).suffix.lower().lstrip(".")
            raw = uploaded_audio.getvalue()
            if ext not in ALLOWED_AUDIO_EXTS:
                st.error(f"❌ Invalid audio file `.{ext}`! Allowed formats: {', '.join(ALLOWED_AUDIO_EXTS)}.")
                st.session_state["audio_error"] = f"Invalid file type: .{ext}"
            elif len(raw) > MAX_AUDIO_BYTES:
                st.error(f"❌ Audio too large ({len(raw)/(1024*1024):.1f} MB). Maximum allowed is {MAX_AUDIO_MB} MB.")
                st.session_state["audio_error"] = "Oversized audio file"
            else:
                st.session_state["audio_bytes"] = raw
                st.session_state["audio_filename"] = uploaded_audio.name
                st.session_state["audio_source"] = "upload"
                st.session_state["audio_error"] = None
                st.success(f"🎧 Attached: `{uploaded_audio.name}` ({len(raw)/1024:.1f} KB)")

        if st.session_state["audio_bytes"]:
            ext_p = Path(st.session_state["audio_filename"]).suffix.lower().lstrip(".") or "webm"
            st.audio(st.session_state["audio_bytes"], format=f"audio/{ext_p}")
            if st.button("⚡ Transcribe Audio with Groq Whisper", type="primary", width="stretch", key="btn_transcribe_now"):
                api_key = get_groq_api_key()
                with st.spinner("Transcribing audio via Groq Whisper..."):
                    show_lottie("transcribe", height=95, fallback_emoji="🏗️", caption="AI Whisper transcribing your voice note...")
                    res = transcribe_audio(
                        st.session_state["audio_bytes"],
                        st.session_state["audio_filename"],
                        st.session_state["selected_language"],
                        api_key,
                        st.session_state["whisper_model"],
                    )
                if res["ok"]:
                    st.session_state["original_transcript"] = res["text"]
                    st.session_state["corrected_transcript"] = res["text"]
                    st.session_state["normalized_transcript"] = normalize_transcript(res["text"])
                    st.session_state["detected_language"] = res["language"]
                    st.session_state["transcript_confidence"] = res["confidence"]
                    st.session_state["transcription_mode"] = "groq"
                    st.session_state["last_api_error"] = None
                    st.success("✅ Transcription complete! Opening Step 3...")
                    st.session_state["nav_page"] = "Transcript & AI Draft"
                    st.rerun()
                else:
                    st.session_state["last_api_error"] = res["error"]
                    st.error(f"❌ {res['error']}")

    # --- RIGHT: Site Photos (Gallery + Camera on Mobile) ---
    with col_photos:
        st.markdown(
            '<div class="glass-card sec-card sec-photos">'
            '<div class="sec-title">📸 Site Photos (Gallery Upload or Mobile Camera)</div>'
            '<div style="font-size:0.82rem; color:#52607A;">Photos are NEVER auto-assigned — you confirm each photo-to-activity link in Review.</div>'
            "</div>",
            unsafe_allow_html=True,
        )

        uploaded_imgs = st.file_uploader(
            "Upload Site Photos (JPG, PNG, WEBP)",
            accept_multiple_files=True,
            type=None,  # Validate manually for graceful error handling (FR-06)
            help="Mobile par gallery se multiple site photos select karein.",
            key="capture_photo_upload",
        )
        if uploaded_imgs:
            existing_names = {p["filename"] for p in st.session_state["photos"]}
            for up in uploaded_imgs:
                ext = Path(up.name).suffix.lower().lstrip(".")
                if ext not in ALLOWED_IMAGE_EXTS:
                    st.warning(f"⚠️ Skipped unsupported file `{up.name}`. Allowed: {', '.join(ALLOWED_IMAGE_EXTS)}.")
                    continue
                if up.name in existing_names:
                    continue
                try:
                    raw_img = up.getvalue()
                    # Verify valid image via Pillow
                    Image.open(io.BytesIO(raw_img)).verify()
                    pid = f"PH-{len(st.session_state['photos']) + 1:02d}"
                    st.session_state["photos"].append(
                        {
                            "id": pid,
                            "filename": up.name,
                            "bytes": raw_img,
                            "ext": ext,
                            "caption": "",
                            "activity_ref": "Unassigned Photo Bucket",
                            "capture_date": str(st.session_state["project_meta"]["report_date"]),
                            "is_demo": False,
                        }
                    )
                    existing_names.add(up.name)
                except Exception:
                    st.error(f"❌ Could not read image `{up.name}` — file may be corrupt.")

        with st.expander("📷 Take Photo with Device Camera (Mobile / Webcam)", expanded=False):
            cam_photo = st.camera_input("Capture Site Photo", key="capture_camera_input")
            if cam_photo is not None:
                cname = f"camera_{dt.datetime.now().strftime('%H%M%S')}.jpg"
                raw_cam = cam_photo.getvalue()
                if not any(p["bytes"] == raw_cam for p in st.session_state["photos"]):
                    pid = f"PH-{len(st.session_state['photos']) + 1:02d}"
                    st.session_state["photos"].append(
                        {
                            "id": pid,
                            "filename": cname,
                            "bytes": raw_cam,
                            "ext": "jpg",
                            "caption": "Captured via device camera",
                            "activity_ref": "Unassigned Photo Bucket",
                            "capture_date": str(st.session_state["project_meta"]["report_date"]),
                            "is_demo": False,
                        }
                    )
                    st.success(f"📸 Captured `{cname}`!")

        # Photo Thumbnail Preview + Delete Option (FR-06)
        if st.session_state["photos"]:
            st.markdown(f"**Attached Photos ({len(st.session_state['photos'])}):**")
            to_delete: Optional[int] = None
            pcols = st.columns(2)
            for idx, p in enumerate(st.session_state["photos"]):
                with pcols[idx % 2]:
                    st.image(p["bytes"], caption=f"{p['id']}: {p['filename']}", width="stretch")
                    if st.button(f"🗑️ Remove {p['id']}", key=f"del_photo_{idx}_{p['id']}", width="stretch"):
                        to_delete = idx
            if to_delete is not None:
                st.session_state["photos"].pop(to_delete)
                st.rerun()
        else:
            st.caption("No photos attached yet.")

    # --- Typed / Pasted Fallback (Urdu, Sindhi, Pashto, Shahmukhi, Roman Urdu, English) ---
    st.markdown("---")
    st.markdown(
        '<div class="glass-card sec-card sec-materials">'
        '<div class="sec-title">⌨️ Typed / Pasted Site Update (Fallback or Direct Input)</div>'
        '<div style="font-size:0.84rem; color:#52607A;">Accepts Arabic-script (اردو، سنڌي، پنجابی، پښتو), Roman Urdu, and English if audio fails or noisy site prevents recording.</div>'
        "</div>",
        unsafe_allow_html=True,
    )
    typed_text = st.text_area(
        "Type or paste your site update here",
        value=st.session_state["original_transcript"],
        height=130,
        placeholder="Example: Aaj Block A me 2nd floor ki slab ka concrete hua, 45 cubic meter, 12 mazdoor, 2 mistri, 1 pump, rain ki wajah se 2 ghanta delay hua",
        help="Yahan site ki update Urdu, Roman Urdu, Sindhi, Punjabi, Pashto ya English mein likhein.",
        key="capture_typed_fallback",
    )
    if is_rtl_text(typed_text):
        st.markdown(f'<div class="rtl-box" dir="rtl">{html.escape(typed_text)}</div>', unsafe_allow_html=True)

    c1, c2 = st.columns([1.4, 1.0])
    with c1:
        if st.button("Proceed → Step 3: Transcript & AI Draft", type="primary", width="stretch", key="btn_cap_next"):
            if typed_text.strip() != st.session_state["original_transcript"].strip():
                st.session_state["original_transcript"] = typed_text.strip()
                st.session_state["corrected_transcript"] = typed_text.strip()
                st.session_state["normalized_transcript"] = normalize_transcript(typed_text.strip())
                st.session_state["transcription_mode"] = "manual"
                if st.session_state["detected_language"] == "Not detected yet":
                    st.session_state["detected_language"] = st.session_state["selected_language"]
            st.session_state["nav_page"] = "Transcript & AI Draft"
            st.rerun()
    with c2:
        if st.button("🚀 Fill Roman Urdu Demo Update", width="stretch", key="btn_cap_demo"):
            load_demo_sample("prompt")
            st.session_state["nav_page"] = "Transcript & AI Draft"
            st.rerun()


def render_step3_transcript_and_extract() -> None:
    """FR-05, FR-08..12, Bounded Clarification Loop (max 3 rounds)."""
    st.markdown(
        '<div class="glass-card sec-card sec-equipment">'
        '<div class="sec-title">🤖 Step 3: Transcript Correction, AI Extraction & Validation Flags</div>'
        '<div style="font-size:0.88rem; color:#52607A;">Pehle transcript check aur durust karein, phir AI draft extract karein. Agar API key na ho to Rule-Based Fallback automatically kaam karega.</div>'
        "</div>",
        unsafe_allow_html=True,
    )

    if st.session_state.get("last_api_error"):
        st.error(f"⚠️ Last API Notice: {st.session_state['last_api_error']}")
        if st.button("🔄 Retry with Groq API", key="btn_retry_api"):
            st.session_state["last_api_error"] = None
            st.rerun()

    # Language & Confidence Badges
    conf_label = st.session_state["transcript_confidence"] or "Not provided / Manual"
    det_lang = st.session_state["detected_language"]
    st.markdown(
        f"""
        <div style="display:flex; flex-wrap:wrap; gap:0.5rem; margin-bottom:0.7rem;">
            <span class="badge badge-draft">🌐 Detected: {html.escape(str(det_lang))}</span>
            <span class="badge badge-source">📊 Confidence: {html.escape(str(conf_label))}</span>
            <span class="badge badge-edited">⚙️ Extractor: {html.escape(st.session_state['extraction_mode'] or 'Pending')}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # FR-05: Editable Transcript (keeps original untouched for traceability!)
    col_tr, col_norm = st.columns([1.45, 1.0])
    with col_tr:
        edited_tr = st.text_area(
            "Editable Transcript (Engineer Review Before/After Extraction)",
            value=st.session_state["corrected_transcript"] or st.session_state["original_transcript"],
            height=155,
            placeholder="Record audio in Capture tab, load Demo Sample, or type your update here...",
            help="Agar Whisper ne koi lafz ghalat likha ho to yahan seedha theek kar dein.",
            key="txt_edit_transcript",
        )
        st.session_state["corrected_transcript"] = edited_tr
        if is_rtl_text(edited_tr):
            st.markdown("**RTL Preview (Arabic Script):**")
            st.markdown(f'<div class="rtl-box" dir="rtl">{html.escape(edited_tr)}</div>', unsafe_allow_html=True)

    with col_norm:
        with st.expander("🔍 Original Verbatim Transcript (Locked Audit Copy)", expanded=True):
            orig = st.session_state["original_transcript"] or "(No original transcript recorded)"
            if is_rtl_text(orig):
                st.markdown(f'<div class="rtl-box" dir="rtl">{html.escape(orig)}</div>', unsafe_allow_html=True)
            else:
                st.markdown(f'<div class="ltr-quote">{html.escape(orig)}</div>', unsafe_allow_html=True)
        norm_now = normalize_transcript(edited_tr)
        st.session_state["normalized_transcript"] = norm_now
        with st.expander("🧰 Normalized Construction Terms (Stage B)", expanded=False):
            st.caption(norm_now or "Empty")

    # Extract buttons: Groq LLM + Deterministic Fallback
    ex1, ex2, ex3 = st.columns([1.3, 1.2, 0.9])
    with ex1:
        if st.button("🤖 Extract Structured DPR (Groq Free LLM)", type="primary", width="stretch", key="btn_extract_groq"):
            if not edited_tr.strip():
                st.warning("Transcript is empty! Please type or record a site update first.")
            else:
                if not st.session_state["original_transcript"].strip():
                    st.session_state["original_transcript"] = edited_tr.strip()
                api_key = get_groq_api_key()
                with st.spinner("Extracting strictly factual JSON via Groq Free LLM..."):
                    show_lottie("extract", height=90, fallback_emoji="🤖", caption="Free AI Extracting facts (no guessing!)...")
                    if api_key:
                        res = extract_with_groq(edited_tr, st.session_state["selected_language"], api_key, st.session_state["llm_model"])
                    else:
                        res = {"ok": False, "error": "No Groq API key — running free offline Rule-Based Fallback Extractor."}
                if res["ok"]:
                    st.session_state["dpr_data"] = res["data"]
                    st.session_state["detected_language"] = res.get("detected_language", st.session_state["detected_language"])
                    if res.get("confidence"):
                        st.session_state["transcript_confidence"] = res["confidence"]
                    used_m = res.get("model_used", st.session_state["llm_model"])
                    st.session_state["model_used_last"] = used_m
                    st.session_state["extraction_mode"] = f"groq ({used_m})"
                    st.session_state["last_api_error"] = None
                    st.success(f"✅ Extracted & Pydantic-validated using free model `{used_m}`!")
                else:
                    st.session_state["last_api_error"] = res["error"]
                    st.session_state["dpr_data"] = fallback_extractor(edited_tr, st.session_state["selected_language"])
                    st.session_state["extraction_mode"] = "fallback"
                    st.warning(f"⚠️ {res['error']} — Extracted using local Rule-Based Fallback so workflow continues smoothly!")
                st.session_state["validation_flags"] = validate_report(
                    st.session_state["project_meta"], st.session_state["dpr_data"], st.session_state["photos"]
                )
                st.session_state["approval_status"] = (
                    "Needs Clarification"
                    if any(f["required"] for f in st.session_state["validation_flags"])
                    else "Draft"
                )
                st.rerun()

    with ex2:
        if st.button("🧩 Run Rule-Based Fallback (Offline)", width="stretch", key="btn_extract_fallback"):
            if not edited_tr.strip():
                st.warning("Transcript is empty!")
            else:
                if not st.session_state["original_transcript"].strip():
                    st.session_state["original_transcript"] = edited_tr.strip()
                st.session_state["dpr_data"] = fallback_extractor(edited_tr, st.session_state["selected_language"])
                st.session_state["extraction_mode"] = "fallback"
                st.session_state["validation_flags"] = validate_report(
                    st.session_state["project_meta"], st.session_state["dpr_data"], st.session_state["photos"]
                )
                st.session_state["approval_status"] = (
                    "Needs Clarification"
                    if any(f["required"] for f in st.session_state["validation_flags"])
                    else "Draft"
                )
                st.success("✅ Offline regex extraction completed!")
                st.rerun()

    with ex3:
        if st.button("Next → Review", width="stretch", key="btn_s3_next"):
            st.session_state["nav_page"] = "Review & Validate"
            st.rerun()

    # Re-run deterministic validation cleanly
    flags = validate_report(st.session_state["project_meta"], st.session_state["dpr_data"], st.session_state["photos"])
    st.session_state["validation_flags"] = flags

    # --- Show Validation Flags (FR-11 & FR-12) ---
    st.markdown("---")
    st.markdown(f"### 🚦 Validation Flags ({len(flags)}) — Required vs Optional")
    if flags:
        for fl in flags:
            cls = "flag-error" if fl["severity"] == "error" else ("flag-warning" if fl["severity"] == "warning" else "flag-info")
            req_tag = "REQUIRED" if fl.get("required") else "OPTIONAL"
            icon = "🔴" if fl["severity"] == "error" else ("🟡" if fl["severity"] == "warning" else "🔵")
            st.markdown(
                f"""
                <div class="flag-card {cls}">
                    <b>{icon} [{fl['id']}] {html.escape(fl['type'])} • {req_tag} — {html.escape(fl['field'])}</b><br>
                    {html.escape(fl['message'])}<br>
                    <span style="color:#455A64; font-size:0.82rem;">💡 {html.escape(fl['suggestion'])}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )
    else:
        st.success("✅ No missing required fields or conflicts flagged!")

    # --- Quick AI Draft Snapshot ---
    d = st.session_state["dpr_data"]
    with st.expander("📄 View Extracted Structured Draft Summary (Source Traceability)", expanded=True):
        sc1, sc2 = st.columns(2)
        with sc1:
            st.markdown("**🏗️ Activities**")
            for a in d.get("activities", []):
                q_str = f"{a['quantity']} {a.get('unit') or ''}" if a.get("quantity") is not None else "Needs Confirmation"
                st.markdown(f"- **{safe_esc(a.get('activity'), 'Needs Confirmation')}** | Loc: `{safe_esc(a.get('location'), 'Needs Conf.')}` | Qty: `{q_str}` {provenance_badge_html(a.get('provenance',''))}", unsafe_allow_html=True)
                if a.get("evidence_quote"):
                    st.markdown(render_quote_html(a["evidence_quote"]), unsafe_allow_html=True)
            if not d.get("activities"):
                st.caption("None extracted.")

            st.markdown("**👷 Manpower**")
            for m in d.get("manpower", []):
                st.markdown(f"- **{safe_esc(m.get('trade'), 'Needs Conf.')}**: `{safe_esc(m.get('headcount'), '?')}` {provenance_badge_html(m.get('provenance',''))}", unsafe_allow_html=True)
            if not d.get("manpower"):
                st.caption("None extracted.")

        with sc2:
            st.markdown("**🚜 Equipment**")
            for e in d.get("equipment", []):
                st.markdown(f"- **{safe_esc(e.get('type'))}**: `{safe_esc(e.get('count'), '-')}` ({safe_esc(e.get('status'), 'Not Reported')}) {provenance_badge_html(e.get('provenance',''))}", unsafe_allow_html=True)
            if not d.get("equipment"):
                st.caption("None extracted.")

            st.markdown("**⚠️ Delays / Blockers**")
            for dl in d.get("delays", []):
                st.markdown(f"- **Cause:** `{safe_esc(dl.get('cause'), 'Needs Conf.')}` | **Duration:** `{safe_esc(dl.get('duration'), 'Needs Conf.')}` | **Activity:** `{safe_esc(dl.get('activity'), 'Needs Conf.')}`", unsafe_allow_html=True)
                if dl.get("evidence_quote"):
                    st.markdown(render_quote_html(dl["evidence_quote"]), unsafe_allow_html=True)
            if not d.get("delays"):
                st.caption("No delays reported.")

    # --- Bounded Clarification Loop (Max 3 Rounds!) ---
    st.markdown("---")
    round_no = st.session_state["clarification_round"]
    st.markdown(
        f"""
        <div class="glass-card sec-card sec-plan">
            <div class="sec-title">💬 Bounded Clarification Loop — Round {round_no} / {MAX_CLARIFICATION_ROUNDS}</div>
            <div style="font-size:0.84rem; color:#52607A;">Agentic guardrail: max 3 targeted clarification rounds to resolve missing or conflicting facts before engineer approval.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if round_no >= MAX_CLARIFICATION_ROUNDS:
        st.info("ℹ️ Maximum 3 clarification rounds completed. Please finish any remaining edits manually in **Review & Validate**.")
    else:
        qs = generate_clarification_questions(flags, d, st.session_state["selected_language"])
        if qs:
            with st.form(f"clarification_form_r{round_no}"):
                answers: Dict[str, str] = {}
                for q in qs:
                    is_ur_q = is_rtl_text(q["question"])
                    if is_ur_q:
                        st.markdown(f'<div class="rtl-box" dir="rtl" style="margin-bottom:0.3rem;">❓ {html.escape(q["question"])}</div>', unsafe_allow_html=True)
                    answers[q["flag_id"]] = st.text_input(
                        f"❓ {q['question']}" if not is_ur_q else f"Answer for {q['flag_id']} ({q['field']})",
                        placeholder="Leave blank to keep as 'Needs Confirmation'...",
                        key=f"clar_ans_{round_no}_{q['flag_id']}",
                    )
                submitted = st.form_submit_button("✅ Incorporate Answers & Re-Validate", type="primary", width="stretch")
                if submitted:
                    changed = apply_clarification_answers(answers, qs)
                    st.session_state["clarification_round"] = round_no + 1
                    st.session_state["clarification_history"].append(
                        {"round": round_no + 1, "questions": qs, "answers": {k: v for k, v in answers.items() if v.strip()}}
                    )
                    st.session_state["validation_flags"] = validate_report(
                        st.session_state["project_meta"], st.session_state["dpr_data"], st.session_state["photos"]
                    )
                    st.success(f"Updated {changed} field(s) marked as User-Edited! Re-validated (Round {round_no + 1}/{MAX_CLARIFICATION_ROUNDS}).")
                    st.rerun()
        else:
            st.success("✅ No required clarification questions remaining — ready for Review & Approval!")


def _rows_to_df(rows: List[Dict[str, Any]], cols: List[str], float_cols: Optional[List[str]] = None, int_cols: Optional[List[str]] = None) -> pd.DataFrame:
    float_cols = float_cols or []
    int_cols = int_cols or []
    if not rows:
        data: Dict[str, Any] = {}
        for c in cols:
            if c in float_cols:
                data[c] = pd.Series(dtype="float64")
            elif c in int_cols:
                data[c] = pd.Series(dtype="Int64")
            else:
                data[c] = pd.Series(dtype="object")
        return pd.DataFrame(data)
    cleaned = [{c: r.get(c) for c in cols} for r in rows]
    df = pd.DataFrame(cleaned)
    for c in float_cols:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce")
    for c in int_cols:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce").astype("Int64")
    return df


def render_step4_review_validate() -> None:
    """FR-07, FR-13, FR-14, FR-16: Full Editable DPR Form + Manual Photo Mapping + Approval."""
    st.markdown(
        '<div class="glass-card sec-card sec-safety">'
        '<div class="sec-title">✍️ Step 4: Engineer Review, Editable Tables, Photo Mapping & Approval</div>'
        '<div style="font-size:0.88rem; color:#52607A;">Har field ko edit karein, har photo ko sahi activity se link karein, aur review mukammal honay par Approve karein.</div>'
        "</div>",
        unsafe_allow_html=True,
    )

    d = st.session_state["dpr_data"]

    # Highlight open conflict/missing counts right at top
    flags = validate_report(st.session_state["project_meta"], d, st.session_state["photos"])
    st.session_state["validation_flags"] = flags
    n_conf = sum(1 for f in flags if f["type"] == "Conflict")
    n_req = sum(1 for f in flags if f["required"] and f["type"] != "Conflict")
    c_top1, c_top2, c_top3 = st.columns(3)
    c_top1.metric("🔴 Conflicts (Preserved Both)", n_conf)
    c_top2.metric("🟡 Missing Required Flags", n_req)
    c_top3.metric("📸 Unassigned Photos", sum(1 for p in st.session_state["photos"] if p.get("activity_ref") == "Unassigned Photo Bucket"))

    # --- 1. Editable Work Progress ---
    st.markdown('<div class="sec-title" style="color:#FF6B35;">🏗️ Work Progress (Add / Edit / Delete Rows)</div>', unsafe_allow_html=True)
    act_cols = ["activity", "location", "quantity", "unit", "status", "remarks", "evidence_quote", "provenance"]
    act_df = _rows_to_df(d.get("activities", []), act_cols, float_cols=["quantity"])
    edited_act = st.data_editor(
        act_df,
        num_rows="dynamic",
        width="stretch",
        key="ed_activities",
        column_config={
            "activity": st.column_config.TextColumn("Activity Description"),
            "location": st.column_config.TextColumn("Work Location"),
            "quantity": st.column_config.NumberColumn("Quantity", format="%.2f"),
            "unit": st.column_config.TextColumn("Unit"),
            "status": st.column_config.SelectboxColumn("Status", options=["Completed", "In Progress", "Delayed", "Not Started", "Needs Confirmation"]),
            "remarks": st.column_config.TextColumn("Remarks"),
            "evidence_quote": st.column_config.TextColumn("Evidence Quote"),
            "provenance": st.column_config.SelectboxColumn("Source / Provenance", options=PROVENANCE_OPTIONS, default="User-Edited"),
        },
    )

    # --- 2. Editable Manpower ---
    st.markdown('<div class="sec-title" style="color:#004E89; margin-top:0.8rem;">👷 Manpower</div>', unsafe_allow_html=True)
    mp_cols = ["trade", "headcount", "shift", "evidence_quote", "provenance"]
    edited_mp = st.data_editor(
        _rows_to_df(d.get("manpower", []), mp_cols, int_cols=["headcount"]),
        num_rows="dynamic",
        width="stretch",
        key="ed_manpower",
        column_config={
            "trade": st.column_config.TextColumn("Trade / Category"),
            "headcount": st.column_config.NumberColumn("Headcount", step=1, format="%d"),
            "shift": st.column_config.TextColumn("Shift (if stated)"),
            "evidence_quote": st.column_config.TextColumn("Evidence Quote"),
            "provenance": st.column_config.SelectboxColumn("Provenance", options=PROVENANCE_OPTIONS, default="User-Edited"),
        },
    )

    # --- 3. Editable Equipment ---
    st.markdown('<div class="sec-title" style="color:#7B2CBF; margin-top:0.8rem;">🚜 Equipment</div>', unsafe_allow_html=True)
    eq_cols = ["type", "count", "hours", "status", "evidence_quote", "provenance"]
    edited_eq = st.data_editor(
        _rows_to_df(d.get("equipment", []), eq_cols, int_cols=["count"]),
        num_rows="dynamic",
        width="stretch",
        key="ed_equipment",
        column_config={
            "type": st.column_config.TextColumn("Equipment Type"),
            "count": st.column_config.NumberColumn("Count", step=1, format="%d"),
            "hours": st.column_config.TextColumn("Operating Hours"),
            "status": st.column_config.TextColumn("Status"),
            "evidence_quote": st.column_config.TextColumn("Evidence Quote"),
            "provenance": st.column_config.SelectboxColumn("Provenance", options=PROVENANCE_OPTIONS, default="User-Edited"),
        },
    )

    # --- 4. Editable Materials ---
    st.markdown('<div class="sec-title" style="color:#00897B; margin-top:0.8rem;">📦 Materials (Only if explicitly stated)</div>', unsafe_allow_html=True)
    mat_cols = ["material", "quantity", "unit", "evidence_quote", "provenance"]
    edited_mat = st.data_editor(
        _rows_to_df(d.get("materials", []), mat_cols, float_cols=["quantity"]),
        num_rows="dynamic",
        width="stretch",
        key="ed_materials",
        column_config={
            "material": st.column_config.TextColumn("Material Type"),
            "quantity": st.column_config.NumberColumn("Quantity", format="%.2f"),
            "unit": st.column_config.TextColumn("Unit"),
            "evidence_quote": st.column_config.TextColumn("Evidence Quote"),
            "provenance": st.column_config.SelectboxColumn("Provenance", options=PROVENANCE_OPTIONS, default="User-Edited"),
        },
    )

    # --- 5. Editable Delays / Blockers ---
    st.markdown('<div class="sec-title" style="color:#D32F2F; margin-top:0.8rem;">⚠️ Delays / Blockers</div>', unsafe_allow_html=True)
    dl_cols = ["activity", "duration", "cause", "action", "follow_up", "evidence_quote", "provenance"]
    edited_dl = st.data_editor(
        _rows_to_df(d.get("delays", []), dl_cols),
        num_rows="dynamic",
        width="stretch",
        key="ed_delays",
        column_config={
            "activity": st.column_config.TextColumn("Affected Activity"),
            "duration": st.column_config.TextColumn("Duration"),
            "cause": st.column_config.TextColumn("Stated Cause"),
            "action": st.column_config.TextColumn("Action Taken"),
            "follow_up": st.column_config.TextColumn("Follow-up"),
            "evidence_quote": st.column_config.TextColumn("Evidence Quote"),
            "provenance": st.column_config.SelectboxColumn("Provenance", options=PROVENANCE_OPTIONS, default="User-Edited"),
        },
    )

    # --- 6. Editable Quality / Safety / Issues ---
    st.markdown('<div class="sec-title" style="color:#00C853; margin-top:0.8rem;">🛡️ Quality / Safety / Other Issues (No Certification)</div>', unsafe_allow_html=True)
    is_cols = ["observation", "location", "duration", "action", "follow_up", "responsible", "evidence_quote", "provenance"]
    edited_is = st.data_editor(
        _rows_to_df(d.get("issues", []), is_cols),
        num_rows="dynamic",
        width="stretch",
        key="ed_issues",
        column_config={
            "observation": st.column_config.TextColumn("Observation"),
            "location": st.column_config.TextColumn("Location"),
            "duration": st.column_config.TextColumn("Duration"),
            "action": st.column_config.TextColumn("Action Taken"),
            "follow_up": st.column_config.TextColumn("Follow-up"),
            "responsible": st.column_config.TextColumn("Responsible Person"),
            "evidence_quote": st.column_config.TextColumn("Evidence Quote"),
            "provenance": st.column_config.SelectboxColumn("Provenance", options=PROVENANCE_OPTIONS, default="User-Edited"),
        },
    )

    # --- 7. Editable Next-Day Plan ---
    st.markdown('<div class="sec-title" style="color:#3F51B5; margin-top:0.8rem;">📅 Next-Day Plan</div>', unsafe_allow_html=True)
    ns_cols = ["planned_activity", "dependency", "evidence_quote", "provenance"]
    edited_ns = st.data_editor(
        _rows_to_df(d.get("next_steps", []), ns_cols),
        num_rows="dynamic",
        width="stretch",
        key="ed_next_steps",
        column_config={
            "planned_activity": st.column_config.TextColumn("Planned Activity"),
            "dependency": st.column_config.TextColumn("Dependencies"),
            "evidence_quote": st.column_config.TextColumn("Evidence Quote"),
            "provenance": st.column_config.SelectboxColumn("Provenance", options=PROVENANCE_OPTIONS, default="User-Edited"),
        },
    )

    def df_to_clean_records(
        df: pd.DataFrame,
        numeric_int_cols: Optional[List[str]] = None,
        numeric_float_cols: Optional[List[str]] = None,
    ) -> List[Dict[str, Any]]:
        numeric_int_cols = numeric_int_cols or []
        numeric_float_cols = numeric_float_cols or []
        out: List[Dict[str, Any]] = []
        for rec in df.to_dict(orient="records"):
            cleaned: Dict[str, Any] = {}
            has_content = False
            for k, v in rec.items():
                is_na = False
                try:
                    is_na = bool(pd.isna(v))
                except Exception:
                    is_na = False
                if v is None or is_na or str(v).strip() in {"", "nan", "None", "<NA>"}:
                    cleaned[k] = None
                elif k in numeric_int_cols:
                    cleaned[k] = _safe_int(v)
                    if cleaned[k] is not None:
                        has_content = True
                elif k in numeric_float_cols:
                    cleaned[k] = _safe_float(v)
                    if cleaned[k] is not None:
                        has_content = True
                else:
                    cleaned[k] = str(v).strip()
                    if k not in {"provenance", "status"}:
                        has_content = True
            if has_content:
                if not cleaned.get("provenance"):
                    cleaned["provenance"] = "User-Edited"
                out.append(cleaned)
        return out

    if st.button("💾 Save Table Edits & Re-Validate", type="secondary", width="stretch", key="btn_save_edits"):
        st.session_state["dpr_data"]["activities"] = df_to_clean_records(edited_act, numeric_float_cols=["quantity"])
        st.session_state["dpr_data"]["manpower"] = df_to_clean_records(edited_mp, numeric_int_cols=["headcount"])
        st.session_state["dpr_data"]["equipment"] = df_to_clean_records(edited_eq, numeric_int_cols=["count"])
        st.session_state["dpr_data"]["materials"] = df_to_clean_records(edited_mat, numeric_float_cols=["quantity"])
        st.session_state["dpr_data"]["delays"] = df_to_clean_records(edited_dl)
        st.session_state["dpr_data"]["issues"] = df_to_clean_records(edited_is)
        st.session_state["dpr_data"]["next_steps"] = df_to_clean_records(edited_ns)
        st.session_state["validation_flags"] = validate_report(
            st.session_state["project_meta"], st.session_state["dpr_data"], st.session_state["photos"]
        )
        st.toast("All edits saved & re-validated!", icon="💾")
        st.rerun()

    # --- FR-07: Manual Photo-to-Activity Mapping ---
    st.markdown("---")
    st.markdown('<div class="sec-title" style="color:#E91E63;">📸 Photo-to-Activity Association (User Confirmation Required)</div>', unsafe_allow_html=True)
    if st.session_state["photos"]:
        opts = get_activity_dropdown_options()
        for idx, p in enumerate(st.session_state["photos"]):
            with st.container():
                pc1, pc2 = st.columns([1.0, 2.2])
                with pc1:
                    st.image(p["bytes"], caption=f"{p['id']} • {p['filename']}", width="stretch")
                with pc2:
                    cur = p.get("activity_ref") or "Unassigned Photo Bucket"
                    photo_opts = opts if cur in opts else opts + [cur]
                    p["activity_ref"] = st.selectbox(
                        f"Assign {p['id']} to Activity",
                        options=photo_opts,
                        index=photo_opts.index(cur),
                        help="Har photo ko manually activity se link karein — Unassigned bucket safe default hai.",
                        key=f"map_photo_{idx}_{p['id']}",
                    )
                    p["caption"] = st.text_input(
                        f"Caption for {p['id']}",
                        value=p.get("caption", ""),
                        placeholder="Describe what this photo shows...",
                        key=f"cap_photo_{idx}_{p['id']}",
                    )
                    p["capture_date"] = st.text_input(
                        f"Capture Date for {p['id']}",
                        value=p.get("capture_date", ""),
                        key=f"date_photo_{idx}_{p['id']}",
                    )
    else:
        st.info("No photos attached yet. Go to **Capture** step to add site photos.")

    # --- FR-14: Human Sign-off & Approval ---
    st.markdown("---")
    st.markdown('<div class="sec-title" style="color:#2E7D32;">✅ Review & Approval Control (Human-in-the-Loop)</div>', unsafe_allow_html=True)
    st.session_state["reviewer_comments"] = st.text_area(
        "Reviewer Comments / Notes (Optional)",
        value=st.session_state.get("reviewer_comments", ""),
        placeholder="e.g., Quantities verified with batching plant delivery ticket.",
        key="inp_rev_comments",
    )
    confirm_chk = st.checkbox(
        "I confirm that I am reviewing these site facts as the responsible engineer and understand AI does NOT certify structural safety, quality, or contractual compliance.",
        value=st.session_state["approval_status"] == "Approved",
        key="chk_eng_confirm",
    )

    ap1, ap2, ap3 = st.columns(3)
    with ap1:
        if st.button("👁 Mark as Reviewed", width="stretch", key="btn_mark_reviewed"):
            st.session_state["approval_status"] = "Reviewed"
            st.session_state["approval_timestamp"] = dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            save_current_snapshot()
            st.toast("Status updated to Reviewed!", icon="👁")
            st.rerun()
    with ap2:
        if st.button("✅ Approve DPR & Generate", type="primary", width="stretch", key="btn_approve_dpr"):
            if not confirm_chk:
                st.warning("Please check the engineer accountability confirmation box above before approving.")
            else:
                st.session_state["approval_status"] = "Approved"
                st.session_state["approval_timestamp"] = dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                st.session_state["just_approved"] = True
                save_current_snapshot()
                st.session_state["nav_page"] = "DPR Preview & Export"
                st.rerun()
    with ap3:
        if st.button("⚠️ Flag Needs Clarification", width="stretch", key="btn_mark_clar"):
            st.session_state["approval_status"] = "Needs Clarification"
            st.session_state["approval_timestamp"] = dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            st.rerun()


def _html_table(headers: List[str], rows: List[List[str]]) -> str:
    ths = "".join(f"<th>{html.escape(h)}</th>" for h in headers)
    trs = []
    for r in rows:
        tds = "".join(f"<td>{cell}</td>" for cell in r)
        trs.append(f"<tr>{tds}</tr>")
    return f'<div class="dpr-table-wrap"><table class="dpr-table"><thead><tr>{ths}</tr></thead><tbody>{"".join(trs)}</tbody></table></div>'


def render_step5_preview_export() -> None:
    """FR-13, FR-14, FR-15, FR-21: Complete 12-Section DPR Preview + PDF/JSON/CSV Export."""
    if st.session_state.get("just_approved"):
        st.balloons()
        show_lottie("success", height=110, fallback_emoji="🎉", caption="DPR Approved! Timestamp recorded.")
        st.session_state["just_approved"] = False

    meta = st.session_state["project_meta"]
    d = st.session_state["dpr_data"]
    photos = st.session_state["photos"]
    flags = validate_report(meta, d, photos)
    st.session_state["validation_flags"] = flags

    # Top Export Toolbar
    st.markdown(
        f"""
        <div class="glass-card sec-card sec-header" style="display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:0.6rem;">
            <div>
                <div class="sec-title">📄 Step 5: Final DPR Preview & Export</div>
                <div style="font-size:0.84rem; color:#52607A;">All 12 PRD sections • Original quotes preserved • Export PDF, JSON, or CSV</div>
            </div>
            <div>{status_badge_html(st.session_state['approval_status'])}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    pdf_bytes, pdf_err, rtl_used = generate_pdf(meta, d, photos, flags)
    json_str = build_dpr_json()
    csv_str = build_dpr_csv()
    base_fname = re.sub(r"[^A-Za-z0-9_-]+", "_", meta.get("report_no") or "DPR")

    ex1, ex2, ex3, ex4 = st.columns([1.2, 1.0, 1.0, 0.9])
    with ex1:
        if pdf_bytes:
            st.download_button(
                "📥 Download PDF DPR",
                data=pdf_bytes,
                file_name=f"{base_fname}.pdf",
                mime="application/pdf",
                width="stretch",
                key="dl_pdf",
            )
            if rtl_used:
                st.caption("✅ Unicode + RTL HarfBuzz shaping enabled in PDF.")
            else:
                st.caption("ℹ️ English PDF active (Arabic quotes preserved in app view below).")
        else:
            st.error(f"❌ {pdf_err}")
            if st.button("🔄 Retry PDF Export", key="btn_retry_pdf", width="stretch"):
                st.rerun()
    with ex2:
        st.download_button(
            "📦 Download JSON",
            data=json_str.encode("utf-8"),
            file_name=f"{base_fname}.json",
            mime="application/json",
            width="stretch",
            key="dl_json",
        )
    with ex3:
        st.download_button(
            "📊 Download CSV",
            data=csv_str.encode("utf-8"),
            file_name=f"{base_fname}.csv",
            mime="text/csv",
            width="stretch",
            key="dl_csv",
        )
    with ex4:
        if st.button("✏️ Back to Edit", width="stretch", key="btn_back_edit"):
            st.session_state["nav_page"] = "Review & Validate"
            st.rerun()

    # --- SECTION 1: HEADER ---
    st.markdown(
        f"""
        <div class="glass-card sec-card sec-header">
            <div class="sec-title">1. 📋 Header</div>
            {_html_table(
                ["Field", "Value", "Field", "Value"],
                [
                    ["<b>Project Name</b>", safe_esc(meta.get("project_name")), "<b>Report No</b>", safe_esc(meta.get("report_no"))],
                    ["<b>Site / Location</b>", safe_esc(meta.get("site_location")), "<b>Report Date</b>", safe_esc(meta.get("report_date"))],
                    ["<b>Prepared By</b>", safe_esc(meta.get("prepared_by")), "<b>Reviewed By</b>", safe_esc(meta.get("reviewed_by"))],
                    ["<b>Status</b>", status_badge_html(st.session_state["approval_status"]), "<b>Language Input</b>", safe_esc(st.session_state["detected_language"])],
                ]
            )}
        </div>
        """,
        unsafe_allow_html=True,
    )

    # --- SECTION 2: WEATHER ---
    st.markdown(
        f"""
        <div class="glass-card sec-card sec-weather">
            <div class="sec-title">2. 🌦️ Weather / Site Conditions</div>
            <div>{safe_esc(meta.get('weather'), 'Not Reported (only displayed when explicitly provided)')}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # --- SECTION 3: MANPOWER ---
    mp_rows = [
        [safe_esc(m.get("trade"), "Needs Confirmation"), safe_esc(m.get("headcount"), "Needs Confirmation"), safe_esc(m.get("shift")), provenance_badge_html(m.get("provenance", "")), render_quote_html(m.get("evidence_quote"))]
        for m in d.get("manpower", [])
    ]
    st.markdown(
        f'<div class="glass-card sec-card sec-manpower"><div class="sec-title">3. 👷 Manpower</div>'
        + (_html_table(["Trade / Category", "Headcount", "Shift", "Provenance", "Original Quote"], mp_rows) if mp_rows else "<i>Not Reported</i>")
        + "</div>",
        unsafe_allow_html=True,
    )

    # --- SECTION 4: EQUIPMENT ---
    eq_rows = [
        [safe_esc(e.get("type"), "Needs Confirmation"), safe_esc(e.get("count")), safe_esc(e.get("hours")), safe_esc(e.get("status")), provenance_badge_html(e.get("provenance", "")), render_quote_html(e.get("evidence_quote"))]
        for e in d.get("equipment", [])
    ]
    st.markdown(
        f'<div class="glass-card sec-card sec-equipment"><div class="sec-title">4. 🚜 Equipment</div>'
        + (_html_table(["Type", "Count", "Operating Hours", "Status", "Provenance", "Original Quote"], eq_rows) if eq_rows else "<i>Not Reported</i>")
        + "</div>",
        unsafe_allow_html=True,
    )

    # --- SECTION 5: WORK PROGRESS ---
    act_rows = [
        [
            safe_esc(a.get("activity"), "Needs Confirmation"),
            safe_esc(a.get("location"), "Needs Confirmation"),
            safe_esc(a.get("quantity"), "Needs Confirmation"),
            safe_esc(a.get("unit"), "Needs Confirmation"),
            safe_esc(a.get("status"), "Needs Confirmation"),
            safe_esc(a.get("remarks"), "—"),
            provenance_badge_html(a.get("provenance", "")),
            render_quote_html(a.get("evidence_quote")),
        ]
        for a in d.get("activities", [])
    ]
    st.markdown(
        f'<div class="glass-card sec-card sec-progress"><div class="sec-title">5. 🏗️ Work Progress</div>'
        + (_html_table(["Activity Description", "Location", "Quantity", "Unit", "Status", "Remarks", "Provenance", "Original Quote"], act_rows) if act_rows else "<i>Not Reported</i>")
        + "</div>",
        unsafe_allow_html=True,
    )

    # --- SECTION 6: MATERIALS ---
    mat_rows = [
        [safe_esc(m.get("material"), "Needs Confirmation"), safe_esc(m.get("quantity"), "Needs Confirmation"), safe_esc(m.get("unit"), "—"), provenance_badge_html(m.get("provenance", "")), render_quote_html(m.get("evidence_quote"))]
        for m in d.get("materials", [])
    ]
    st.markdown(
        f'<div class="glass-card sec-card sec-materials"><div class="sec-title">6. 📦 Materials</div>'
        + (_html_table(["Material Type", "Quantity", "Unit", "Provenance", "Original Quote"], mat_rows) if mat_rows else "<i>Not Reported (included only when explicitly stated)</i>")
        + "</div>",
        unsafe_allow_html=True,
    )

    # --- SECTION 7: DELAYS / BLOCKERS ---
    dl_rows = [
        [
            safe_esc(dl.get("activity"), "Needs Confirmation"),
            safe_esc(dl.get("duration"), "Needs Confirmation"),
            safe_esc(dl.get("cause"), "Needs Confirmation"),
            safe_esc(dl.get("action")),
            safe_esc(dl.get("follow_up")),
            render_quote_html(dl.get("evidence_quote")),
        ]
        for dl in d.get("delays", [])
    ]
    st.markdown(
        f'<div class="glass-card sec-card sec-delays"><div class="sec-title">7. ⚠️ Delays / Blockers</div>'
        + (_html_table(["Affected Activity", "Duration", "Stated Cause", "Action Taken", "Follow-up", "Original Quote"], dl_rows) if dl_rows else "<i>No delays reported.</i>")
        + "</div>",
        unsafe_allow_html=True,
    )

    # --- SECTION 8: QUALITY / SAFETY / ISSUES ---
    is_rows = [
        [
            safe_esc(i.get("observation"), "Needs Confirmation"),
            safe_esc(i.get("location")),
            safe_esc(i.get("action")),
            safe_esc(i.get("responsible")),
            provenance_badge_html(i.get("provenance", "")),
        ]
        for i in d.get("issues", [])
    ]
    st.markdown(
        f'<div class="glass-card sec-card sec-safety"><div class="sec-title">8. 🛡️ Quality / Safety / Other Issues (NO Certification)</div>'
        + (_html_table(["Observation", "Location", "Action", "Responsible", "Provenance"], is_rows) if is_rows else "<i>No observations reported. This prototype does NOT certify safety or quality compliance.</i>")
        + "</div>",
        unsafe_allow_html=True,
    )

    # --- SECTION 9: PHOTOGRAPHIC RECORD ---
    st.markdown('<div class="glass-card sec-card sec-photos"><div class="sec-title">9. 📸 Photographic Record</div></div>', unsafe_allow_html=True)
    if photos:
        # Group photos by activity assignment
        assigned = [p for p in photos if p.get("activity_ref") and p.get("activity_ref") != "Unassigned Photo Bucket"]
        unassigned = [p for p in photos if not p.get("activity_ref") or p.get("activity_ref") == "Unassigned Photo Bucket"]
        if assigned:
            st.markdown("**Linked to Activities:**")
            cols = st.columns(2)
            for idx, p in enumerate(assigned):
                with cols[idx % 2]:
                    st.image(p["bytes"], caption=f"{p['id']} ({p['filename']}) → {p['activity_ref']}", width="stretch")
                    st.caption(f"Caption: {p.get('caption') or '—'} | Date: {p.get('capture_date') or 'Not Reported'}")
        if unassigned:
            st.markdown("**🗂️ Unassigned Photo Bucket (Pending Engineer Mapping):**")
            cols = st.columns(2)
            for idx, p in enumerate(unassigned):
                with cols[idx % 2]:
                    st.image(p["bytes"], caption=f"{p['id']} ({p['filename']}) — Unassigned", width="stretch")
                    st.caption(f"Caption: {p.get('caption') or '—'} | Date: {p.get('capture_date') or 'Not Reported'}")
    else:
        st.caption("No site photographs attached.")

    # --- SECTION 10: NEXT-DAY PLAN ---
    ns_rows = [
        [safe_esc(n.get("planned_activity"), "Needs Confirmation"), safe_esc(n.get("dependency")), provenance_badge_html(n.get("provenance", ""))]
        for n in d.get("next_steps", [])
    ]
    st.markdown(
        f'<div class="glass-card sec-card sec-plan"><div class="sec-title">10. 📅 Next-Day Plan</div>'
        + (_html_table(["Planned Activity", "Dependencies", "Provenance"], ns_rows) if ns_rows else "<i>Not Reported</i>")
        + "</div>",
        unsafe_allow_html=True,
    )

    # --- SECTION 11: REVIEW / SIGN-OFF ---
    st.markdown(
        f"""
        <div class="glass-card sec-card sec-signoff">
            <div class="sec-title">11. ✅ Review / Sign-off</div>
            {_html_table(
                ["Prepared By", "Reviewed By", "Approval Status", "Timestamp"],
                [[
                    safe_esc(meta.get("prepared_by")),
                    safe_esc(meta.get("reviewed_by")),
                    status_badge_html(st.session_state["approval_status"]),
                    safe_esc(st.session_state["approval_timestamp"], "Pending Approval"),
                ]]
            )}
            <div style="margin-top:0.5rem; font-size:0.84rem; color:#455A64;"><b>Notes:</b> {safe_esc(st.session_state.get('reviewer_comments'), '—')}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # --- SECTION 12: APPENDIX ---
    with st.expander("12. 📎 Appendix: Full Original Transcript & Validation Flags", expanded=False):
        st.markdown("**Original Source Transcript (Verbatim):**")
        orig = st.session_state.get("original_transcript") or "No transcript recorded."
        if is_rtl_text(orig):
            st.markdown(f'<div class="rtl-box" dir="rtl">{html.escape(orig)}</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="ltr-quote">{html.escape(orig)}</div>', unsafe_allow_html=True)
        if st.session_state.get("corrected_transcript") and st.session_state.get("corrected_transcript") != orig:
            st.markdown("**Engineer-Corrected Transcript:**")
            corr = st.session_state.get("corrected_transcript", "")
            if is_rtl_text(corr):
                st.markdown(f'<div class="rtl-box" dir="rtl">{html.escape(corr)}</div>', unsafe_allow_html=True)
            else:
                st.markdown(f'<div class="ltr-quote">{html.escape(corr)}</div>', unsafe_allow_html=True)
        st.markdown(f"**Validation Flags ({len(flags)}):**")
        if flags:
            for fl in flags:
                st.markdown(f"- **[{fl['id']}] {fl['type']} ({'Required' if fl['required'] else 'Optional'})** — {fl['field']}: {fl['message']}")
        else:
            st.success("No open validation flags.")


def render_dashboard() -> None:
    """Stretch Goal: KPI Cards + Plotly Manpower Bar & Work Status Pie + Compare Two Dates."""
    st.markdown(
        '<div class="glass-card sec-card sec-weather">'
        '<div class="sec-title">📊 Daily Progress Summary Dashboard</div>'
        '<div style="font-size:0.86rem; color:#52607A;">Real-time counts strictly from your current report facts (zero invented metrics!).</div>'
        "</div>",
        unsafe_allow_html=True,
    )

    d = st.session_state["dpr_data"]
    n_act = len(d.get("activities", []))
    total_mp = sum(int(m.get("headcount") or 0) for m in d.get("manpower", []))
    n_issues = len(d.get("issues", []))
    n_delays = len(d.get("delays", []))
    n_conflicts = sum(1 for f in st.session_state["validation_flags"] if f["type"] == "Conflict")

    st.markdown(
        f"""
        <div class="kpi-grid">
            <div class="kpi-card kpi-orange">
                <div class="kpi-label">🏗️ TOTAL ACTIVITIES</div>
                <div class="kpi-value">{n_act}</div>
                <div class="kpi-sub">Extracted work items</div>
            </div>
            <div class="kpi-card kpi-blue">
                <div class="kpi-label">👷 TOTAL MANPOWER</div>
                <div class="kpi-value">{total_mp}</div>
                <div class="kpi-sub">{len(d.get('manpower', []))} trade entries</div>
            </div>
            <div class="kpi-card kpi-red">
                <div class="kpi-label">⚠️ REPORTED DELAYS</div>
                <div class="kpi-value">{n_delays}</div>
                <div class="kpi-sub">{n_conflicts} conflict flag(s)</div>
            </div>
            <div class="kpi-card kpi-teal">
                <div class="kpi-label">🛡️ OPEN ISSUES / BLOCKERS</div>
                <div class="kpi-value">{n_issues}</div>
                <div class="kpi-sub">{len(st.session_state['photos'])} site photo(s)</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    ch1, ch2 = st.columns(2)
    with ch1:
        if d.get("manpower"):
            mp_df = pd.DataFrame([{"Trade": m.get("trade") or "Unconfirmed", "Headcount": int(m.get("headcount") or 0)} for m in d["manpower"]])
            mp_agg = mp_df.groupby("Trade", as_index=False)["Headcount"].sum()
            fig_bar = px.bar(
                mp_agg,
                x="Trade",
                y="Headcount",
                color="Trade",
                title="Manpower by Trade",
                text_auto=True,
                color_discrete_sequence=["#004E89", "#FF6B35", "#00897B", "#7B2CBF", "#0288D1"],
            )
            fig_bar.update_layout(paper_bgcolor="rgba(255,255,255,0.85)", plot_bgcolor="rgba(255,255,255,0.0)", showlegend=False, height=340)
            st.plotly_chart(fig_bar, width="stretch")
        else:
            st.info("Add manpower entries or load Demo Sample to see Manpower by Trade chart.")

    with ch2:
        if d.get("activities"):
            st_df = pd.DataFrame([{"Status": a.get("status") or "Needs Confirmation"} for a in d["activities"]])
            st_agg = st_df.value_counts().reset_index(name="Count")
            fig_pie = px.pie(
                st_agg,
                names="Status",
                values="Count",
                hole=0.45,
                title="Work Progress Status Breakdown",
                color_discrete_sequence=["#00C853", "#FF6B35", "#FFB300", "#0288D1", "#D32F2F"],
            )
            fig_pie.update_layout(paper_bgcolor="rgba(255,255,255,0.85)", height=340)
            st.plotly_chart(fig_pie, width="stretch")
        else:
            st.info("Add activities or load Demo Sample to see Work Status chart.")

    # Save & Compare Two Dates
    st.markdown("---")
    st.markdown("### 📅 Compare Two Reporting Dates")
    if st.button("💾 Snapshot Current Report to Session Archive", key="btn_save_snap"):
        save_current_snapshot()
        st.toast("Snapshot saved for date comparison!", icon="📅")
        st.rerun()

    archive = st.session_state.get("saved_reports", [])
    if len(archive) >= 2:
        labels = [f"{r['report_date']} — {r['report_no']} ({r['status']})" for r in archive]
        cc1, cc2 = st.columns(2)
        with cc1:
            idx_a = st.selectbox("Select Date A (Baseline)", range(len(labels)), index=0, format_func=lambda i: labels[i], key="cmp_a")
        with cc2:
            idx_b = st.selectbox("Select Date B (Compare)", range(len(labels)), index=len(labels) - 1, format_func=lambda i: labels[i], key="cmp_b")
        ra, rb = archive[idx_a], archive[idx_b]
        cmp_df = pd.DataFrame(
            [
                {"Metric": "Activities", "Date A": ra["activities"], "Date B": rb["activities"], "Change": rb["activities"] - ra["activities"]},
                {"Metric": "Manpower", "Date A": ra["manpower"], "Date B": rb["manpower"], "Change": rb["manpower"] - ra["manpower"]},
                {"Metric": "Equipment", "Date A": ra["equipment"], "Date B": rb["equipment"], "Change": rb["equipment"] - ra["equipment"]},
                {"Metric": "Delays", "Date A": ra["delays"], "Date B": rb["delays"], "Change": rb["delays"] - ra["delays"]},
                {"Metric": "Open Issues", "Date A": ra["issues"], "Date B": rb["issues"], "Change": rb["issues"] - ra["issues"]},
            ]
        )
        st.dataframe(cmp_df, width="stretch", hide_index=True)

        fig_cmp = go.Figure(
            data=[
                go.Bar(name=ra["report_date"], x=cmp_df["Metric"], y=cmp_df["Date A"], marker_color="#004E89"),
                go.Bar(name=rb["report_date"], x=cmp_df["Metric"], y=cmp_df["Date B"], marker_color="#FF6B35"),
            ]
        )
        fig_cmp.update_layout(barmode="group", title="Side-by-Side Comparison", paper_bgcolor="rgba(255,255,255,0.85)", height=320)
        st.plotly_chart(fig_cmp, width="stretch")
    else:
        st.info("Load Demo Sample or save snapshots of two reports to compare reporting dates side-by-side.")


# ==============================================================================
# 7. MAIN ENTRYPOINT: HEADER + MOBILE-FRIENDLY TOP NAV + ACTIVE PAGE
# ==============================================================================
render_hero_and_stepper()

# Compact mobile-friendly horizontal quick-jump pills (mirrors sidebar so 360px phones work easily!)
tab_cols = st.columns(6)
short_labels = ["1. Header", "2. Capture", "3. AI Draft", "4. Review", "5. DPR/PDF", "6. Stats"]
for i, (page_name, short_lbl) in enumerate(zip(NAV_ITEMS, short_labels)):
    with tab_cols[i]:
        is_cur = st.session_state["nav_page"] == page_name
        if st.button(short_lbl, type="primary" if is_cur else "secondary", width="stretch", key=f"top_nav_{i}"):
            if not is_cur:
                st.session_state["nav_page"] = page_name
                st.rerun()

page = st.session_state["nav_page"]
try:
    if page == "New Report":
        render_step1_new_report()
    elif page == "Capture":
        render_step2_capture()
    elif page == "Transcript & AI Draft":
        render_step3_transcript_and_extract()
    elif page == "Review & Validate":
        render_step4_review_validate()
    elif page == "DPR Preview & Export":
        render_step5_preview_export()
    elif page == "Dashboard":
        render_dashboard()
except Exception as top_exc:
    st.error(f"An unexpected error occurred (app did not crash): {top_exc}")
    if st.button("🔄 Reload Current View"):
        st.rerun()

# Mobile sticky bottom hint bar
st.markdown(
    '<div class="mobile-sticky-note">📱 Tap <b>5. DPR/PDF</b> anytime above to preview &amp; export your Daily Progress Report</div>',
    unsafe_allow_html=True,
)
