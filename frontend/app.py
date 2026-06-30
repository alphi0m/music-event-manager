import streamlit as st
import altair as alt
import uuid
from datetime import datetime, timezone

try:
    from frontend.api_client import (
        ApiClientError,
        add_favorite,
        get_api_base_url,
        get_event_details,
        get_health,
        get_ticket_details,
        list_events,
        list_event_genres,
        list_nearby_venues,
        list_user_favorites,
        list_user_tickets,
        list_users,
        purchase_ticket,
        remove_favorite,
        update_event_poster,
        update_event_status,
        get_user_stats,
        get_admin_sales_stats,
        list_user_notifications,
        mark_notification_read,
        delete_admin_event,
        login_user,
        register_user,
    )
except ModuleNotFoundError:
    from api_client import (
        ApiClientError,
        add_favorite,
        get_api_base_url,
        get_event_details,
        get_health,
        get_ticket_details,
        list_events,
        list_event_genres,
        list_nearby_venues,
        list_user_favorites,
        list_user_tickets,
        list_users,
        purchase_ticket,
        remove_favorite,
        update_event_poster,
        update_event_status,
        get_user_stats,
        get_admin_sales_stats,
        list_user_notifications,
        mark_notification_read,
        delete_admin_event,
        login_user,
        register_user,
    )


# ─────────────────────────────────────────────
# Constants
# ─────────────────────────────────────────────

EVENT_STATUSES = ["onsale", "offsale", "cancelled", "postponed", "rescheduled"]

MESI_ITALIANI = [
    "", "Gennaio", "Febbraio", "Marzo", "Aprile", "Maggio", "Giugno",
    "Luglio", "Agosto", "Settembre", "Ottobre", "Novembre", "Dicembre",
]

STATUS_CONFIG = {
    "onsale": {"label": "In Vendita", "icon": "🟢", "color": "#10B981", "bg": "rgba(16,185,129,0.15)"},
    "offsale": {"label": "Non in Vendita", "icon": "🟠", "color": "#F59E0B", "bg": "rgba(245,158,11,0.15)"},
    "cancelled": {"label": "Annullato", "icon": "🔴", "color": "#EF4444", "bg": "rgba(239,68,68,0.15)"},
    "postponed": {"label": "Posticipato", "icon": "🟡", "color": "#EAB308", "bg": "rgba(234,179,8,0.15)"},
    "rescheduled": {"label": "Riprogrammato", "icon": "🔵", "color": "#3B82F6", "bg": "rgba(59,130,246,0.15)"},
}

TICKET_STATUS_CONFIG = {
    "reserved": {"label": "Prenotato", "icon": "🟡", "color": "#EAB308", "bg": "rgba(234,179,8,0.15)"},
    "paid": {"label": "Pagato", "icon": "🟢", "color": "#10B981", "bg": "rgba(16,185,129,0.15)"},
    "cancelled": {"label": "Annullato", "icon": "🔴", "color": "#EF4444", "bg": "rgba(239,68,68,0.15)"},
}

NOTIF_TYPE_CONFIG = {
    "event_cancelled": {"icon": "🚫", "label": "Evento Annullato"},
    "event_postponed": {"icon": "⏳", "label": "Evento Posticipato"},
    "event_deleted": {"icon": "🗑️", "label": "Evento Eliminato"},
}

CITY_PRESETS = {
    "Milano": (9.19, 45.46),
    "Roma": (12.4964, 41.9028),
    "Napoli": (14.2681, 40.8518),
    "Torino": (7.6869, 45.0703),
    "Bologna": (11.3426, 44.4949),
    "Firenze": (11.2558, 43.7696),
}


# ─────────────────────────────────────────────
# CSS Theme Injection
# ─────────────────────────────────────────────

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

/* === Global === */
html, body, .stApp {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
}

/* Proteggi il font delle icone di Streamlit */
.material-symbols-rounded, .material-icons, [data-baseweb="icon"] {
    font-family: 'Material Symbols Rounded' !important;
}

/* === FORCE DARK THEME === */
.stApp,
[data-testid="stAppViewContainer"],
[data-testid="stAppViewBlockContainer"],
.main,
.block-container,
[data-testid="stMainBlockContainer"] {
    background-color: #0f0f13 !important;
    color: #FAFAFA !important;
}

/* Force text color on all elements */
.stApp p, .stApp span, .stApp div, .stApp label, .stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp h5, .stApp h6,
.stMarkdown, .stMarkdown p, .stMarkdown span,
[data-testid="stText"],
[data-testid="stCaption"],
[data-testid="stMarkdownContainer"],
[data-testid="stMarkdownContainer"] p {
    color: #FAFAFA !important;
}

/* Captions should be lighter */
[data-testid="stCaption"], [data-testid="stCaption"] p, .stCaption {
    color: rgba(255,255,255,0.45) !important;
}

/* Input fields dark background */
.stTextInput > div > div > input,
.stNumberInput > div > div > input,
.stSelectbox > div > div,
[data-testid="stSelectbox"] > div,
textarea {
    background-color: #1a1a28 !important;
    color: #FAFAFA !important;
    border-color: rgba(139, 92, 246, 0.2) !important;
}

/* Selectbox dropdown */
[data-baseweb="select"] > div {
    background-color: #1a1a28 !important;
    border-color: rgba(139, 92, 246, 0.2) !important;
}

[data-baseweb="popover"] {
    background-color: #1a1a28 !important;
}

[data-baseweb="menu"] {
    background-color: #1a1a28 !important;
}

[data-baseweb="menu"] li {
    background-color: #1a1a28 !important;
    color: #FAFAFA !important;
}

[data-baseweb="menu"] li:hover {
    background-color: rgba(139, 92, 246, 0.15) !important;
}

/* Containers / cards dark bg */
[data-testid="stVerticalBlockBorderWrapper"] > div {
    background-color: #16161e !important;
    border-color: rgba(139, 92, 246, 0.1) !important;
    border-radius: 14px !important;
}

/* Checkbox and date input */
[data-testid="stCheckbox"] label span {
    color: #FAFAFA !important;
}

[data-testid="stDateInput"] > div > div > input {
    background-color: #1a1a28 !important;
    color: #FAFAFA !important;
}

/* Alert/info/success/warning/error boxes */
[data-testid="stAlert"] {
    background-color: rgba(26, 26, 40, 0.6) !important;
    border-radius: 10px !important;
}

/* Dataframe */
[data-testid="stDataFrame"], .stDataFrame {
    border-radius: 10px !important;
}

/* Charts background - USE DARK THEME */
[data-testid="stArrowVegaLiteChart"],
.stArrowVegaLiteChart,
vega-lite {
    background-color: #0f0f13 !important;
    border-radius: 10px !important;
    padding: 10px !important;
}

[data-testid="stArrowVegaLiteChart"] canvas,
[data-testid="stArrowVegaLiteChart"] svg,
[data-testid="stArrowVegaLiteChart"] iframe {
    background-color: #0f0f13 !important;
}

/* Dataframe - FORCE DARK BACKGROUND */
[data-testid="stDataFrame"] {
    background-color: #0f0f13 !important;
}

[data-testid="stDataFrame"] > div {
    background-color: #0f0f13 !important;
}

/* Dataframe table wrapper */
[data-testid="stDataFrame"] > div > div {
    background-color: #16161e !important;
    border: 1px solid rgba(139, 92, 246, 0.1) !important;
    border-radius: 10px !important;
}

/* Dataframe table content */
[data-testid="stDataFrame"] table,
[data-testid="stDataFrame"] tbody,
[data-testid="stDataFrame"] thead {
    background-color: #0f0f13 !important;
}

[data-testid="stDataFrame"] th {
    background-color: #1a1a28 !important;
    color: #FAFAFA !important;
}

[data-testid="stDataFrame"] td {
    background-color: #0f0f13 !important;
    color: #FAFAFA !important;
}

/* Dataframe tooltip styling */
.stDataFrame .tooltip-inner,
[data-testid="stDataFrame"] .tooltip-inner,
.tooltip {
    background-color: #1a1a28 !important;
    color: #FAFAFA !important;
    border: 1px solid rgba(139, 92, 246, 0.2) !important;
    border-radius: 6px !important;
    padding: 8px 12px !important;
}

/* Map container */
[data-testid="stDeckGlJsonChart"] iframe {
    border-radius: 14px !important;
}

/* === Hide default elements === */
footer { visibility: hidden; }
header[data-testid="stHeader"] {
    background: rgba(15, 15, 19, 0.85) !important;
    backdrop-filter: blur(12px);
}

/* === Sidebar === */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #141420 0%, #0d0d15 100%) !important;
    border-right: 1px solid rgba(139, 92, 246, 0.12) !important;
}

section[data-testid="stSidebar"] .stRadio > div {
    gap: 2px !important;
}

section[data-testid="stSidebar"] .stRadio > div > label {
    padding: 10px 16px !important;
    border-radius: 10px !important;
    transition: all 0.25s ease !important;
    font-weight: 500 !important;
}

section[data-testid="stSidebar"] .stRadio > div > label:hover {
    background: rgba(139, 92, 246, 0.08) !important;
}

/* === Hide ONLY sidebar collapse button === */
button[aria-label*="collapse"],
button[aria-label*="menu sidebar"],
button[aria-label*="Close sidebar"],
/* Target the collapse button by its position - first button in sidebar */
section[data-testid="stSidebar"] > div > div:first-child button:first-of-type {
    display: none !important;
}

/* Hide ONLY the top collapse/expand arrow icon, not expander arrows */
[data-testid="stSidebarCollapseButton"] {
    display: none !important;
}

/* === Buttons === FORCE ALL STATES === */
button,
[data-testid="stButton"] button,
[role="button"],
button:not([aria-label*="collapse"]) {
    color: #FAFAFA !important;
    background: linear-gradient(135deg, #8B5CF6 0%, #A855F7 50%, #EC4899 100%) !important;
    border: none !important;
}

button:hover,
[data-testid="stButton"] button:hover,
[role="button"]:hover {
    color: #FAFAFA !important;
    background: linear-gradient(135deg, #9D6DFF 0%, #B566FF 50%, #FF5BA8 100%) !important;
}

button:active,
[data-testid="stButton"] button:active,
[role="button"]:active {
    color: #FAFAFA !important;
}

/* Secondary/danger button override via key naming - handled in HTML */

/* === Containers / Cards === */
div[data-testid="stExpander"] {
    border: 1px solid rgba(139, 92, 246, 0.1) !important;
    border-radius: 14px !important;
    background: rgba(20, 20, 32, 0.6) !important;
}

/* === Metrics === */
[data-testid="stMetricValue"] {
    font-size: 1.6rem !important;
    font-weight: 700 !important;
    letter-spacing: -0.5px !important;
}

[data-testid="stMetricLabel"] {
    color: rgba(255, 255, 255, 0.45) !important;
    font-size: 0.78rem !important;
    text-transform: uppercase !important;
    letter-spacing: 0.8px !important;
    font-weight: 500 !important;
}

/* === Tabs === */
.stTabs [data-baseweb="tab-list"] {
    gap: 4px !important;
    background-color: transparent !important;
    border-bottom: 1px solid rgba(139, 92, 246, 0.1) !important;
}

.stTabs [data-baseweb="tab"] {
    border-radius: 10px 10px 0 0 !important;
    padding: 10px 24px !important;
    font-weight: 500 !important;
    transition: all 0.2s ease !important;
}

.stTabs [data-baseweb="tab"]:hover {
    background: rgba(139, 92, 246, 0.06) !important;
}

.stTabs [data-baseweb="tab-highlight"] {
    background-color: #8B5CF6 !important;
}

/* === Forms === */
[data-testid="stForm"] {
    border: 1px solid rgba(139, 92, 246, 0.1) !important;
    border-radius: 16px !important;
    padding: 1.5rem !important;
    background: rgba(20, 20, 32, 0.4) !important;
}

/* === Scrollbar === */
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: rgba(139, 92, 246, 0.25); border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: rgba(139, 92, 246, 0.45); }

/* === Dividers === */
hr { border-color: rgba(139, 92, 246, 0.08) !important; }

/* === Custom CSS classes === */
.hero-title {
    font-size: 2rem;
    font-weight: 800;
    background: linear-gradient(135deg, #C4B5FD, #8B5CF6, #EC4899);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin-bottom: 4px;
    line-height: 1.3;
}

.hero-subtitle {
    font-size: 1rem;
    color: rgba(255, 255, 255, 0.5);
    font-weight: 400;
    margin-bottom: 24px;
}

.status-pill {
    display: inline-block;
    padding: 4px 14px;
    border-radius: 20px;
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.6px;
    text-transform: uppercase;
    line-height: 1.6;
}

.kpi-card {
    background: linear-gradient(145deg, #1e1e30 0%, #181828 100%);
    border: 1px solid rgba(139, 92, 246, 0.12);
    border-radius: 16px;
    padding: 28px 24px;
    text-align: center;
    transition: all 0.3s ease;
}

.kpi-card:hover {
    border-color: rgba(139, 92, 246, 0.3);
    box-shadow: 0 8px 30px rgba(139, 92, 246, 0.08);
}

.kpi-value {
    font-size: 2.2rem;
    font-weight: 800;
    background: linear-gradient(135deg, #8B5CF6, #EC4899);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    line-height: 1.2;
}

.kpi-label {
    font-size: 0.8rem;
    color: rgba(255, 255, 255, 0.4);
    text-transform: uppercase;
    letter-spacing: 1.2px;
    margin-top: 8px;
    font-weight: 600;
}

.kpi-icon {
    font-size: 1.6rem;
    margin-bottom: 8px;
    opacity: 0.9;
}

.empty-state {
    text-align: center;
    padding: 64px 24px;
}

.empty-state .empty-emoji {
    font-size: 4rem;
    margin-bottom: 16px;
    display: block;
}

.empty-state .empty-title {
    font-size: 1.15rem;
    color: rgba(255, 255, 255, 0.55);
    font-weight: 600;
    margin-bottom: 8px;
}

.empty-state .empty-sub {
    font-size: 0.9rem;
    color: rgba(255, 255, 255, 0.3);
}

.event-card-title {
    font-size: 1.2rem;
    font-weight: 700;
    color: #FAFAFA;
    margin-bottom: 2px;
    line-height: 1.35;
}

.event-card-artists {
    font-size: 0.85rem;
    color: rgba(255, 255, 255, 0.45);
    font-weight: 400;
    margin-bottom: 12px;
}

.event-card-info {
    font-size: 0.85rem;
    color: rgba(255, 255, 255, 0.6);
    margin-bottom: 4px;
}

.event-card-info .info-icon {
    margin-right: 6px;
    opacity: 0.7;
}

.ticket-badge {
    display: inline-block;
    padding: 3px 10px;
    border-radius: 8px;
    font-size: 0.78rem;
    font-weight: 600;
    background: rgba(139, 92, 246, 0.15);
    color: #A78BFA;
    border: 1px solid rgba(139, 92, 246, 0.2);
}

.user-avatar {
    width: 44px;
    height: 44px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 700;
    font-size: 1.1rem;
    color: white;
    flex-shrink: 0;
}

.user-card {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 12px 0;
}

.user-card-name {
    font-weight: 600;
    font-size: 0.95rem;
    color: #FAFAFA;
}

.user-card-role {
    font-size: 0.72rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.8px;
    padding: 2px 10px;
    border-radius: 12px;
    display: inline-block;
    margin-top: 2px;
}

.role-admin {
    background: rgba(139, 92, 246, 0.2);
    color: #A78BFA;
}

.role-user {
    background: rgba(236, 72, 153, 0.15);
    color: #F472B6;
}

.section-label {
    font-size: 0.72rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 1.5px;
    color: rgba(255, 255, 255, 0.3);
    margin-bottom: 8px;
    margin-top: 16px;
}

.notif-card {
    padding: 16px 20px;
    border-radius: 12px;
    background: rgba(20, 20, 32, 0.5);
    margin-bottom: 8px;
    transition: all 0.2s ease;
}

.notif-unread {
    border-left: 3px solid #10B981;
    background: rgba(16, 185, 129, 0.04);
}

.notif-read {
    border-left: 3px solid #374151;
    opacity: 0.7;
}

.venue-distance-badge {
    display: inline-block;
    padding: 4px 12px;
    border-radius: 20px;
    font-size: 0.78rem;
    font-weight: 600;
    background: rgba(59, 130, 246, 0.15);
    color: #60A5FA;
    border: 1px solid rgba(59, 130, 246, 0.2);
}

.city-preset-btn {
    display: inline-block;
    padding: 6px 16px;
    border-radius: 20px;
    font-size: 0.82rem;
    font-weight: 500;
    background: rgba(139, 92, 246, 0.1);
    color: #A78BFA;
    border: 1px solid rgba(139, 92, 246, 0.15);
    cursor: pointer;
    transition: all 0.2s ease;
}

/* Tooltip styling for charts */
.vega-tooltip {
    background-color: #1a1a28 !important;
    color: #FAFAFA !important;
    border: 1px solid rgba(139, 92, 246, 0.2) !important;
    border-radius: 8px !important;
    padding: 8px 12px !important;
    font-size: 0.85rem !important;
}

.vega-tooltip-key {
    color: rgba(255, 255, 255, 0.7) !important;
}

.vega-tooltip-value {
    color: #FAFAFA !important;
}

.danger-zone {
    border: 1px solid rgba(239, 68, 68, 0.2) !important;
    border-radius: 12px;
    padding: 16px;
    background: rgba(239, 68, 68, 0.04);
}

/* Top Header Styling */
.header-title-text {
    font-size: 1.8rem;
    font-weight: 800;
    background: linear-gradient(135deg, #FAFAFA 0%, #A1A1AA 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 2px;
}

/* === Dashboard Section Titles === */
.dash-section-title {
    font-size: 1.05rem;
    font-weight: 700;
    color: #FAFAFA;
    margin-bottom: 12px;
    display: flex;
    align-items: center;
    gap: 8px;
}

.dash-chart-wrapper {
    background: rgba(20, 20, 32, 0.5);
    border: 1px solid rgba(139, 92, 246, 0.1);
    border-radius: 14px;
    padding: 20px 16px 12px 16px;
}

/* === Remove from cart button === */
.remove-cart-btn {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 8px 18px;
    border-radius: 10px;
    font-size: 0.85rem;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.25s ease;
}

/* === Payment Sandbox === */
.payment-sandbox {
    background: linear-gradient(145deg, #1a1a2e 0%, #16162a 100%);
    border: 1px solid rgba(139, 92, 246, 0.2);
    border-radius: 16px;
    padding: 28px 24px;
}

.payment-sandbox-header {
    font-size: 1.15rem;
    font-weight: 700;
    color: #FAFAFA;
    margin-bottom: 4px;
}

.payment-sandbox-sub {
    font-size: 0.8rem;
    color: rgba(255,255,255,0.4);
    text-transform: uppercase;
    letter-spacing: 1px;
    margin-bottom: 20px;
}

.payment-card-visual {
    background: linear-gradient(135deg, #8B5CF6 0%, #6D28D9 50%, #4C1D95 100%);
    border-radius: 14px;
    padding: 24px 20px;
    color: white;
    margin-bottom: 20px;
    box-shadow: 0 8px 24px rgba(139, 92, 246, 0.25);
    position: relative;
    overflow: hidden;
}

.payment-card-visual::after {
    content: '';
    position: absolute;
    top: -30px;
    right: -30px;
    width: 100px;
    height: 100px;
    border-radius: 50%;
    background: rgba(255,255,255,0.08);
}

.card-number {
    font-size: 1.3rem;
    font-weight: 600;
    letter-spacing: 3px;
    margin: 16px 0 20px 0;
    font-family: 'Courier New', monospace;
}

.card-details-row {
    display: flex;
    justify-content: space-between;
    font-size: 0.8rem;
    opacity: 0.85;
}

.card-label {
    font-size: 0.65rem;
    text-transform: uppercase;
    letter-spacing: 1px;
    opacity: 0.6;
}
</style>
"""


# ─────────────────────────────────────────────
# Page Configuration
# ─────────────────────────────────────────────

def configure_page() -> None:
    st.set_page_config(
        page_title="MusicEvent Manager",
        page_icon="🎵",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


# ─────────────────────────────────────────────
# Formatting Helpers
# ─────────────────────────────────────────────

def format_date_human(date_str: str | None) -> str:
    """Format an ISO date string to a human-readable Italian format."""
    if not date_str or not isinstance(date_str, str):
        return "—"
    try:
        date_str_clean = str(date_str).replace("Z", "+00:00")
        if "T" in date_str_clean:
            dt = datetime.fromisoformat(date_str_clean)
            return f"{dt.day} {MESI_ITALIANI[dt.month]} {dt.year} — {dt.strftime('%H:%M')}"
        else:
            dt = datetime.fromisoformat(date_str_clean)
            return f"{dt.day} {MESI_ITALIANI[dt.month]} {dt.year}"
    except (ValueError, IndexError):
        return str(date_str)


def format_relative_time(date_str: str | None) -> str:
    """Format a date to relative time (e.g., '2 ore fa')."""
    if not date_str:
        return "—"
    try:
        date_str_clean = str(date_str).replace("Z", "+00:00")
        dt = datetime.fromisoformat(date_str_clean)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        now = datetime.now(timezone.utc)
        diff = now - dt

        seconds = diff.total_seconds()
        if seconds < 0:
            return format_date_human(date_str)
        elif seconds < 60:
            return "Adesso"
        elif seconds < 3600:
            minutes = int(seconds / 60)
            return f"{minutes} min fa"
        elif seconds < 86400:
            hours = int(seconds / 3600)
            return f"{hours} {'ora' if hours == 1 else 'ore'} fa"
        elif diff.days < 7:
            return f"{diff.days} {'giorno' if diff.days == 1 else 'giorni'} fa"
        else:
            return format_date_human(date_str)
    except (ValueError, TypeError):
        return str(date_str)


def format_distance(meters: int | float | None) -> str:
    """Format distance in meters to a human-readable string."""
    if meters is None:
        return "—"
    meters_f = float(meters)
    if meters_f >= 1000:
        return f"{meters_f / 1000:.1f} km"
    return f"{int(meters_f)} m"


def status_pill_html(status: str) -> str:
    """Return HTML for a colored status pill."""
    config = STATUS_CONFIG.get(status.lower(), {"label": status, "icon": "⚪", "color": "#6B7280", "bg": "rgba(107,114,128,0.15)"})
    return (
        f'<span class="status-pill" style="background:{config["bg"]}; '
        f'color:{config["color"]}; border:1px solid {config["color"]}22;">'
        f'{config["icon"]} {config["label"]}</span>'
    )


def ticket_status_pill_html(status: str) -> str:
    """Return HTML for a colored ticket status pill."""
    config = TICKET_STATUS_CONFIG.get(status.lower(), {"label": status, "icon": "⚪", "color": "#6B7280", "bg": "rgba(107,114,128,0.15)"})
    return (
        f'<span class="status-pill" style="background:{config["bg"]}; '
        f'color:{config["color"]}; border:1px solid {config["color"]}22;">'
        f'{config["icon"]} {config["label"]}</span>'
    )


def generate_ticket_id() -> str:
    """Generate a unique ticket ID."""
    return f"ticket_{uuid.uuid4().hex[:12]}"


def render_empty_state(emoji: str, title: str, subtitle: str = "") -> None:
    """Render a centered empty state with emoji and message."""
    st.markdown(
        f"""<div class="empty-state">
            <span class="empty-emoji">{emoji}</span>
            <div class="empty-title">{title}</div>
            <div class="empty-sub">{subtitle}</div>
        </div>""",
        unsafe_allow_html=True,
    )


def render_section_label(text: str) -> None:
    """Render a small uppercase section label."""
    st.markdown(f'<div class="section-label">{text}</div>', unsafe_allow_html=True)


def render_hero(title: str, subtitle: str = "") -> None:
    """Render a gradient hero title."""
    html = f'<div class="hero-title">{title}</div>'
    if subtitle:
        html += f'<div class="hero-subtitle">{subtitle}</div>'
    st.markdown(html, unsafe_allow_html=True)


def render_top_header(title: str) -> None:
    """Render a modern top navigation bar on every page with Favorites, Cart and Notification buttons."""
    active_uid = get_active_user_id()
    unread_count = 0
    try:
        notif_res = list_user_notifications(active_uid)
        unread_count = notif_res.get("unread_count", 0)
    except Exception:
        pass

    checkout_event_id = st.session_state.get("ticket_event_id")
    cart_badge = " (1)" if checkout_event_id else ""
    fav_count = len(get_active_user_favorites())
    fav_badge = f" ({fav_count})" if fav_count > 0 else ""

    col_t, col_fav, col_cart, col_notif = st.columns([5, 2, 2, 2])

    with col_t:
        st.markdown(f'<div class="header-title-text">{title}</div>', unsafe_allow_html=True)

    with col_fav:
        if st.button(f"❤️ Preferiti{fav_badge}", key="top-header-fav-btn", use_container_width=True):
            st.session_state["_nav_to"] = "favorites"
            st.rerun()

    with col_cart:
        if st.button(f"🛒 Carrello{cart_badge}", key="top-header-cart-btn", use_container_width=True):
            st.session_state["_nav_to"] = "tickets"
            st.rerun()

    with col_notif:
        notif_label = f"🔔 Notifiche ({unread_count})" if unread_count > 0 else "🔔 Notifiche"
        if st.button(notif_label, key="top-header-notif-btn", use_container_width=True):
            st.session_state["_nav_to"] = "notifications"
            st.rerun()

    st.markdown("<hr style='margin: 8px 0 20px 0; opacity: 0.12;'>", unsafe_allow_html=True)


def render_kpi_card(icon: str, value: str, label: str) -> None:
    """Render a KPI card with icon, value and label."""
    st.markdown(
        f"""<div class="kpi-card">
            <div class="kpi-icon">{icon}</div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-label">{label}</div>
        </div>""",
        unsafe_allow_html=True,
    )


def render_altair_bar_chart(df, x_col: str, y_col: str, title_x: str, title_y: str, color_hex: str = "#8B5CF6", tooltip_titles: dict | None = None) -> None:
    """Render a beautiful, theme-matching bar chart using Altair."""
    import altair as alt
    
    # Make copy and ensure Y column is integer (no decimals for ticket counts)
    df = df.copy()
    if y_col in df.columns and df[y_col].dtype in ['float64', 'int64']:
        df[y_col] = df[y_col].astype(int)
    
    # Simple clean tooltip, fixato il tickMinStep
    chart = alt.Chart(df).mark_bar(
        color=color_hex,
        cornerRadiusTopLeft=6,
        cornerRadiusTopRight=6
    ).encode(
        x=alt.X(f"{x_col}:N", sort=alt.EncodingSortField(field=y_col, order="descending"), title=title_x, axis=alt.Axis(labelAngle=-45, labelOverlap="parity", labelLimit=120, labelColor="#a1a1aa", titleColor="#ffffff")),
        y=alt.Y(f"{y_col}:Q", title=title_y, axis=alt.Axis(labelColor="#a1a1aa", titleColor="#ffffff", gridColor="rgba(255, 255, 255, 0.08)", format="d", tickMinStep=1)),
        tooltip=[alt.Tooltip(x_col, title=title_x), alt.Tooltip(y_col, title=title_y, type="quantitative")]
    ).properties(
        height=320,
        width="container"
    ).configure_view(
        strokeWidth=0
    ).configure_mark(
        opacity=0.9
    )
    
    st.altair_chart(chart, use_container_width=True)


# ─────────────────────────────────────────────
# Data Extraction Helpers
# ─────────────────────────────────────────────

def get_nested_value(data: dict, path: list[str], default: str = "—") -> str:
    value = data
    for key in path:
        if not isinstance(value, dict) or key not in value:
            return default
        value = value[key]
    return str(value) if value not in (None, "") else default


def get_event_title(event: dict) -> str:
    return str(event.get("title") or event.get("name") or "Evento senza titolo")


def get_event_artists(event: dict) -> str:
    artists = event.get("artists")
    if not isinstance(artists, list) or not artists:
        return ""
    names = [str(a.get("name")) for a in artists if isinstance(a, dict) and a.get("name")]
    return ", ".join(names) if names else ""


def get_event_status(event: dict) -> str:
    return str(event.get("status") or "sconosciuto")


def get_event_poster_url(event: dict) -> str | None:
    """Return the poster URL for the event."""
    poster_url = event.get("poster_url")
    if poster_url and isinstance(poster_url, str):
        if poster_url.lower().startswith(("http://", "https://")):
            return poster_url
    images = event.get("images")
    if not isinstance(images, list) or not images:
        return None
    valid_images = [img for img in images if isinstance(img, dict) and img.get("url")]
    if not valid_images:
        return None
    valid_images.sort(key=lambda x: int(x.get("width", 0)), reverse=True)
    for img in valid_images:
        if img.get("ratio") == "16_9":
            return str(img["url"])
    return str(valid_images[0]["url"])


def get_event_city(event: dict) -> str:
    return get_nested_value(event, ["venue", "address", "city"])


def get_event_venue(event: dict) -> str:
    return get_nested_value(event, ["venue", "name"])


def get_event_address(event: dict) -> str:
    address = event.get("venue", {}).get("address", {})
    if not isinstance(address, dict):
        return "—"
    parts = [
        address.get("street") or address.get("line1"),
        address.get("postal_code"),
        address.get("city"),
        address.get("country"),
    ]
    clean_parts = [str(p) for p in parts if p]
    return ", ".join(clean_parts) if clean_parts else "—"


def format_address(address: dict) -> str:
    if not isinstance(address, dict):
        return "—"
    parts = [
        address.get("line1") or address.get("street"),
        address.get("postal_code"),
        address.get("city"),
        address.get("country"),
    ]
    clean_parts = [str(p) for p in parts if p]
    return ", ".join(clean_parts) if clean_parts else "—"


def get_coordinates(document: dict) -> tuple[float | None, float | None]:
    coordinates = document.get("location", {}).get("coordinates")
    if not isinstance(coordinates, list) or len(coordinates) < 2:
        return None, None
    longitude, latitude = coordinates[0], coordinates[1]
    if not isinstance(longitude, (int, float)) or not isinstance(latitude, (int, float)):
        return None, None
    return float(longitude), float(latitude)


def format_price(price: dict) -> str:
    if not isinstance(price, dict):
        return "—"
    amount = price.get("amount")
    currency = price.get("currency", "EUR")
    if amount is None:
        return "—"
    return f"€ {amount:.2f}" if currency == "EUR" else f"{amount} {currency}"


def format_seat(seat_info: dict) -> str:
    if not isinstance(seat_info, dict):
        return "—"
    parts = []
    if seat_info.get("section"):
        parts.append(f"Sez. {seat_info['section']}")
    if seat_info.get("row"):
        parts.append(f"Fila {seat_info['row']}")
    if seat_info.get("seat"):
        parts.append(f"Posto {seat_info['seat']}")
    return " · ".join(parts) if parts else "—"


def get_available_tickets(event: dict) -> int | None:
    tickets = event.get("available_tickets")
    return tickets if isinstance(tickets, int) else None


def is_event_buyable(event: dict) -> bool:
    available_tickets = get_available_tickets(event)
    return get_event_status(event).lower() == "onsale" and (available_tickets is None or available_tickets > 0)


# ─────────────────────────────────────────────
# Session Helpers
# ─────────────────────────────────────────────

def get_active_user_id() -> str:
    return str(st.session_state.get("active_user_id", "user_demo_001"))


def get_active_user_role() -> str:
    return str(st.session_state.get("active_user_role", "user"))


def get_active_user_favorites() -> list[str]:
    favorites = st.session_state.get("active_user_favorites", [])
    return favorites if isinstance(favorites, list) else []


def refresh_active_user_favorites() -> None:
    """Reload favorites list from backend for the active user."""
    user_id = get_active_user_id()
    try:
        favorites = list_user_favorites(user_id, limit=50)
        st.session_state["active_user_favorites"] = [
            str(fav.get("_id", "")) for fav in favorites if fav.get("_id")
        ]
    except ApiClientError:
        st.session_state["active_user_favorites"] = []


# ─────────────────────────────────────────────
# Sidebar
# ─────────────────────────────────────────────

def on_sidebar_change() -> None:
    role = st.session_state.get("active_user_role", "user")
    sidebar_pages = {
        "🏠  Dashboard": "dashboard",
        "🎶  Eventi": "events",
        "📍  Luoghi vicini": "venues",
    }
    if role == "admin":
        sidebar_pages["⚙️  Admin"] = "admin"

    selected_key = st.session_state.get("sidebar_radio")
    if selected_key in sidebar_pages:
        page_val = sidebar_pages[selected_key]
        st.session_state["active_page"] = page_val
        st.session_state.pop("_nav_to", None)
        if page_val == "events":
            st.session_state.pop("selected_event_id", None)


def render_sidebar() -> str:
    role = st.session_state.get("active_user_role", "user")

    sidebar_pages = {
        "🏠  Dashboard": "dashboard",
        "🎶  Eventi": "events",
        "📍  Luoghi vicini": "venues",
    }
    if role == "admin":
        sidebar_pages["⚙️  Admin"] = "admin"

    sidebar_values = list(sidebar_pages.values())
    sidebar_keys = list(sidebar_pages.keys())
    
    current_active = st.session_state.get("active_page", "dashboard")
    
    if current_active in sidebar_values:
        default_index = sidebar_values.index(current_active)
    else:
        default_index = 0

    with st.sidebar:
        # App branding
        st.markdown(
            '<div class="hero-title" style="font-size:1.4rem; margin-bottom:4px;">🎵 MusicEvent</div>'
            '<div style="font-size:0.75rem; color:rgba(255,255,255,0.3); letter-spacing:2px; '
            'text-transform:uppercase; font-weight:600; margin-bottom:20px;">Manager</div>',
            unsafe_allow_html=True,
        )

        # User profile card
        render_section_label("Profilo utente")

        username = st.session_state.get("active_username", "User")
        user_role = st.session_state.get("active_user_role", "user")
        initial = username[0].upper() if username else "?"
        avatar_bg = "linear-gradient(135deg, #8B5CF6, #6366F1)" if user_role == "admin" else "linear-gradient(135deg, #EC4899, #F472B6)"
        role_class = "role-admin" if user_role == "admin" else "role-user"
        role_label = "🔑 Admin" if user_role == "admin" else "👤 Utente"

        st.markdown(
            f"""<div class="user-card">
                <div class="user-avatar" style="background:{avatar_bg};">{initial}</div>
                <div>
                    <div class="user-card-name">{username}</div>
                    <span class="user-card-role {role_class}">{role_label}</span>
                </div>
            </div>""",
            unsafe_allow_html=True,
        )

        st.markdown("<div style='margin:16px 0;'></div>", unsafe_allow_html=True)

        # Navigation
        render_section_label("Navigazione")
        selected_page = st.radio(
            "Navigazione",
            sidebar_keys,
            index=default_index,
            label_visibility="collapsed",
            key="sidebar_radio",
            on_change=on_sidebar_change
        )

        # Logout button
        st.markdown("<div style='margin-top:40px;'></div>", unsafe_allow_html=True)
        if st.button("🚪 Esci", key="logout-btn", use_container_width=True):
            st.session_state["logged_in"] = False
            st.session_state["active_user_id"] = None
            st.session_state["active_username"] = None
            st.session_state["active_user_role"] = None
            st.session_state["active_user_favorites"] = []
            st.session_state["active_page"] = "dashboard"
            st.rerun()

    return sidebar_pages[selected_page]


# ─────────────────────────────────────────────
# Dashboard
# ─────────────────────────────────────────────

def render_dashboard() -> None:
    user_id = st.session_state.get("active_user_id", "user_demo_001")
    user_role = st.session_state.get("active_user_role", "admin")
    username = st.session_state.get("active_username", "alfio")

    render_top_header(f"Benvenuto, {username} 👋")
    st.markdown(
        f"<div style='font-size: 1.1rem; opacity: 0.8; margin-top: -15px; margin-bottom: 20px;'>"
        f"{'Pannello di controllo amministratore' if user_role == 'admin' else 'Il tuo spazio musicale personale'}</div>",
        unsafe_allow_html=True
    )

    if user_role == "admin":
        _render_admin_dashboard(user_id)
    else:
        _render_user_dashboard(user_id)

def _render_admin_dashboard(user_id: str) -> None:
    try:
        with st.spinner("Caricamento statistiche vendite..."):
            stats = get_admin_sales_stats(user_id)
    except ApiClientError as error:
        st.error(f"Errore nel caricamento delle statistiche: {error}")
        return

    events_data = stats.get("events", [])
    venues_data = stats.get("venues", [])
    artists_data = stats.get("artists", [])
    status_dist = stats.get("status_distribution", [])
    top_genres = stats.get("top_genres", [])
    avg_price = stats.get("avg_ticket_price", 0.0)
    daily_sales = stats.get("daily_sales", [])

    total_tickets = sum(item.get("tickets_sold", 0) for item in events_data)
    total_revenue = sum(item.get("revenue", 0.0) for item in events_data)
    total_venues = len(venues_data)
    total_artists = len(artists_data)

    # KPI Cards — 6 columns (2 rows of 3)
    col1, col2, col3 = st.columns(3)
    with col1:
        render_kpi_card("💰", f"€ {total_revenue:,.0f}", "Fatturato Totale")
    with col2:
        render_kpi_card("🎫", f"{total_tickets}", "Biglietti Venduti")
    with col3:
        render_kpi_card("💳", f"€ {avg_price:,.0f}", "Prezzo Medio Biglietto")

    st.markdown("<div style='margin:12px 0;'></div>", unsafe_allow_html=True)

    col4, col5, col6 = st.columns(3)
    with col4:
        render_kpi_card("🎪", f"{len(events_data)}", "Eventi con Vendite")
    with col5:
        render_kpi_card("📍", f"{total_venues}", "Luoghi Attivi")
    with col6:
        render_kpi_card("🎤", f"{total_artists}", "Artisti con Vendite")

    st.markdown("<div style='margin:24px 0;'></div>", unsafe_allow_html=True)

    # Overview row: Status Distribution + Top Genres
    import altair as alt
    import pandas as pd

    col_status, col_genres = st.columns(2)

    with col_status:
        st.markdown('<div class="dash-section-title">📊 Distribuzione Stato Eventi</div>', unsafe_allow_html=True)
        st.markdown('<div class="dash-chart-wrapper">', unsafe_allow_html=True)
        if status_dist:
            df_status = pd.DataFrame(status_dist)
            df_status["Stato"] = df_status["status"].map(
                lambda s: f"{STATUS_CONFIG.get(s, {}).get('icon', '⚪')} {STATUS_CONFIG.get(s, {}).get('label', s)}"
            )
            df_status["Conteggio"] = df_status["count"]
            
            # Explicit domain and range mapping to bind legend colors to pie chart slices
            pairs = []
            for s in df_status["status"]:
                cfg = STATUS_CONFIG.get(s, {})
                label = f"{cfg.get('icon', '⚪')} {cfg.get('label', s)}"
                color = cfg.get("color", "#6B7280")
                pairs.append((label, color))
            
            # Sort alphabetically by label so Altair's automatic sorting aligns perfectly
            pairs.sort(key=lambda x: x[0])
            domain = [p[0] for p in pairs]
            range_colors = [p[1] for p in pairs]

            donut = alt.Chart(df_status).mark_arc(innerRadius=50, outerRadius=100, cornerRadius=4).encode(
                theta=alt.Theta("Conteggio:Q"),
                color=alt.Color("Stato:N", scale=alt.Scale(domain=domain, range=range_colors), legend=alt.Legend(orient="bottom", columns=2, labelColor="#a1a1aa", titleColor="#ffffff")),
                tooltip=[alt.Tooltip("Stato:N", title="Stato"), alt.Tooltip("Conteggio:Q", title="Eventi")],
            ).properties(height=280, width="container").configure_view(strokeWidth=0)
            st.altair_chart(donut, use_container_width=True)
        else:
            render_empty_state("📊", "Nessun dato sullo stato")
        st.markdown('</div>', unsafe_allow_html=True)

    with col_genres:
        st.markdown('<div class="dash-section-title">🎵 Top Generi per Vendite</div>', unsafe_allow_html=True)
        st.markdown('<div class="dash-chart-wrapper">', unsafe_allow_html=True)
        if top_genres:
            df_genres = pd.DataFrame(top_genres)
            df_genres = df_genres.rename(columns={"genre": "Genere", "tickets_sold": "Biglietti Venduti", "revenue": "Fatturato"})
            chart = alt.Chart(df_genres).mark_bar(
                color="#EC4899", cornerRadiusEnd=6
            ).encode(
                y=alt.Y("Genere:N", sort=alt.EncodingSortField(field="Biglietti Venduti", order="descending"), title="", axis=alt.Axis(labelColor="#a1a1aa", labelLimit=120)),
                x=alt.X("Biglietti Venduti:Q", title="Biglietti", axis=alt.Axis(labelColor="#a1a1aa", titleColor="#ffffff", format="d", tickMinStep=1)),
                tooltip=[alt.Tooltip("Genere:N"), alt.Tooltip("Biglietti Venduti:Q"), alt.Tooltip("Fatturato:Q", title="Fatturato (€)", format=",.0f")],
            ).properties(height=280, width="container").configure_view(strokeWidth=0)
            st.altair_chart(chart, use_container_width=True)
        else:
            render_empty_state("🎵", "Nessun dato sui generi")
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("<div style='margin:24px 0;'></div>", unsafe_allow_html=True)

    # Daily Sales Trend Chart
    if daily_sales:
        st.markdown('<div class="dash-section-title" style="margin-top: 8px;">📈 Andamento Vendite Giornaliero</div>', unsafe_allow_html=True)
        st.markdown('<div class="dash-chart-wrapper">', unsafe_allow_html=True)
        import pandas as pd
        df_daily = pd.DataFrame(daily_sales)
        df_daily = df_daily.rename(columns={"date": "Giorno", "tickets_sold": "Biglietti Venduti", "revenue": "Fatturato (€)"})
        # Sort by date
        df_daily = df_daily.sort_values("Giorno")
        
        line = alt.Chart(df_daily).mark_line(
            color='#8B5CF6',
            strokeWidth=3,
            interpolate='monotone'
        ).encode(
            x=alt.X('Giorno:N', sort=None, title='Giorno', axis=alt.Axis(labelColor='#a1a1aa', titleColor='#ffffff', labelAngle=-45)),
            y=alt.Y('Fatturato (€):Q', title='Fatturato (€)', axis=alt.Axis(labelColor='#a1a1aa', titleColor='#ffffff', format=',.0f')),
            tooltip=[alt.Tooltip('Giorno:N'), alt.Tooltip('Biglietti Venduti:Q'), alt.Tooltip('Fatturato (€):Q', format=',.0f')]
        )
        
        points = alt.Chart(df_daily).mark_point(
            color='#EC4899',
            size=60,
            filled=True
        ).encode(
            x=alt.X('Giorno:N'),
            y=alt.Y('Fatturato (€):Q'),
            tooltip=[alt.Tooltip('Giorno:N'), alt.Tooltip('Biglietti Venduti:Q'), alt.Tooltip('Fatturato (€):Q', format=',.0f')]
        )
        
        daily_chart = (line + points).properties(height=280, width='container').configure_view(strokeWidth=0)
        st.altair_chart(daily_chart, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
        st.markdown("<div style='margin:24px 0;'></div>", unsafe_allow_html=True)

    st.markdown('<div class="dash-section-title" style="margin-top: 8px;">📋 Dettaglio Vendite</div>', unsafe_allow_html=True)
    tab_events, tab_venues, tab_artists = st.tabs([
        "📅 Vendite per Evento",
        "📍 Vendite per Luogo",
        "🎸 Vendite per Artista",
    ])

    with tab_events:
        if events_data:
            import pandas as pd
            df_events = pd.DataFrame(events_data)
            df_events = df_events.rename(columns={
                "title": "Titolo Evento",
                "tickets_sold": "Ticket Venduti",
                "revenue": "Fatturato (€)"
            })
            
            # calculate metrics
            df_events["Capacità Totale"] = df_events["total_tickets"].fillna(100).replace(0, 100).astype(int)
            df_events["Saturazione Evento (%)"] = (df_events["Ticket Venduti"] / df_events["Capacità Totale"] * 100).round(1)
            
            # Filter chart to active sales to avoid overcrowding
            df_events_chart = df_events[df_events["Ticket Venduti"] > 0]
            if df_events_chart.empty:
                df_events_chart = df_events.head(10)
            else:
                df_events_chart = df_events_chart.head(15)

            st.markdown('<div class="dash-section-title">📈 Biglietti Venduti per Evento (Top con vendite)</div>', unsafe_allow_html=True)
            st.markdown('<div class="dash-chart-wrapper">', unsafe_allow_html=True)
            render_altair_bar_chart(df_events_chart, "Titolo Evento", "Ticket Venduti", "Evento", "Biglietti Venduti", "#8B5CF6")
            st.markdown('</div>', unsafe_allow_html=True)
            
            st.markdown("<div style='margin:20px 0;'></div>", unsafe_allow_html=True)
            st.markdown('<div class="dash-section-title">📋 Riepilogo Dati Eventi (Tutti)</div>', unsafe_allow_html=True)
            
            st.dataframe(
                df_events[["Titolo Evento", "Ticket Venduti", "Capacità Totale", "Saturazione Evento (%)", "Fatturato (€)"]].reset_index(drop=True),
                column_config={
                    "Titolo Evento": st.column_config.TextColumn("Evento", help="Titolo dell'evento"),
                    "Ticket Venduti": st.column_config.NumberColumn("Biglietti Venduti", format="%d 🎫"),
                    "Capacità Totale": st.column_config.NumberColumn("Capacità Totale", format="%d 🏟️"),
                    "Saturazione Evento (%)": st.column_config.ProgressColumn(
                        "Saturazione Evento",
                        help="Percentuale di biglietti venduti rispetto alla capienza massima dell'evento",
                        format="%.1f%%", min_value=0.0, max_value=100.0
                    ),
                    "Fatturato (€)": st.column_config.NumberColumn("Fatturato", format="€ %.2f")
                },
                use_container_width=True,
                hide_index=True,
                height=500
            )
        else:
            render_empty_state("📊", "Nessuna vendita registrata", "I dati appariranno qui quando ci saranno vendite.")

    with tab_venues:
        if venues_data:
            import pandas as pd
            df_venues = pd.DataFrame(venues_data)
            df_venues = df_venues.rename(columns={
                "venue_name": "Nome Luogo",
                "city": "Città",
                "tickets_sold": "Ticket Venduti",
                "revenue": "Fatturato (€)"
            })
            
            # Calculate average ticket price per venue
            df_venues["Prezzo Medio (€)"] = (df_venues["Fatturato (€)"] / df_venues["Ticket Venduti"].replace(0, 1)).round(2)
            
            # Filter chart to active venues to avoid overcrowding
            df_venues_chart = df_venues[df_venues["Ticket Venduti"] > 0]
            if df_venues_chart.empty:
                df_venues_chart = df_venues.head(10)
            else:
                df_venues_chart = df_venues_chart.head(15)

            st.markdown('<div class="dash-section-title">📈 Biglietti Venduti per Luogo (Top con vendite)</div>', unsafe_allow_html=True)
            st.markdown('<div class="dash-chart-wrapper">', unsafe_allow_html=True)
            render_altair_bar_chart(df_venues_chart, "Nome Luogo", "Ticket Venduti", "Luogo", "Biglietti Venduti", "#EC4899")
            st.markdown('</div>', unsafe_allow_html=True)
            
            st.markdown("<div style='margin:20px 0;'></div>", unsafe_allow_html=True)
            st.markdown('<div class="dash-section-title">📋 Riepilogo Dati Luogo (Tutti)</div>', unsafe_allow_html=True)
            
            st.dataframe(
                df_venues[["Nome Luogo", "Città", "Ticket Venduti", "Fatturato (€)", "Prezzo Medio (€)"]].reset_index(drop=True),
                column_config={
                    "Nome Luogo": st.column_config.TextColumn("📍 Luogo", help="Nome della venue"),
                    "Città": st.column_config.TextColumn("🏙️ Città"),
                    "Ticket Venduti": st.column_config.NumberColumn("Biglietti Venduti", format="%d 🎫"),
                    "Fatturato (€)": st.column_config.NumberColumn("Fatturato", format="€ %.2f"),
                    "Prezzo Medio (€)": st.column_config.NumberColumn("Prezzo Medio", format="€ %.2f"),
                },
                use_container_width=True,
                hide_index=True,
                height=500
            )
        else:
            render_empty_state("📍", "Nessuna vendita per luogo", "I dati appariranno qui quando ci saranno vendite.")

    with tab_artists:
        if artists_data:
            import pandas as pd
            df_artists = pd.DataFrame(artists_data)
            df_artists = df_artists.rename(columns={
                "artist_name": "Nome Artista",
                "tickets_sold": "Ticket Venduti",
                "revenue": "Fatturato (€)"
            })
            
            # Calculate average ticket price per artist
            df_artists["Prezzo Medio (€)"] = (df_artists["Fatturato (€)"] / df_artists["Ticket Venduti"].replace(0, 1)).round(2)
            
            # Filter chart to active artists to avoid overcrowding
            df_artists_chart = df_artists[df_artists["Ticket Venduti"] > 0]
            if df_artists_chart.empty:
                df_artists_chart = df_artists.head(10)
            else:
                df_artists_chart = df_artists_chart.head(15)

            st.markdown('<div class="dash-section-title">📈 Biglietti Venduti per Artista (Top con vendite)</div>', unsafe_allow_html=True)
            st.markdown('<div class="dash-chart-wrapper">', unsafe_allow_html=True)
            render_altair_bar_chart(df_artists_chart, "Nome Artista", "Ticket Venduti", "Artista", "Biglietti Venduti", "#8B5CF6")
            st.markdown('</div>', unsafe_allow_html=True)
            
            st.markdown("<div style='margin:20px 0;'></div>", unsafe_allow_html=True)
            st.markdown('<div class="dash-section-title">📋 Riepilogo Dati Artisti (Tutti)</div>', unsafe_allow_html=True)
            
            st.dataframe(
                df_artists[["Nome Artista", "Ticket Venduti", "Fatturato (€)", "Prezzo Medio (€)"]].reset_index(drop=True),
                column_config={
                    "Nome Artista": st.column_config.TextColumn("🎤 Artista", help="Nome dell'artista"),
                    "Ticket Venduti": st.column_config.NumberColumn("Biglietti Venduti", format="%d 🎫"),
                    "Fatturato (€)": st.column_config.NumberColumn("Fatturato", format="€ %.2f"),
                    "Prezzo Medio (€)": st.column_config.NumberColumn("Prezzo Medio", format="€ %.2f"),
                },
                use_container_width=True,
                hide_index=True,
                height=500
            )
        else:
            render_empty_state("🎸", "Nessuna vendita per artista", "I dati appariranno qui quando ci saranno vendite.")


def _render_user_dashboard(user_id: str) -> None:
    try:
        with st.spinner("Caricamento del tuo profilo musicale..."):
            stats = get_user_stats(user_id)
            all_events = list_events(limit=50)
            user_tickets = list_user_tickets(user_id, limit=50)
            user_favorites = list_user_favorites(user_id, limit=50)
    except ApiClientError as error:
        st.error(f"Errore nel caricamento del tuo profilo: {error}")
        return

    username = st.session_state.get("active_username", user_id)
    genres_data = stats.get("genres", [])
    artists_data = stats.get("artists", [])

    st.markdown("Ecco i consigli e le statistiche preparati per te oggi.")
    
    # Calculate Personal KPIs
    active_tickets = [t for t in user_tickets if t.get("status") != "cancelled"]
    ticket_count = len(active_tickets)
    favorite_count = len(user_favorites)
    
    next_concert_title = ""
    next_concert_date = ""
    future_tickets = []
    past_tickets = []
    now = datetime.now()
    for t in active_tickets:
        e = t.get("event")
        if not e:
            continue
        raw_date = e.get("date", "")
        event_name = e.get("name") or e.get("title") or "Evento"
        if not raw_date:
            continue
        try:
            date_str_clean = str(raw_date).replace("Z", "+00:00")
            dt = datetime.fromisoformat(date_str_clean)
            # If we got a date without time info, set to midnight for comparison
            if not hasattr(dt, 'hour'):
                dt = datetime(dt.year, dt.month, dt.day)
            # Strip timezone for safe comparison with naive now
            dt_naive = dt.replace(tzinfo=None) if dt.tzinfo else dt
            if dt_naive > now:
                future_tickets.append((dt_naive, event_name))
            else:
                past_tickets.append((dt_naive, event_name))
        except Exception:
            pass
            
    if future_tickets:
        future_tickets.sort(key=lambda x: x[0])
        next_dt, next_name = future_tickets[0]
        next_concert_title = next_name
        next_concert_date = format_date_human(next_dt.isoformat())
    elif past_tickets:
        # Fallback for old simulation data: show the purchased concert closest to now
        past_tickets.sort(key=lambda x: x[0], reverse=True)
        next_dt, next_name = past_tickets[0]
        next_concert_title = next_name
        next_concert_date = format_date_human(next_dt.isoformat())
        
    st.markdown("<div style='margin:12px 0;'></div>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    with col1:
        render_kpi_card("🎫", f"{ticket_count}", "Biglietti Acquistati")
    with col2:
        render_kpi_card("💜", f"{favorite_count}", "Preferiti Salvati")
    with col3:
        if next_concert_date:
            display_title = next_concert_title if len(next_concert_title) <= 22 else next_concert_title[:20] + "..."
            render_kpi_card("📅", display_title, f"Prossimo concerto: {next_concert_date}")
        else:
            render_kpi_card("📅", "Nessuno", "Prossimo concerto")

    st.markdown("---")

    # 1. Personal Stats Section
    if not genres_data and not artists_data:
        st.info("💡 **Profilo musicale**: non hai ancora acquistato biglietti. Completa il tuo primo ordine nel carrello per sbloccare le tue statistiche e grafici personalizzati!")
    else:
        col_g, col_a = st.columns(2)
        import pandas as pd
        # Palette matching the application theme
        VIBRANT_PALETTE = ["#8B5CF6", "#EC4899", "#3B82F6", "#F59E0B", "#10B981", "#6366F1", "#EF4444", "#14B8A6"]
        
        with col_g:
            st.markdown("#### 🎵 I tuoi Generi Preferiti")
            if genres_data:
                df = pd.DataFrame(genres_data)
                df = df.rename(columns={"count": "Ticket Acquistati", "genre": "Genere"})
                donut = alt.Chart(df).mark_arc(innerRadius=45, outerRadius=90, cornerRadius=4).encode(
                    theta=alt.Theta("Ticket Acquistati:Q"),
                    color=alt.Color("Genere:N", scale=alt.Scale(range=VIBRANT_PALETTE), legend=alt.Legend(orient="bottom", labelColor="#a1a1aa", titleColor="#ffffff")),
                    tooltip=[alt.Tooltip("Genere:N"), alt.Tooltip("Ticket Acquistati:Q")]
                ).properties(height=280, width="container").configure_view(strokeWidth=0)
                st.altair_chart(donut, use_container_width=True)
            else:
                render_empty_state("🎵", "Nessun genere registrato")

        with col_a:
            st.markdown("#### 🎸 I tuoi Artisti Più Seguiti")
            if artists_data:
                df = pd.DataFrame(artists_data)
                df = df.rename(columns={"count": "Ticket Acquistati", "name": "Artista"})
                chart = alt.Chart(df).mark_bar(
                    color="#8B5CF6", cornerRadiusEnd=6
                ).encode(
                    y=alt.Y("Artista:N", sort=alt.EncodingSortField(field="Ticket Acquistati", order="descending"), title="", axis=alt.Axis(labelColor="#a1a1aa", labelLimit=120)),
                    x=alt.X("Ticket Acquistati:Q", title="Biglietti", axis=alt.Axis(labelColor="#a1a1aa", titleColor="#ffffff", format="d", tickMinStep=1)),
                    tooltip=[alt.Tooltip("Artista:N"), alt.Tooltip("Ticket Acquistati:Q")]
                ).properties(height=280, width="container").configure_view(strokeWidth=0)
                st.altair_chart(chart, use_container_width=True)
            else:
                render_empty_state("🎸", "Nessun artista registrato")

        st.markdown("<div style='margin:24px 0;'></div>", unsafe_allow_html=True)

    # 2. Recommended Events Section
    # Find top genre if available
    top_genre = genres_data[0]["genre"] if genres_data else None
    
    # Filter recommended events
    recommended = []
    if top_genre:
        recommended = [e for e in all_events if e.get("genre") == top_genre]
    
    # Fallback to upcoming events
    if len(recommended) < 3:
        for e in all_events:
            if e not in recommended:
                recommended.append(e)
            if len(recommended) >= 3:
                break
    else:
        recommended = recommended[:3]

    if recommended:
        st.markdown("#### 🌟 Consigliati per Te")
        cols_rec = st.columns(3)
        for idx, e in enumerate(recommended):
            e_id = e.get("_id")
            e_title = get_event_title(e)
            e_poster = get_event_poster_url(e)
            e_date = format_date_human(str(e.get("date") or ""))
            e_city = get_nested_value(e, ["venue", "address", "city"])
            e_venue = get_nested_value(e, ["venue", "name"])
            e_price = float(e.get("price_tiers", {}).get("standard", {}).get("min", 25.0))
            
            with cols_rec[idx % 3]:
                with st.container(border=True):
                    if e_poster:
                        st.image(e_poster, use_container_width=True)
                    st.markdown(f"**{e_title}**")
                    st.caption(f"📅 {e_date}  \n📍 {e_venue} — {e_city}  \n💰 Da {e_price:.0f} €")
                    if st.button("🔍 Dettaglio", key=f"rec-btn-{e_id}", use_container_width=True):
                        st.session_state["selected_event_id"] = e_id
                        st.session_state["_nav_to"] = "events"
                        st.rerun()

        st.markdown("<div style='margin:24px 0;'></div>", unsafe_allow_html=True)

    # 3. Quick Shortcuts Section
    st.markdown("#### ⚡ Scorciatoie Rapide")
    col_s1, col_s2, col_s3 = st.columns(3)
    with col_s1:
        with st.container(border=True):
            st.markdown("##### 🔍 Trova Concerti")
            st.write("Sfoglia il catalogo completo degli eventi musicali e filtra per genere, città o data.")
            if st.button("Esplora Eventi", key="home-goto-events", use_container_width=True):
                st.session_state["_nav_to"] = "events"
                st.rerun()
    with col_s2:
        with st.container(border=True):
            st.markdown("##### 📍 Mappa Geospaziale")
            st.write("Cerca le venue e i club di concerti più vicini alla tua posizione geografica.")
            if st.button("Trova Luoghi", key="home-goto-venues", use_container_width=True):
                st.session_state["_nav_to"] = "venues"
                st.rerun()
    with col_s3:
        with st.container(border=True):
            st.markdown("##### 🎫 I Miei Ticket")
            st.write("Controlla lo storico dei biglietti che hai acquistato e verifica i posti prenotati.")
            if st.button("Vedi Biglietti", key="home-goto-tickets", use_container_width=True):
                st.session_state["_nav_to"] = "tickets"
                st.rerun()


# ─────────────────────────────────────────────
# Events Page
# ─────────────────────────────────────────────

def render_favorite_toggle(event_id: str, key_suffix: str = "") -> None:
    """Render a heart toggle button for adding/removing an event from favorites."""
    if not event_id:
        return

    user_id = get_active_user_id()
    favorites = get_active_user_favorites()
    is_favorite = event_id in favorites

    button_label = "❤️ Preferito" if is_favorite else "🤍 Salva"
    button_key = f"fav-toggle-{event_id}-{key_suffix}"

    if st.button(button_label, key=button_key):
        try:
            if is_favorite:
                remove_favorite(user_id, event_id)
                st.toast("Rimosso dai preferiti.")
            else:
                add_favorite(user_id, event_id)
                st.toast("Aggiunto ai preferiti! ❤️")
            refresh_active_user_favorites()
            st.rerun()
        except ApiClientError as error:
            st.error(str(error))


def render_event_card(event: dict) -> None:
    event_id = str(event.get("_id", ""))
    title = get_event_title(event)
    status = get_event_status(event)
    poster_url = get_event_poster_url(event)
    artists = get_event_artists(event)
    date_str = format_date_human(str(event.get("date") or ""))
    city = get_event_city(event)
    venue_name = get_event_venue(event)
    available = get_available_tickets(event)

    with st.container(border=True):
        if poster_url:
            poster_col, info_col = st.columns([1, 3])
            with poster_col:
                st.image(poster_url, use_container_width=True)
            with info_col:
                _render_event_card_info(title, artists, status, date_str, city, venue_name, available, event_id)
        else:
            _render_event_card_info(title, artists, status, date_str, city, venue_name, available, event_id)


def _render_event_card_info(
    title: str,
    artists: str,
    status: str,
    date_str: str,
    city: str,
    venue_name: str,
    available: int | None,
    event_id: str,
) -> None:
    # Title + status pill
    col_title, col_status = st.columns([4, 1])
    with col_title:
        st.markdown(f'<div class="event-card-title">{title}</div>', unsafe_allow_html=True)
        if artists:
            st.markdown(f'<div class="event-card-artists">🎤 {artists}</div>', unsafe_allow_html=True)
    with col_status:
        st.markdown(status_pill_html(status), unsafe_allow_html=True)

    # Info row
    info_parts = []
    if date_str and date_str != "—":
        info_parts.append(f"📅 {date_str}")
    location_parts = []
    if city and city != "—":
        location_parts.append(city)
    if venue_name and venue_name != "—":
        location_parts.append(venue_name)
    if location_parts:
        info_parts.append(f"📍 {' — '.join(location_parts)}")
    if available is not None:
        info_parts.append(f"🎫 {available} disponibili")

    for part in info_parts:
        st.markdown(f'<div class="event-card-info">{part}</div>', unsafe_allow_html=True)

    st.markdown("<div style='margin:8px 0;'></div>", unsafe_allow_html=True)

    # Actions
    action_col, fav_col, spacer_col = st.columns([1, 1, 2])
    with action_col:
        if st.button("🔍 Dettaglio", key=f"event-detail-{event_id}", disabled=not event_id):
            st.session_state["selected_event_id"] = event_id
            st.rerun()
    with fav_col:
        render_favorite_toggle(event_id, key_suffix="card")


def render_events_page() -> None:
    import datetime as dt_module

    selected_event_id = st.session_state.get("selected_event_id")
    if selected_event_id:
        render_event_detail(str(selected_event_id))
        return

    render_top_header("🎶 Eventi")
    st.markdown(
        "<div style='font-size: 1.1rem; opacity: 0.8; margin-top: -15px; margin-bottom: 20px;'>"
        "Scopri i migliori eventi musicali</div>",
        unsafe_allow_html=True
    )

    # Fetch genres for dropdown
    try:
        genres_data = list_event_genres()
        genres = ["Tutti"] + [g["_id"] for g in genres_data if g.get("_id")]
    except Exception:
        genres = ["Tutti"]

    saved_city = st.session_state.get("events_city", "")
    saved_artist = st.session_state.get("events_artist", "")
    saved_genre = st.session_state.get("events_genre", "Tutti")
    saved_limit = int(st.session_state.get("events_limit", 10))

    # Date defaults
    default_date_val: list = []
    if st.session_state.get("events_date_from"):
        try:
            d_from = dt_module.datetime.fromisoformat(st.session_state["events_date_from"]).date()
            default_date_val.append(d_from)
        except ValueError:
            pass
    if st.session_state.get("events_date_to"):
        try:
            d_to = dt_module.datetime.fromisoformat(st.session_state["events_date_to"]).date()
            default_date_val.append(d_to)
        except ValueError:
            pass

    # Filters in expander
    with st.expander("🔍 Filtri di ricerca", expanded=False):
        with st.form("events-filter-form"):
            col_city, col_artist, col_genre = st.columns(3)
            with col_city:
                city_filter = st.text_input("🏙️ Città", value=saved_city, placeholder="Milano, Roma...")
            with col_artist:
                artist_filter = st.text_input("🎤 Artista", value=saved_artist, placeholder="Coldplay, Muse...")
            with col_genre:
                default_index = 0
                if saved_genre in genres:
                    default_index = genres.index(saved_genre)
                genre_filter = st.selectbox("🎵 Genere", options=genres, index=default_index)

            col_dates, col_limit, col_submit = st.columns([2, 1, 1])
            with col_dates:
                date_range = st.date_input(
                    "📅 Intervallo date",
                    value=default_date_val,
                    help="Seleziona una data di inizio e una di fine",
                )
            with col_limit:
                result_limit = st.number_input("Limite risultati", min_value=1, max_value=50, value=saved_limit, step=1)
            with col_submit:
                st.markdown("<div style='margin-top:28px;'></div>", unsafe_allow_html=True)
                submitted = st.form_submit_button("🔍 Cerca", use_container_width=True)

    if submitted:
        st.session_state["events_city"] = (city_filter or "").strip()
        st.session_state["events_artist"] = (artist_filter or "").strip()
        st.session_state["events_genre"] = genre_filter
        st.session_state["events_limit"] = int(result_limit)
        st.session_state.pop("events_venue_filter", None)

        date_from_val = None
        date_to_val = None
        if isinstance(date_range, (list, tuple)):
            if len(date_range) >= 1:
                date_from_val = date_range[0].isoformat()
            if len(date_range) == 2:
                date_to_val = date_range[1].isoformat()
        st.session_state["events_date_from"] = date_from_val
        st.session_state["events_date_to"] = date_to_val
        st.rerun()

    current_city = st.session_state.get("events_city", "")
    current_artist = st.session_state.get("events_artist", "")
    current_genre = st.session_state.get("events_genre", "Tutti")
    current_date_from = st.session_state.get("events_date_from", None)
    current_date_to = st.session_state.get("events_date_to", None)
    current_limit = int(st.session_state.get("events_limit", 10))
    events_venue_filter = st.session_state.get("events_venue_filter")

    has_active_filters = (
        current_city or current_artist or current_genre != "Tutti" or current_date_from or current_date_to or events_venue_filter
    )

    if has_active_filters:
        cols = st.columns([5, 1])
        with cols[0]:
            badges = []
            if current_city:
                badges.append(f"📍 **{current_city}**")
            if current_artist:
                badges.append(f"🎤 **{current_artist}**")
            if current_genre != "Tutti":
                badges.append(f"🎵 **{current_genre}**")
            if current_date_from:
                date_label = f"📅 **{format_date_human(current_date_from)}**"
                if current_date_to:
                    date_label += f" → **{format_date_human(current_date_to)}**"
                badges.append(date_label)
            if events_venue_filter:
                badges.append(f"🏟️ **{events_venue_filter}**")
            st.markdown("Filtri attivi: " + " · ".join(badges))
        with cols[1]:
            if st.button("✕ Resetta", use_container_width=True):
                st.session_state["events_city"] = ""
                st.session_state["events_artist"] = ""
                st.session_state["events_genre"] = "Tutti"
                st.session_state["events_date_from"] = None
                st.session_state["events_date_to"] = None
                st.session_state["events_limit"] = 10
                st.session_state.pop("events_venue_filter", None)
                st.rerun()

    try:
        with st.spinner("Caricamento eventi..."):
            events = list_events(
                limit=current_limit,
                city=current_city or None,
                artist=current_artist or None,
                genre=None if current_genre == "Tutti" else current_genre,
                date_from=current_date_from,
                date_to=current_date_to,
            )
    except ApiClientError as error:
        st.error(str(error))
        return

    if events_venue_filter and events:
        events = [e for e in events if events_venue_filter.lower() in get_event_venue(e).lower()]

    if not events:
        render_empty_state("🔍", "Nessun evento trovato", "Prova a modificare i filtri di ricerca.")
        return

    st.markdown(f"**{len(events)}** eventi trovati")
    st.markdown("<div style='margin:8px 0;'></div>", unsafe_allow_html=True)

    for event in events:
        render_event_card(event)


# ─────────────────────────────────────────────
# Event Detail
# ─────────────────────────────────────────────

def render_event_detail(event_id: str) -> None:
    try:
        with st.spinner("Caricamento dettaglio evento..."):
            event = get_event_details(event_id)
    except ApiClientError as error:
        render_top_header("🎵 Dettaglio Evento")
        if st.button("← Torna alla lista", key="back-to-events-list-err"):
            st.session_state.pop("selected_event_id", None)
            st.rerun()
        if error.status_code == 404:
            st.error("Evento non trovato.")
        else:
            st.error(str(error))
        return

    title = get_event_title(event)
    status = get_event_status(event)
    poster_url = get_event_poster_url(event)

    render_top_header("🎵 Dettaglio Evento")
    if st.button("← Torna alla lista", key="back-to-events-list", use_container_width=True):
        st.session_state.pop("selected_event_id", None)
        st.rerun()

    st.markdown("<div style='margin-top:16px;'></div>", unsafe_allow_html=True)

    # 2-column layout: 2/5 left, 3/5 right
    col_left, col_right = st.columns([2, 3], gap="large")

    with col_left:
        # Event Poster with rounded corners and shadow
        if poster_url:
            st.markdown(
                f"""
                <div style="border-radius: 12px; overflow: hidden; box-shadow: 0 4px 12px rgba(0,0,0,0.15); margin-bottom: 20px; aspect-ratio: 16/9; background-color: #1a1a28;">
                    <img src="{poster_url}" style="width: 100%; height: 100%; object-fit: cover; display: block;" />
                </div>
                """,
                unsafe_allow_html=True
            )
        else:
            st.markdown(
                """
                <div style="height: 250px; background: linear-gradient(135deg, #2E1A47, #1E1233); border-radius: 12px; display: flex; align-items: center; justify-content: center; margin-bottom: 20px; box-shadow: 0 4px 12px rgba(0,0,0,0.15);">
                    <span style="font-size: 48px;">🎵</span>
                </div>
                """,
                unsafe_allow_html=True
            )

        # Checkout Box
        with st.container(border=True):
            st.markdown("<h3 style='margin-top:0; font-size:1.2rem; color:#FAFAFA;'>🎫 Biglietti & Acquisto</h3>", unsafe_allow_html=True)
            
            price_tier = event.get("price_tiers", {}).get("standard", {})
            ticket_price = float(price_tier.get("min", 25.0))
            currency = str(price_tier.get("currency", "EUR"))
            available = event.get("available_tickets", "—")
            
            st.markdown(f"**💰 Prezzo:** {ticket_price:.0f} {currency}")
            st.markdown(f"**🎟️ Disponibili:** {available}")
            
            buyable = is_event_buyable(event)
            if buyable:
                st.success("✅ Questo evento è acquistabile!")
                if st.button("🎫 Procedi all'acquisto", use_container_width=True, key="detail-buy-btn"):
                    st.session_state["ticket_event_id"] = event_id
                    st.session_state["ticket_event_title"] = title
                    st.session_state["_nav_to"] = "tickets"
                    st.success("Evento selezionato! Reindirizzamento...")
                    st.rerun()
            else:
                if status.lower() in {"offsale", "cancelled"}:
                    st.warning("⚠️ Questo evento non è acquistabile.")
                else:
                    st.info("Il biglietto non può essere acquistato per lo stato corrente dell'evento.")

    with col_right:
        # Gradient title
        st.markdown(
            f"""
            <h1 style="background: linear-gradient(90deg, #A855F7, #EC4899); -webkit-background-clip: text; -webkit-text-fill-color: transparent; font-size: 2.2rem; font-weight: 800; margin-bottom: 12px; line-height: 1.25;">
                {title}
            </h1>
            """,
            unsafe_allow_html=True
        )

        # Status & Favorites in a clean line
        col_pill, col_fav = st.columns([2, 3])
        with col_pill:
            st.markdown(f"<div style='margin-top: 4px;'>{status_pill_html(status)}</div>", unsafe_allow_html=True)
        with col_fav:
            render_favorite_toggle(event_id, key_suffix="detail")

        st.markdown("<div style='margin-top: 20px;'></div>", unsafe_allow_html=True)

        # Key metrics row
        metric_col1, metric_col2 = st.columns(2)
        metric_col1.metric("📅 Data", format_date_human(str(event.get("date") or "")))
        metric_col2.metric("🎵 Genere", str(event.get("genre") or "—"))

        st.markdown("---")

        # Venue section
        st.markdown("#### 📍 Informazioni sul Luogo")
        st.markdown(f"**Luogo:** {get_event_venue(event)}")
        st.markdown(f"**Città:** {get_event_city(event)}")
        address = get_event_address(event)
        if address != "—":
            st.caption(f"🗺️ Indirizzo: {address}")

        st.markdown("---")

        # Lineup Artists
        st.markdown("#### 🎤 Lineup Artisti")
        render_artist_details(event)


def render_artist_details(event: dict) -> None:
    artists = event.get("artists")
    if not isinstance(artists, list) or not artists:
        render_empty_state("🎤", "Nessun artista associato")
        return

    cols = st.columns(min(len(artists), 3))
    for i, artist in enumerate(artists):
        if not isinstance(artist, dict):
            continue
        with cols[i % len(cols)]:
            with st.container(border=True):
                st.markdown(f"**{artist.get('name', 'Artista senza nome')}**")
                genres = artist.get("genres")
                if isinstance(genres, list) and genres:
                    genre_text = " · ".join(str(g) for g in genres)
                    st.caption(f"🎵 {genre_text}")


# ─────────────────────────────────────────────
# Favorites Page
# ─────────────────────────────────────────────

def render_favorites_page() -> None:
    user_id = get_active_user_id()
    username = st.session_state.get("active_username", user_id)

    render_top_header("❤️ I tuoi Preferiti")
    st.markdown(
        f"<div style='font-size: 1.1rem; opacity: 0.8; margin-top: -15px; margin-bottom: 20px;'>"
        f"Gli eventi salvati da {username}</div>",
        unsafe_allow_html=True
    )

    try:
        with st.spinner("Caricamento preferiti..."):
            favorites = list_user_favorites(user_id, limit=50)
    except ApiClientError as error:
        st.error(str(error))
        return

    if not favorites:
        render_empty_state(
            "💜",
            "Nessun evento nei preferiti",
            "Esplora la sezione Eventi e salva quelli che ti interessano!",
        )
        col_cta = st.columns([1, 2, 1])[1]
        with col_cta:
            if st.button("🎶 Esplora gli Eventi", use_container_width=True):
                st.session_state["_nav_to"] = "events"
                st.rerun()
        return

    st.markdown(f"**{len(favorites)}** eventi salvati")
    st.markdown("<div style='margin:8px 0;'></div>", unsafe_allow_html=True)

    for fav_event in favorites:
        fav_event_id = str(fav_event.get("_id", ""))
        title = get_event_title(fav_event)
        status = get_event_status(fav_event)
        date_str = format_date_human(str(fav_event.get("date") or ""))
        city = get_nested_value(fav_event, ["venue", "address", "city"])
        venue_name = get_nested_value(fav_event, ["venue", "name"])

        with st.container(border=True):
            col_info, col_status = st.columns([4, 1])
            with col_info:
                st.markdown(f'<div class="event-card-title">{title}</div>', unsafe_allow_html=True)
            with col_status:
                st.markdown(status_pill_html(status), unsafe_allow_html=True)

            info_parts = []
            if date_str != "—":
                info_parts.append(f"📅 {date_str}")
            location = []
            if city != "—":
                location.append(city)
            if venue_name != "—":
                location.append(venue_name)
            if location:
                info_parts.append(f"📍 {' — '.join(location)}")

            available = fav_event.get("available_tickets")
            if available is not None:
                info_parts.append(f"🎫 {available} disponibili")

            for part in info_parts:
                st.markdown(f'<div class="event-card-info">{part}</div>', unsafe_allow_html=True)

            st.markdown("<div style='margin:8px 0;'></div>", unsafe_allow_html=True)

            action_col, remove_col, _ = st.columns([1, 1, 2])
            with action_col:
                if st.button("🔍 Dettaglio", key=f"fav-detail-{fav_event_id}", disabled=not fav_event_id):
                    st.session_state["selected_event_id"] = fav_event_id
                    st.session_state["_nav_to"] = "events"
                    st.rerun()
            with remove_col:
                if st.button("💔 Rimuovi", key=f"fav-remove-{fav_event_id}", disabled=not fav_event_id):
                    try:
                        remove_favorite(user_id, fav_event_id)
                        refresh_active_user_favorites()
                        st.toast("Rimosso dai preferiti.")
                        st.rerun()
                    except ApiClientError as error:
                        st.error(str(error))


# ─────────────────────────────────────────────
# Venues Page
# ─────────────────────────────────────────────

def render_venues_page() -> None:
    render_top_header("📍 Luoghi vicini")

    saved_lng = float(st.session_state.get("venues_lng", 9.19))
    saved_lat = float(st.session_state.get("venues_lat", 45.46))
    saved_distance = int(st.session_state.get("venues_max_distance", 50000))
    saved_limit = int(st.session_state.get("venues_limit", 10))

    # Search form
    with st.form("nearby-venues-form"):
        col_preset, col_slider, col_limit = st.columns([2, 2, 1])
        
        with col_preset:
            # Determine default index based on coordinates
            preset_options = list(CITY_PRESETS.keys()) + ["Coordinate personalizzate (Avanzato)"]
            default_preset_idx = 0
            for idx, (preset_city, (preset_lng, preset_lat)) in enumerate(CITY_PRESETS.items()):
                if abs(preset_lng - saved_lng) < 0.01 and abs(preset_lat - saved_lat) < 0.01:
                    default_preset_idx = idx
                    break
            else:
                default_preset_idx = len(CITY_PRESETS) # Custom coordinates
                
            selected_city_preset = st.selectbox(
                "🏙️ Città di riferimento",
                options=preset_options,
                index=default_preset_idx
            )
            
        with col_slider:
            # Distance slider in km (min 5, max 100, step 5)
            max_distance_km = st.slider("📏 Raggio di ricerca (km)", min_value=5, max_value=100, value=int(saved_distance / 1000), step=5)
            
        with col_limit:
            limit = st.number_input("Numero Risultati", min_value=1, max_value=50, value=saved_limit, step=1)

        # Custom coordinates inputs (visible only if chosen)
        custom_inputs = None
        if selected_city_preset == "Coordinate personalizzate (Avanzato)":
            st.markdown("<div style='margin-top:8px;'></div>", unsafe_allow_html=True)
            col_lng, col_lat = st.columns(2)
            with col_lng:
                custom_lng = st.number_input("Longitudine", min_value=-180.0, max_value=180.0, value=saved_lng, step=0.01, format="%.4f")
            with col_lat:
                custom_lat = st.number_input("Latitudine", min_value=-90.0, max_value=90.0, value=saved_lat, step=0.01, format="%.4f")
            custom_inputs = (custom_lng, custom_lat)

        submitted = st.form_submit_button("🔍 Trova Luoghi Vicini", use_container_width=True)

    if submitted:
        if selected_city_preset in CITY_PRESETS:
            lng_to_save, lat_to_save = CITY_PRESETS[selected_city_preset]
        elif custom_inputs:
            lng_to_save, lat_to_save = custom_inputs
        else:
            lng_to_save, lat_to_save = saved_lng, saved_lat

        st.session_state["venues_lng"] = float(lng_to_save)
        st.session_state["venues_lat"] = float(lat_to_save)
        st.session_state["venues_max_distance"] = int(max_distance_km * 1000)
        st.session_state["venues_limit"] = int(limit)
        st.rerun()

    current_lng = float(st.session_state.get("venues_lng", 9.19))
    current_lat = float(st.session_state.get("venues_lat", 45.46))
    current_distance = int(st.session_state.get("venues_max_distance", 50000))
    current_limit = int(st.session_state.get("venues_limit", 10))

    try:
        with st.spinner("Ricerca luoghi vicini..."):
            venues = list_nearby_venues(
                longitude=current_lng,
                latitude=current_lat,
                max_distance=current_distance,
                limit=current_limit,
            )
    except ApiClientError as error:
        st.error(str(error))
        return

    if not venues:
        render_empty_state("📍", "Nessun luogo trovato", "Prova ad aumentare il raggio di ricerca o cambiare città.")
        return

    current_distance_km = int(current_distance / 1000)
    st.markdown(f"**{len(venues)}** luoghi trovati entro **{current_distance_km} km**")
    st.markdown("<div style='margin:8px 0;'></div>", unsafe_allow_html=True)

    # Map
    import pandas as pd
    map_data = []
    for venue in venues:
        v_lng, v_lat = get_coordinates(venue)
        if v_lng is not None and v_lat is not None:
            map_data.append({"lat": v_lat, "lon": v_lng})

    if map_data:
        df_map = pd.DataFrame(map_data)
        st.map(df_map, zoom=10)
        st.markdown("<div style='margin:16px 0;'></div>", unsafe_allow_html=True)

    # Venue cards
    for venue in venues:
        venue_lng, venue_lat = get_coordinates(venue)
        venue_name = str(venue.get("name", "Luogo senza nome"))
        city = get_nested_value(venue, ["address", "city"])

        with st.container(border=True):
            col_name, col_dist = st.columns([3, 1])
            with col_name:
                st.markdown(f'<div class="event-card-title">{venue_name}</div>', unsafe_allow_html=True)
            with col_dist:
                if venue.get("distance") is not None:
                    st.markdown(
                        f'<span class="venue-distance-badge">📏 {format_distance(venue["distance"])}</span>',
                        unsafe_allow_html=True,
                    )

            info_parts = []
            if city != "—":
                info_parts.append(f"📍 {city}")
            capacity = venue.get("capacity")
            if capacity:
                info_parts.append(f"🏟️ Capacità: {capacity}")
            if venue_lng is not None and venue_lat is not None:
                info_parts.append(f"🌐 {venue_lat:.4f}, {venue_lng:.4f}")

            for part in info_parts:
                st.markdown(f'<div class="event-card-info">{part}</div>', unsafe_allow_html=True)

            address_str = format_address(venue.get("address", {}))
            if address_str != "—":
                st.caption(address_str)

            # Action button on each venue card
            st.markdown("<div style='margin-top:8px;'></div>", unsafe_allow_html=True)
            if st.button(f"🎶 Vedi Eventi presso {venue_name}", key=f"btn-events-at-{venue.get('_id', venue_name)}", use_container_width=True):
                st.session_state["events_city"] = city if city != "—" else ""
                st.session_state["events_venue_filter"] = venue_name
                st.session_state["_nav_to"] = "events"
                st.rerun()


# ─────────────────────────────────────────────
# Tickets Page
# ─────────────────────────────────────────────

def render_tickets_page() -> None:
    render_top_header("🛒 Carrello")

    purchase_tab, history_tab = st.tabs(["🛒 Il tuo Ordine", "📋 I miei Ticket (Storico)"])

    with purchase_tab:
        render_ticket_purchase_form()

    with history_tab:
        render_ticket_history()



def render_ticket_purchase_form() -> None:
    prepared_event_id = st.session_state.get("ticket_event_id", "")
    active_user_id = get_active_user_id()
    active_username = st.session_state.get("active_username", active_user_id)

    if not prepared_event_id:
        render_empty_state(
            "🛒",
            "Il tuo carrello è vuoto",
            "Seleziona un evento per acquistare il tuo biglietto.",
        )
        col_cta = st.columns([1, 2, 1])[1]
        with col_cta:
            if st.button("🎶 Esplora gli Eventi", key="cart-empty-explore-btn", use_container_width=True):
                st.session_state["_nav_to"] = "events"
                st.rerun()
        return

    # Load event details
    try:
        with st.spinner("Caricamento dettagli evento..."):
            event = get_event_details(prepared_event_id)
    except ApiClientError as error:
        st.error(f"Errore caricamento dettagli evento: {error}")
        return

    title = get_event_title(event)
    poster_url = get_event_poster_url(event)
    date_str = format_date_human(str(event.get("date") or ""))
    venue_name = get_event_venue(event)
    city = get_event_city(event)
    price_tier = event.get("price_tiers", {}).get("standard", {})
    base_price = float(price_tier.get("min", 25.0))
    currency = str(price_tier.get("currency", "EUR"))
    price_seated = base_price * 1.2
    price_vip = base_price * 2.0

    # Ensure selected sector is in session state
    if "selected_sector" not in st.session_state:
        st.session_state["selected_sector"] = "PIT"

    current_sec = st.session_state["selected_sector"]

    # Map selected_sector to multipliers and details
    if current_sec == "PIT":
        seat_type_label = "Parterre / Pit"
        section_code = "PIT"
        multiplier = 1.0
        description = "🎭 In piedi, vicino al palco. Atmosfera immersiva!"
        section = "PIT"
        row = None
        seat = None
    elif current_sec == "SX":
        seat_type_label = "Sezioni a sedere (SX)"
        section_code = "A"
        multiplier = 1.2
        description = "💺 Posto numerato in tribuna sinistra. Ottima acustica."
    elif current_sec == "CENTRAL":
        seat_type_label = "Sezioni a sedere (Centrale)"
        section_code = "C"
        multiplier = 1.2
        description = "💺 Posto numerato in tribuna centrale. Ottima visuale."
    elif current_sec == "DX":
        seat_type_label = "Sezioni a sedere (DX)"
        section_code = "F"
        multiplier = 1.2
        description = "💺 Posto numerato in tribuna destra. Ottima acustica."
    else: # VIP
        seat_type_label = "VIP / Tribuna Gold"
        section_code = "VIP"
        multiplier = 2.0
        description = "🌟 Esperienza premium con area esclusiva e servizi dedicati."

    final_price = base_price * multiplier

    # Two column layout
    col_event, col_form = st.columns([1, 1], gap="large")

    with col_event:
        st.markdown("### 🎫 Riepilogo Evento")
        with st.container(border=True):
            if poster_url:
                st.image(poster_url, use_container_width=True)
            st.markdown(f"### **{title}**")
            st.markdown(f"**📅 Data:** {date_str}")
            st.markdown(f"**📍 Luogo:** {venue_name} — {city}")
            st.markdown(f"**💰 Prezzo base:** {base_price:.0f} {currency}")
        
        # Remove from cart button
        if st.button("🗑️ Rimuovi dal Carrello", key="btn-remove-from-cart", use_container_width=True):
            st.session_state.pop("ticket_event_id", None)
            st.session_state.pop("ticket_event_title", None)
            st.session_state.pop("selected_sector", None)
            st.session_state.pop("payment_sandbox_open", None)
            st.rerun()

    with col_form:
        st.markdown("### 💳 Checkout Ordine")
        st.markdown("#### 🏟️ Seleziona il Settore sulla Mappa")
        
        # Draw the visual stage
        st.markdown(
            """<div style="background: linear-gradient(135deg, #8B5CF6, #A855F7); color: white; padding: 10px 0; border-radius: 8px; font-weight: 700; font-size: 0.95rem; text-align: center; margin-bottom: 12px; letter-spacing: 1px; box-shadow: 0 4px 12px rgba(139,92,246,0.15);">
                🎤 PALCO (STAGE)
            </div>""",
            unsafe_allow_html=True
        )
        
        # 1. Parterre (Full width button)
        parterre_selected = (current_sec == "PIT")
        if st.button(
            f"🎭 PARTERRE  —  {base_price:.0f} {currency}" + ("  [ Selezionato ]" if parterre_selected else ""),
            key="btn-map-parterre",
            type="primary" if parterre_selected else "secondary",
            use_container_width=True
        ):
            st.session_state["selected_sector"] = "PIT"
            st.rerun()
            
        st.markdown("<div style='margin: 4px 0;'></div>", unsafe_allow_html=True)
        
        # 2. Tribune (3 columns)
        col_sx, col_cen, col_dx = st.columns(3)
        
        sx_selected = (current_sec == "SX")
        with col_sx:
            if st.button(
                f"💺 TRIBUNA SX\n{price_seated:.0f} {currency}" + ("\n[ Selezionato ]" if sx_selected else ""),
                key="btn-map-sx",
                type="primary" if sx_selected else "secondary",
                use_container_width=True
            ):
                st.session_state["selected_sector"] = "SX"
                st.rerun()
                
        cen_selected = (current_sec == "CENTRAL")
        with col_cen:
            if st.button(
                f"💺 CENTRALE\n{price_seated:.0f} {currency}" + ("\n[ Selezionato ]" if cen_selected else ""),
                key="btn-map-cen",
                type="primary" if cen_selected else "secondary",
                use_container_width=True
            ):
                st.session_state["selected_sector"] = "CENTRAL"
                st.rerun()
                
        dx_selected = (current_sec == "DX")
        with col_dx:
            if st.button(
                f"💺 TRIBUNA DX\n{price_seated:.0f} {currency}" + ("\n[ Selezionato ]" if dx_selected else ""),
                key="btn-map-dx",
                type="primary" if dx_selected else "secondary",
                use_container_width=True
            ):
                st.session_state["selected_sector"] = "DX"
                st.rerun()
                
        st.markdown("<div style='margin: 4px 0;'></div>", unsafe_allow_html=True)
        
        # 3. VIP Gold (Full width button)
        vip_selected = (current_sec == "VIP")
        if st.button(
            f"🌟 VIP GOLD (TRIBUNA)  —  {price_vip:.0f} {currency}" + ("  [ Selezionato ]" if vip_selected else ""),
            key="btn-map-vip",
            type="primary" if vip_selected else "secondary",
            use_container_width=True
        ):
            st.session_state["selected_sector"] = "VIP"
            st.rerun()
            
        st.caption(description)
        st.markdown("<div style='margin: 16px 0;'></div>", unsafe_allow_html=True)

        # Seat details based on type
        if current_sec == "PIT":
            st.info("🎭 **Parterre**: posto in piedi, nessuna selezione fila/posto necessaria.")
            section = "PIT"
            row = None
            seat = None
        elif current_sec == "VIP":
            st.markdown("##### Scegli il tuo posto VIP")
            vip_col1, vip_col2 = st.columns(2)
            with vip_col1:
                row = st.selectbox("Fila", options=[str(i) for i in range(1, 6)], index=0)
            with vip_col2:
                seat = st.selectbox("Posto", options=[str(i) for i in range(1, 21)], index=0)
            section = "VIP"
        else:
            st.markdown("##### Scegli il tuo posto")
            seat_c1, seat_c2, seat_c3 = st.columns(3)
            with seat_c1:
                if current_sec == "SX":
                    opts = ["A", "B"]
                elif current_sec == "CENTRAL":
                    opts = ["C", "D"]
                else: # DX
                    opts = ["E", "F"]
                section = st.selectbox("Sezione", options=opts, index=0)
            with seat_c2:
                row = st.selectbox("Fila", options=[str(i) for i in range(1, 21)], index=0)
            with seat_c3:
                seat = st.selectbox("Posto", options=[str(i) for i in range(1, 31)], index=0)

        st.markdown("---")
        
        # Add visual selected seat details container
        sect_label = f"Settore: <b style='color: #60A5FA;'>{section}</b>"
        if row is not None:
            sect_label += f" &bull; Fila: <b style='color: #60A5FA;'>{row}</b>"
        if seat is not None:
            sect_label += f" &bull; Posto: <b style='color: #60A5FA;'>{seat}</b>"

        st.markdown(
            f"""
            <div style="background: rgba(139,92,246,0.08); border: 1px solid rgba(139,92,246,0.25); border-radius: 12px; padding: 15px; margin-bottom: 20px;">
                <div style="font-size: 0.75rem; color: #A855F7; font-weight: 700; text-transform: uppercase; letter-spacing: 0.5px;">Riepilogo Selezione</div>
                <div style="font-size: 1.1rem; font-weight: 700; color: white; margin-top: 4px;">{seat_type_label}</div>
                <div style="font-size: 0.9rem; color: rgba(255,255,255,0.75); margin-top: 4px;">
                    {sect_label}
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.markdown("##### 🧾 Riepilogo Costi")

        # Price breakdown
        cols_bill = st.columns(2)
        cols_bill[0].write(f"1x {seat_type_label}")
        cols_bill[1].write(f"**{final_price:.0f} {currency}**")
        if multiplier > 1.0:
            cols_bill[0].caption(f"Prezzo base {base_price:.0f} × {multiplier}x")
        cols_bill_2 = st.columns(2)
        cols_bill_2[0].write("Commissioni servizio")
        cols_bill_2[1].write(f"**0 {currency}**")

        st.markdown("---")
        cols_total = st.columns(2)
        cols_total[0].markdown("### **Totale**")
        cols_total[1].markdown(f"### **{final_price:.0f} {currency}**")

        st.caption(f"Acquisto a nome di: **{active_username}**")

        # Action button — opens payment sandbox
        if not st.session_state.get("payment_sandbox_open", False):
            if st.button("🛒 Procedi al Pagamento", use_container_width=True, type="primary"):
                st.session_state["payment_sandbox_open"] = True
                st.rerun()
        
        # Payment sandbox
        if st.session_state.get("payment_sandbox_open", False):
            st.markdown("---")
            st.markdown(
                """
                <div class="payment-sandbox">
                    <div class="payment-sandbox-sub">💳 Sandbox — Ambiente di Test</div>
                    <div class="payment-sandbox-header">Pagamento Sicuro</div>
                    <div class="payment-card-visual">
                        <div style="font-size: 0.75rem; opacity: 0.7;">💳 VISA</div>
                        <div class="card-number">4242 •••• •••• 4242</div>
                        <div class="card-details-row">
                            <div>
                                <div class="card-label">Titolare</div>
                                <div style="font-weight: 600;">DEMO USER</div>
                            </div>
                            <div>
                                <div class="card-label">Scadenza</div>
                                <div style="font-weight: 600;">12/28</div>
                            </div>
                            <div>
                                <div class="card-label">CVV</div>
                                <div style="font-weight: 600;">•••</div>
                            </div>
                        </div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )
            
            st.markdown("<div style='margin:12px 0;'></div>", unsafe_allow_html=True)
            
            # Payment form fields (editable)
            pay_col1, pay_col2 = st.columns(2)
            with pay_col1:
                st.text_input("Numero Carta", value="4242 4242 4242 4242", key="pay-card-num", max_chars=19, placeholder="0000 0000 0000 0000")
            with pay_col2:
                st.text_input("Titolare", value=active_username.upper(), key="pay-card-holder", placeholder="NOME COGNOME")
            
            pay_col3, pay_col4 = st.columns(2)
            with pay_col3:
                st.text_input("Scadenza (MM/AA)", value="12/28", key="pay-card-exp", max_chars=5, placeholder="MM/AA")
            with pay_col4:
                st.text_input("CVV", value="123", type="password", key="pay-card-cvv", max_chars=4, placeholder="***")
            
            st.caption("🔒 Ambiente sandbox — nessun addebito reale verrà effettuato.")
            st.markdown("<div style='margin:8px 0;'></div>", unsafe_allow_html=True)
            
            col_cancel_pay, col_confirm_pay = st.columns(2)
            with col_cancel_pay:
                if st.button("❌ Annulla", key="btn-cancel-payment", use_container_width=True):
                    st.session_state["payment_sandbox_open"] = False
                    st.rerun()
            with col_confirm_pay:
                confirmed = st.button("✅ Conferma Pagamento", key="btn-confirm-payment", use_container_width=True, type="primary")
            
            if confirmed:
                auto_ticket_id = generate_ticket_id()
                seat_info = {"section": section}
                if row is not None:
                    seat_info["row"] = str(row)
                if seat is not None:
                    seat_info["seat"] = str(seat)

                try:
                    with st.spinner("Elaborazione pagamento e registrazione biglietto..."):
                        ticket = purchase_ticket(
                            event_id=prepared_event_id,
                            user_id=active_user_id,
                            ticket_id=auto_ticket_id,
                            seat_info=seat_info,
                        )
                except ApiClientError as error:
                    st.error(str(error))
                    return

                st.session_state["payment_sandbox_open"] = False
                st.success("🎉 Pagamento elaborato e biglietto acquistato con successo!")
                st.balloons()
                st.session_state["last_ticket_id"] = str(ticket.get("_id", auto_ticket_id))
                st.session_state.pop("ticket_event_id", None)
                st.session_state.pop("ticket_event_title", None)
                st.session_state.pop("selected_sector", None)
                render_ticket_summary(ticket)
                
                # Add a button to go back to events
                if st.button("🎶 Torna agli Eventi", key="btn-back-to-events-after-purchase", use_container_width=True):
                    st.session_state["_nav_to"] = "events"
                    st.rerun()
                return


def render_ticket_summary(ticket: dict) -> None:
    with st.container(border=True):
        col_id, col_status = st.columns([3, 1])
        with col_id:
            st.markdown(f"**🎫 Biglietto**")
            st.caption(str(ticket.get("_id", "—")))
        with col_status:
            t_status = str(ticket.get("status", "—"))
            st.markdown(ticket_status_pill_html(t_status), unsafe_allow_html=True)

        col1, col2, col3 = st.columns(3)
        col1.metric("💺 Posto", format_seat(ticket.get("seat_info", {})))
        col2.metric("💰 Prezzo", format_price(ticket.get("price", {})))
        col3.metric("📅 Acquistato", format_date_human(str(ticket.get("purchased_at") or "")))


def render_ticket_history() -> None:
    active_user_id = get_active_user_id()
    active_username = st.session_state.get("active_username", active_user_id)
    saved_limit = int(st.session_state.get("ticket_history_limit", 10))

    st.markdown(f"Storico biglietti di **{active_username}**")

    with st.form("ticket-history-form"):
        col_limit, col_submit = st.columns([1, 1])
        with col_limit:
            limit = st.number_input("Risultati da mostrare", min_value=1, max_value=50, value=saved_limit, step=1)
        with col_submit:
            st.markdown("<div style='margin-top:28px;'></div>", unsafe_allow_html=True)
            submitted = st.form_submit_button("📋 Carica storico", use_container_width=True)

    if submitted:
        st.session_state["ticket_history_limit"] = int(limit)

    current_limit = int(st.session_state.get("ticket_history_limit", 10))

    try:
        with st.spinner("Caricamento storico biglietti..."):
            tickets = list_user_tickets(active_user_id, limit=current_limit)
    except ApiClientError as error:
        st.error(str(error))
        return

    if not tickets:
        render_empty_state("🎫", "Nessun biglietto acquistato", "Acquista il tuo primo biglietto dalla sezione Eventi!")
        return

    st.markdown(f"**{len(tickets)}** biglietti trovati")
    st.markdown("<div style='margin:8px 0;'></div>", unsafe_allow_html=True)

    for ticket in tickets:
        render_ticket_history_card(ticket)


def render_ticket_history_card(ticket: dict) -> None:
    event = ticket.get("event", {}) if isinstance(ticket.get("event"), dict) else {}
    venue = ticket.get("venue", {}) if isinstance(ticket.get("venue"), dict) else {}
    ticket_id = str(ticket.get("_id", "—"))
    event_title = str(event.get("title") or ticket.get("event_id") or "Evento non disponibile")
    t_status = str(ticket.get("status", "—"))

    with st.container(border=True):
        col_info, col_status = st.columns([4, 1])
        with col_info:
            st.markdown(f'<div class="event-card-title">{event_title}</div>', unsafe_allow_html=True)
        with col_status:
            st.markdown(ticket_status_pill_html(t_status), unsafe_allow_html=True)

        info_parts = []
        event_date = event.get("date")
        if event_date:
            info_parts.append(f"📅 {format_date_human(str(event_date))}")

        venue_name = venue.get("name")
        venue_city = get_nested_value(venue, ["address", "city"])
        location_parts = []
        if venue_city != "—":
            location_parts.append(venue_city)
        if venue_name:
            location_parts.append(str(venue_name))
        if location_parts:
            info_parts.append(f"📍 {' — '.join(location_parts)}")

        seat_str = format_seat(ticket.get("seat_info", {}))
        if seat_str != "—":
            info_parts.append(f"💺 {seat_str}")

        price_str = format_price(ticket.get("price", {}))
        if price_str != "—":
            info_parts.append(f"💰 {price_str}")

        for part in info_parts:
            st.markdown(f'<div class="event-card-info">{part}</div>', unsafe_allow_html=True)

        st.caption(f"ID: {ticket_id}")


# ─────────────────────────────────────────────
# Admin Page
# ─────────────────────────────────────────────

def _load_admin_events_list() -> list[dict]:
    """Load all events for the admin dropdown. Cached per session."""
    if "admin_events_cache" not in st.session_state:
        try:
            events = list_events(limit=50)
            st.session_state["admin_events_cache"] = events
        except ApiClientError:
            st.session_state["admin_events_cache"] = []
    return st.session_state.get("admin_events_cache", [])


def _invalidate_admin_cache() -> None:
    """Clear the admin events cache so next render fetches fresh data."""
    st.session_state.pop("admin_events_cache", None)


def render_admin_page() -> None:
    role = get_active_user_role()
    if role != "admin":
        render_top_header("⚙️ Pannello Admin")
        st.warning("⚠️ Accesso riservato agli amministratori. Seleziona un utente admin dalla sidebar.")
        return

    render_top_header("⚙️ Pannello Admin")
    st.markdown(
        "<div style='font-size: 1.1rem; opacity: 0.8; margin-top: -15px; margin-bottom: 20px;'>"
        "Gestisci eventi, locandine e stato del sistema</div>",
        unsafe_allow_html=True
    )

    # ── Event selector (by name) ──
    events_list = _load_admin_events_list()
    if not events_list:
        render_empty_state("📋", "Nessun evento disponibile", "Non ci sono eventi da gestire nel database.")
        return

    event_options = {f"{get_event_title(e)}  ·  {get_event_status(e).upper()}  ({e.get('_id', '')})": e.get("_id", "") for e in events_list}
    option_labels = list(event_options.keys())

    # Try to pre-select the previously selected event
    saved_admin_eid = st.session_state.get("admin_selected_event_id", "")
    default_idx = 0
    if saved_admin_eid:
        for idx, label in enumerate(option_labels):
            if saved_admin_eid in label:
                default_idx = idx
                break

    render_section_label("Seleziona Evento")
    selected_label = st.selectbox(
        "Cerca evento per nome",
        options=option_labels,
        index=default_idx,
        label_visibility="collapsed",
        key="admin-event-selector",
    )
    selected_event_id = event_options.get(selected_label, "")
    st.session_state["admin_selected_event_id"] = selected_event_id

    if not selected_event_id:
        return

    # Load full event details
    try:
        event_detail = get_event_details(selected_event_id)
    except ApiClientError as error:
        st.error(f"Errore nel caricamento dell'evento: {error}")
        return

    st.markdown("<div style='margin:16px 0;'></div>", unsafe_allow_html=True)

    # ── Event Dashboard Card ──
    with st.container(border=True):
        poster_url = get_event_poster_url(event_detail)
        title = get_event_title(event_detail)
        status = get_event_status(event_detail)

        col_poster, col_info = st.columns([1, 2], gap="large")

        with col_poster:
            if poster_url:
                st.markdown(
                    f"""<div style="border-radius: 12px; overflow: hidden; box-shadow: 0 4px 16px rgba(139,92,246,0.12); aspect-ratio: 16/9; background-color: #1a1a28;">
                        <img src="{poster_url}" style="width: 100%; height: 100%; object-fit: cover; display: block;" />
                    </div>""",
                    unsafe_allow_html=True
                )
            else:
                st.markdown(
                    """<div style="height: 180px; background: linear-gradient(135deg, #2E1A47, #1E1233); border-radius: 12px; display: flex; align-items: center; justify-content: center;">
                        <span style="font-size: 48px;">🎵</span>
                    </div>""",
                    unsafe_allow_html=True
                )

        with col_info:
            st.markdown(
                f"<h3 style='margin: 0 0 8px 0; font-size: 1.5rem; font-weight: 700; color: #FAFAFA;'>{title}</h3>",
                unsafe_allow_html=True
            )
            st.markdown(f"<div style='margin-bottom: 12px;'>{status_pill_html(status)}</div>", unsafe_allow_html=True)

            artists = get_event_artists(event_detail)
            if artists:
                st.markdown(f"🎤 **Artisti:** {artists}")

            m1, m2, m3 = st.columns(3)
            m1.metric("📅 Data", format_date_human(str(event_detail.get("date") or "")))
            m2.metric("🎫 Disponibili", str(event_detail.get("available_tickets", "—")))
            m3.metric("📍 Città", get_event_city(event_detail))

            st.caption(f"ID: `{selected_event_id}`")

    st.markdown("<div style='margin:16px 0;'></div>", unsafe_allow_html=True)

    # ── Action Tabs ──
    tab_status, tab_poster, tab_delete = st.tabs([
        "📊 Modifica Stato",
        "🖼️ Gestisci Locandina",
        "🗑️ Elimina Evento",
    ])

    with tab_status:
        _render_admin_status_tab(selected_event_id, event_detail)

    with tab_poster:
        _render_admin_poster_tab(selected_event_id, event_detail)

    with tab_delete:
        _render_admin_delete_tab(selected_event_id, event_detail)


def _render_admin_status_tab(event_id: str, event: dict) -> None:
    """Render the status update tab with visual clickable status buttons."""
    current_status = get_event_status(event)

    st.markdown("#### Stato attuale")
    st.markdown(f"<div style='margin-bottom: 16px;'>{status_pill_html(current_status)}</div>", unsafe_allow_html=True)

    st.markdown("#### Seleziona nuovo stato (clicca per aggiornare)")

    cols = st.columns(len(EVENT_STATUSES))
    selected_status = None
    for i, s_key in enumerate(EVENT_STATUSES):
        s_config = STATUS_CONFIG[s_key]
        is_current = (s_key == current_status)
        btn_label = f"{s_config['icon']} {s_config['label']}"
        
        # Primary style for the active status
        btn_type = "primary" if is_current else "secondary"
        
        with cols[i]:
            if st.button(
                btn_label, 
                key=f"status-btn-{s_key}", 
                type=btn_type, 
                use_container_width=True,
                help=f"Imposta lo stato dell'evento a: {s_config['label']}"
            ):
                selected_status = s_key

    # Custom styles to make buttons feel more premium
    st.markdown(
        """
        <style>
        div[data-testid="column"] button {
            height: 55px !important;
            white-space: normal !important;
            word-wrap: break-word !important;
            font-size: 0.85rem !important;
            font-weight: 700 !important;
            border-radius: 10px !important;
        }
        </style>
        """,
        unsafe_allow_html=True
    )

    if selected_status:
        if selected_status == current_status:
            st.info(f"L'evento è già nello stato **{STATUS_CONFIG[selected_status]['label']}**.")
            return

        admin_user_id = get_active_user_id()
        try:
            with st.spinner("Aggiornamento stato evento..."):
                updated = update_event_status(event_id=event_id, admin_user_id=admin_user_id, status=selected_status)
        except ApiClientError as error:
            st.error(str(error))
            return

        st.success(f"✅ Stato aggiornato a **{STATUS_CONFIG.get(selected_status, {}).get('label', selected_status)}**!")
        st.session_state["admin_updated_event"] = updated
        _invalidate_admin_cache()
        st.rerun()

    # Navigate to detail button
    st.markdown("<div style='margin:16px 0;'></div>", unsafe_allow_html=True)
    if st.button("🔍 Apri dettaglio evento", key="admin-status-open-detail", use_container_width=True):
        st.session_state["selected_event_id"] = event_id
        st.session_state["_nav_to"] = "events"
        st.rerun()


def _render_admin_poster_tab(event_id: str, event: dict) -> None:
    """Render the poster management tab with preview."""
    poster_url = get_event_poster_url(event)

    st.markdown("#### Locandina attuale")
    if poster_url:
        st.image(poster_url, caption=get_event_title(event), use_container_width=True)
    else:
        st.info("🖼️ Nessuna locandina personalizzata impostata. Viene usata l'immagine di default.")

    st.markdown("<div style='margin:16px 0;'></div>", unsafe_allow_html=True)
    st.markdown("#### Modifica locandina")

    with st.form("admin-poster-form"):
        new_poster_url = st.text_input(
            "URL nuova locandina",
            placeholder="https://example.com/poster.jpg",
            help="Inserisci l'URL completo dell'immagine da usare come locandina."
        )

        col_update, col_remove = st.columns(2)
        with col_update:
            submitted_update = st.form_submit_button("🖼️ Aggiorna locandina", use_container_width=True)
        with col_remove:
            submitted_remove = st.form_submit_button("🗑️ Rimuovi locandina", use_container_width=True)

    if submitted_update:
        url_clean = (new_poster_url or "").strip()
        if not url_clean:
            st.error("URL locandina obbligatorio per l'aggiornamento.")
            return
        if not url_clean.lower().startswith(("http://", "https://")):
            st.error("L'URL della locandina deve essere un collegamento web valido (deve iniziare con http:// o https://).")
            return

        try:
            with st.spinner("Aggiornamento locandina..."):
                updated = update_event_poster(event_id=event_id, poster_url=url_clean)
        except ApiClientError as error:
            st.error(str(error))
            return

        st.success("✅ Locandina aggiornata!")
        _invalidate_admin_cache()
        new_poster = get_event_poster_url(updated)
        if new_poster:
            st.image(new_poster, caption="Nuova locandina", use_container_width=True)

        if st.button("🔍 Apri dettaglio evento", key="admin-poster-open-detail", use_container_width=True):
            st.session_state["selected_event_id"] = event_id
            st.session_state["_nav_to"] = "events"
            st.rerun()

    elif submitted_remove:
        try:
            with st.spinner("Rimozione locandina..."):
                update_event_poster(event_id=event_id, poster_url=None)
        except ApiClientError as error:
            st.error(str(error))
            return

        st.success("✅ Locandina rimossa. Verrà usata l'immagine di default.")
        _invalidate_admin_cache()


def _render_admin_delete_tab(event_id: str, event: dict) -> None:
    """Render the event deletion tab with danger zone styling."""
    title = get_event_title(event)

    st.markdown(
        f'<div class="danger-zone">'
        f'<strong>⚠️ Zona pericolosa</strong><br>'
        f'<span style="font-size:0.85rem; color:rgba(255,255,255,0.5);">'
        f'Stai per eliminare <strong>{title}</strong>. L\'eliminazione è irreversibile. '
        f'Tutti i biglietti associati verranno annullati e gli utenti riceveranno una notifica.</span>'
        f'</div>',
        unsafe_allow_html=True,
    )

    st.markdown("<div style='margin:12px 0;'></div>", unsafe_allow_html=True)

    with st.form("admin-delete-form"):
        st.markdown(f"**Evento:** {title}")
        st.caption(f"ID: `{event_id}`")
        confirm = st.checkbox("Confermo di voler eliminare definitivamente questo evento.")
        submitted = st.form_submit_button("💥 Elimina Evento", use_container_width=True)

    if submitted:
        if not confirm:
            st.error("Devi confermare l'eliminazione selezionando la casella.")
            return

        active_uid = get_active_user_id()
        try:
            with st.spinner("Eliminazione evento in corso..."):
                res = delete_admin_event(event_id, active_uid)
                notified = res.get("notified_users", 0)
                st.success(f"✅ Evento eliminato. {notified} biglietti annullati e notifiche inviate.")
                _invalidate_admin_cache()
                if st.session_state.get("selected_event_id") == event_id:
                    st.session_state["selected_event_id"] = ""
                st.session_state.pop("admin_selected_event_id", None)
        except ApiClientError as error:
            st.error(str(error))


# ─────────────────────────────────────────────
# Notifications Page
# ─────────────────────────────────────────────

def render_notifications_page() -> None:
    render_top_header("🔔 Notifiche")
    st.markdown(
        "<div style='font-size: 1.1rem; opacity: 0.8; margin-top: -15px; margin-bottom: 20px;'>"
        "Rimani aggiornato sui tuoi eventi</div>",
        unsafe_allow_html=True
    )

    active_uid = get_active_user_id()

    try:
        with st.spinner("Caricamento notifiche..."):
            notif_res = list_user_notifications(active_uid)
            notifications = notif_res.get("notifications", [])
            unread_count = notif_res.get("unread_count", 0)
    except ApiClientError as error:
        st.error(f"Errore nel caricamento delle notifiche: {error}")
        return

    if unread_count > 0:
        st.info(f"📬 Hai **{unread_count}** {'notifica non letta' if unread_count == 1 else 'notifiche non lette'}.")
    elif notifications:
        st.success("✅ Tutte le notifiche sono state lette!")

    if not notifications:
        render_empty_state("🔔", "Nessuna notifica", "Le notifiche appariranno qui quando ci saranno aggiornamenti.")
        return

    for notif in notifications:
        is_unread = not notif.get("read", False)
        notif_type = str(notif.get("type", ""))
        type_config = NOTIF_TYPE_CONFIG.get(notif_type, {"icon": "ℹ️", "label": notif_type.replace("event_", "Evento ").title()})

        border_class = "notif-unread" if is_unread else "notif-read"

        with st.container(border=True):
            cols = st.columns([5, 1])
            with cols[0]:
                prefix = "🟢 " if is_unread else ""
                st.markdown(
                    f"**{prefix}{type_config['icon']} {type_config['label']}**",
                )
                st.write(notif.get("message", "—"))
                st.caption(f"🕐 {format_relative_time(str(notif.get('created_at', '')))}")
            with cols[1]:
                if is_unread:
                    st.markdown("<div style='margin-top:12px;'></div>", unsafe_allow_html=True)
                    if st.button("👁️ Letta", key=f"read-{notif.get('_id')}", use_container_width=True):
                        try:
                            mark_notification_read(active_uid, notif["_id"])
                            st.rerun()
                        except ApiClientError as error:
                            st.error(str(error))


# ─────────────────────────────────────────────
# Login / Register Page
# ─────────────────────────────────────────────

def render_login_register_page() -> None:
    st.markdown("<div style='margin-top: 40px;'></div>", unsafe_allow_html=True)
    
    cols = st.columns([1, 2, 1])
    with cols[1]:
        st.markdown(
            '<div class="login-header" style="text-align: center; margin-bottom: 24px;">'
            '<span style="font-size: 3.5rem;">🎵</span>'
            '<h2 style="margin-top: 10px; margin-bottom: 5px;">MusicEvent Manager</h2>'
            '<p style="color: rgba(255,255,255,0.5); font-size: 0.9rem;">Accedi per esplorare concerti e gestire i tuoi biglietti</p>'
            '</div>',
            unsafe_allow_html=True
        )
        
        tab_login, tab_register = st.tabs(["🔑 Accedi", "📝 Registrati"])
        
        with tab_login:
            with st.form("login-form", clear_on_submit=False):
                username = st.text_input("Username", placeholder="Es. alfio")
                password = st.text_input("Password", type="password", placeholder="Inserisci la tua password")
                submitted = st.form_submit_button("Accedi", use_container_width=True)
                
            if submitted:
                username = username.strip()
                password = password.strip()
                if not username or not password:
                    st.error("Inserisci sia l'username che la password.")
                else:
                    try:
                        user = login_user(username, password)
                        if user and "_id" in user:
                            st.session_state["logged_in"] = True
                            st.session_state["active_user_id"] = user["_id"]
                            st.session_state["active_username"] = user.get("username", username)
                            st.session_state["active_user_role"] = user.get("role", "user")
                            refresh_active_user_favorites()
                            st.success(f"Accesso effettuato! Benvenuto, {st.session_state['active_username']}.")
                            st.rerun()
                        else:
                            st.error("Credenziali non valide.")
                    except ApiClientError as error:
                        st.error(f"Errore di accesso: {error}")
                        
        with tab_register:
            with st.form("register-form", clear_on_submit=False):
                new_username = st.text_input("Username", placeholder="Es. mario_rossi")
                new_email = st.text_input("Email", placeholder="Es. mario.rossi@example.com")
                new_password = st.text_input("Password", type="password", placeholder="Crea una password")
                confirm_password = st.text_input("Conferma Password", type="password", placeholder="Ripeti la password")
                role = st.selectbox("Ruolo desiderato", ["user", "admin"], format_func=lambda x: "👤 Utente normale" if x == "user" else "🔑 Amministratore")
                submitted_reg = st.form_submit_button("Registrati", use_container_width=True)
                
            if submitted_reg:
                new_username = new_username.strip()
                new_email = new_email.strip()
                new_password = new_password.strip()
                confirm_password = confirm_password.strip()
                
                if not new_username or not new_email or not new_password or not confirm_password:
                    st.error("Tutti i campi sono obbligatori.")
                elif new_password != confirm_password:
                    st.error("Le password non coincidono.")
                elif "@" not in new_email or "." not in new_email:
                    st.error("Inserisci un indirizzo email valido.")
                else:
                    user_id = f"user_{new_username.lower()}"
                    try:
                        res = register_user(user_id, new_username, new_email, new_password, role)
                        if res and "_id" in res:
                            st.session_state["logged_in"] = True
                            st.session_state["active_user_id"] = res["_id"]
                            st.session_state["active_username"] = res.get("username", new_username)
                            st.session_state["active_user_role"] = res.get("role", "user")
                            refresh_active_user_favorites()
                            st.success("Registrazione completata con successo! Benvenuto.")
                            st.rerun()
                        else:
                            st.error("Errore durante la registrazione.")
                    except ApiClientError as error:
                        st.error(f"Errore: {error}")


# ─────────────────────────────────────────────
# Main
# ─────────────────────────────────────────────

def main() -> None:
    configure_page()
    
    # Enforce authentication
    if not st.session_state.get("logged_in", False):
        render_login_register_page()
        return

    # Check for programmatic redirect
    if st.session_state.get("_nav_to"):
        st.session_state["active_page"] = st.session_state.pop("_nav_to")

    # If active_page is not set, default to dashboard
    if "active_page" not in st.session_state:
        st.session_state["active_page"] = "dashboard"

    # Render sidebar to maintain radio button state
    render_sidebar()

    # Load favorites on first run
    if "active_user_favorites" not in st.session_state:
        refresh_active_user_favorites()

    page = st.session_state.get("active_page", "dashboard")

    if page == "dashboard":
        render_dashboard()
    elif page == "events":
        render_events_page()
    elif page == "favorites":
        render_favorites_page()
    elif page == "venues":
        render_venues_page()
    elif page == "tickets":
        render_tickets_page()
    elif page == "admin":
        render_admin_page()
    elif page == "notifications":
        render_notifications_page()


if __name__ == "__main__":
    main()