import streamlit as st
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
html, body, .stApp, .stApp * {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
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

/* Charts background */
[data-testid="stArrowVegaLiteChart"] {
    background-color: transparent !important;
}

/* Map container */
[data-testid="stDeckGlJsonChart"] iframe {
    border-radius: 14px !important;
}

/* === Hide default elements === */
#MainMenu { visibility: hidden; }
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

/* === Buttons === */
.stButton > button {
    background: linear-gradient(135deg, #8B5CF6 0%, #A855F7 50%, #EC4899 100%) !important;
    color: white !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    padding: 0.5rem 1.2rem !important;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
    box-shadow: 0 4px 15px rgba(139, 92, 246, 0.25) !important;
    letter-spacing: 0.3px !important;
}

.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 25px rgba(139, 92, 246, 0.4) !important;
}

.stButton > button:active {
    transform: translateY(0) !important;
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
    margin: 2px;
}

.danger-zone {
    border: 1px solid rgba(239, 68, 68, 0.2) !important;
    border-radius: 12px;
    padding: 16px;
    background: rgba(239, 68, 68, 0.04);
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


def render_altair_bar_chart(df, x_col: str, y_col: str, title_x: str, title_y: str, color_hex: str = "#8B5CF6", tooltip_titles: dict = None) -> None:
    """Render a beautiful, theme-matching bar chart using Altair."""
    import altair as alt
    
    if tooltip_titles is None:
        tooltip_titles = {x_col: title_x, y_col: title_y}
    
    tooltip_list = []
    for col, title in tooltip_titles.items():
        if col in df.columns:
            if "€" in col or col == "Fatturato":
                tooltip_list.append(alt.Tooltip(f"{col}:Q", format=",.2f", title=title))
            elif df[col].dtype in ['float64', 'int64']:
                tooltip_list.append(alt.Tooltip(f"{col}:Q", title=title))
            else:
                tooltip_list.append(alt.Tooltip(f"{col}:N", title=title))
                
    chart = alt.Chart(df).mark_bar(
        color=color_hex,
        cornerRadiusTopLeft=6,
        cornerRadiusTopRight=6
    ).encode(
        x=alt.X(f"{x_col}:N", sort="-y", title=title_x, axis=alt.Axis(labelAngle=-45, labelOverlap="parity", labelLimit=120, labelColor="#a1a1aa", titleColor="#ffffff")),
        y=alt.Y(f"{y_col}:Q", title=title_y, axis=alt.Axis(labelColor="#a1a1aa", titleColor="#ffffff", gridColor="rgba(255, 255, 255, 0.08)")),
        tooltip=tooltip_list
    ).properties(
        height=320
    ).configure_view(
        strokeWidth=0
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
        return poster_url
    images = event.get("images")
    if not isinstance(images, list) or not images:
        return None
    for img in images:
        if isinstance(img, dict) and img.get("ratio") == "16_9" and img.get("url"):
            return str(img["url"])
    for img in images:
        if isinstance(img, dict) and img.get("url"):
            return str(img["url"])
    return None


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

def render_sidebar() -> str:
    active_uid = st.session_state.get("active_user_id", "user_demo_001")
    unread_count = 0
    try:
        notif_res = list_user_notifications(active_uid)
        unread_count = notif_res.get("unread_count", 0)
    except Exception:
        pass

    role = st.session_state.get("active_user_role", "user")

    sidebar_pages = {
        "🏠  Dashboard": "dashboard",
        "🎶  Eventi": "events",
        "❤️  Preferiti": "favorites",
        "📍  Venue vicine": "venues",
        "🎫  I miei Ticket": "tickets",
    }
    if role == "admin":
        sidebar_pages["⚙️  Admin"] = "admin"

    notif_label = f"🔔  Notifiche ({unread_count})" if unread_count > 0 else "🔔  Notifiche"
    sidebar_pages[notif_label] = "notifications"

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
        selected_page = st.radio("Navigazione", list(sidebar_pages.keys()), label_visibility="collapsed")

        # Logout button
        st.markdown("<div style='margin-top:40px;'></div>", unsafe_allow_html=True)
        if st.button("🚪 Esci", key="logout-btn", use_container_width=True):
            st.session_state["logged_in"] = False
            st.session_state["active_user_id"] = None
            st.session_state["active_username"] = None
            st.session_state["active_user_role"] = None
            st.session_state["active_user_favorites"] = []
            st.rerun()

    return sidebar_pages[selected_page]


# ─────────────────────────────────────────────
# Dashboard
# ─────────────────────────────────────────────

def render_dashboard() -> None:
    user_id = st.session_state.get("active_user_id", "user_demo_001")
    user_role = st.session_state.get("active_user_role", "admin")
    username = st.session_state.get("active_username", "alfio")

    render_hero(
        f"Benvenuto, {username} 👋",
        "Pannello di controllo amministratore" if user_role == "admin" else "Il tuo spazio musicale personale",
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

    total_tickets = sum(item.get("tickets_sold", 0) for item in events_data)
    total_revenue = sum(item.get("revenue", 0.0) for item in events_data)

    # KPI Cards
    col1, col2, col3 = st.columns(3)
    with col1:
        render_kpi_card("💰", f"€ {total_revenue:,.2f}", "Fatturato Totale")
    with col2:
        render_kpi_card("🎫", f"{total_tickets}", "Biglietti Venduti")
    with col3:
        render_kpi_card("🎪", f"{len(events_data)}", "Eventi Attivi")

    st.markdown("<div style='margin:24px 0;'></div>", unsafe_allow_html=True)

    # Charts and tables
    tab_events, tab_venues, tab_artists = st.tabs([
        "📅 Vendite per Evento",
        "📍 Vendite per Venue",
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
            total_t = df_events["Ticket Venduti"].sum() or 1
            total_r = df_events["Fatturato (€)"].sum() or 1
            df_events["Quota Biglietti (%)"] = df_events["Ticket Venduti"] / total_t
            df_events["Quota Fatturato (%)"] = df_events["Fatturato (€)"] / total_r
            
            st.markdown("##### 📈 Biglietti Venduti per Evento")
            render_altair_bar_chart(df_events, "Titolo Evento", "Ticket Venduti", "Evento", "Biglietti Venduti", "#8B5CF6")
            
            st.markdown("<div style='margin:20px 0;'></div>", unsafe_allow_html=True)
            st.markdown("##### 📋 Riepilogo Dati Eventi")
            
            st.dataframe(
                df_events[["Titolo Evento", "Ticket Venduti", "Quota Biglietti (%)", "Fatturato (€)", "Quota Fatturato (%)"]],
                column_config={
                    "Titolo Evento": st.column_config.TextColumn("Evento", help="Titolo dell'evento"),
                    "Ticket Venduti": st.column_config.NumberColumn("Biglietti Venduti", format="%d 🎫"),
                    "Quota Biglietti (%)": st.column_config.ProgressColumn(
                        "Quota Biglietti",
                        help="Percentuale di biglietti venduti rispetto al totale",
                        format="%.1f%%", min_value=0.0, max_value=1.0
                    ),
                    "Fatturato (€)": st.column_config.NumberColumn("Fatturato", format="€ %,.2f"),
                    "Quota Fatturato (%)": st.column_config.ProgressColumn(
                        "Quota Fatturato",
                        help="Percentuale di fatturato rispetto al totale",
                        format="%.1f%%", min_value=0.0, max_value=1.0
                    )
                },
                use_container_width=True,
                hide_index=True
            )
        else:
            render_empty_state("📊", "Nessuna vendita registrata", "I dati appariranno qui quando ci saranno vendite.")

    with tab_venues:
        if venues_data:
            import pandas as pd
            df_venues = pd.DataFrame(venues_data)
            df_venues = df_venues.rename(columns={
                "venue_name": "Nome Venue",
                "city": "Città",
                "tickets_sold": "Ticket Venduti",
                "revenue": "Fatturato (€)"
            })
            
            total_t = df_venues["Ticket Venduti"].sum() or 1
            total_r = df_venues["Fatturato (€)"].sum() or 1
            df_venues["Quota Biglietti (%)"] = df_venues["Ticket Venduti"] / total_t
            df_venues["Quota Fatturato (%)"] = df_venues["Fatturato (€)"] / total_r
            
            st.markdown("##### 📈 Biglietti Venduti per Venue")
            render_altair_bar_chart(df_venues, "Nome Venue", "Ticket Venduti", "Venue", "Biglietti Venduti", "#EC4899")
            
            st.markdown("<div style='margin:20px 0;'></div>", unsafe_allow_html=True)
            st.markdown("##### 📋 Riepilogo Dati Venue")
            
            st.dataframe(
                df_venues[["Nome Venue", "Città", "Ticket Venduti", "Quota Biglietti (%)", "Fatturato (€)", "Quota Fatturato (%)"]],
                column_config={
                    "Nome Venue": st.column_config.TextColumn("Venue"),
                    "Città": st.column_config.TextColumn("Città"),
                    "Ticket Venduti": st.column_config.NumberColumn("Biglietti Venduti", format="%d 🎫"),
                    "Quota Biglietti (%)": st.column_config.ProgressColumn(
                        "Quota Biglietti", format="%.1f%%", min_value=0.0, max_value=1.0
                    ),
                    "Fatturato (€)": st.column_config.NumberColumn("Fatturato", format="€ %,.2f"),
                    "Quota Fatturato (%)": st.column_config.ProgressColumn(
                        "Quota Fatturato", format="%.1f%%", min_value=0.0, max_value=1.0
                    )
                },
                use_container_width=True,
                hide_index=True
            )
        else:
            render_empty_state("📍", "Nessuna vendita per venue", "I dati appariranno qui quando ci saranno vendite.")

    with tab_artists:
        if artists_data:
            import pandas as pd
            df_artists = pd.DataFrame(artists_data)
            df_artists = df_artists.rename(columns={
                "artist_name": "Nome Artista",
                "tickets_sold": "Ticket Venduti",
                "revenue": "Fatturato (€)"
            })
            
            total_t = df_artists["Ticket Venduti"].sum() or 1
            total_r = df_artists["Fatturato (€)"].sum() or 1
            df_artists["Quota Biglietti (%)"] = df_artists["Ticket Venduti"] / total_t
            df_artists["Quota Fatturato (%)"] = df_artists["Fatturato (€)"] / total_r
            
            st.markdown("##### 📈 Biglietti Venduti per Artista")
            render_altair_bar_chart(df_artists, "Nome Artista", "Ticket Venduti", "Artista", "Biglietti Venduti", "#8B5CF6")
            
            st.markdown("<div style='margin:20px 0;'></div>", unsafe_allow_html=True)
            st.markdown("##### 📋 Riepilogo Dati Artisti")
            
            st.dataframe(
                df_artists[["Nome Artista", "Ticket Venduti", "Quota Biglietti (%)", "Fatturato (€)", "Quota Fatturato (%)"]],
                column_config={
                    "Nome Artista": st.column_config.TextColumn("Artista"),
                    "Ticket Venduti": st.column_config.NumberColumn("Biglietti Venduti", format="%d 🎫"),
                    "Quota Biglietti (%)": st.column_config.ProgressColumn(
                        "Quota Biglietti", format="%.1f%%", min_value=0.0, max_value=1.0
                    ),
                    "Fatturato (€)": st.column_config.NumberColumn("Fatturato", format="€ %,.2f"),
                    "Quota Fatturato (%)": st.column_config.ProgressColumn(
                        "Quota Fatturato", format="%.1f%%", min_value=0.0, max_value=1.0
                    )
                },
                use_container_width=True,
                hide_index=True
            )
        else:
            render_empty_state("🎸", "Nessuna vendita per artista", "I dati appariranno qui quando ci saranno vendite.")


def _render_user_dashboard(user_id: str) -> None:
    try:
        with st.spinner("Caricamento del tuo profilo musicale..."):
            stats = get_user_stats(user_id)
    except ApiClientError as error:
        st.error(f"Errore nel caricamento del tuo profilo: {error}")
        return

    genres_data = stats.get("genres", [])
    artists_data = stats.get("artists", [])

    if not genres_data and not artists_data:
        render_empty_state(
            "🎵",
            "Il tuo viaggio musicale inizia qui!",
            "Acquista il tuo primo biglietto per scoprire le tue statistiche personalizzate.",
        )
        st.markdown("<div style='margin:8px 0;'></div>", unsafe_allow_html=True)
        col_cta = st.columns([1, 2, 1])[1]
        with col_cta:
            if st.button("🎶 Esplora gli Eventi", use_container_width=True):
                st.session_state["_nav_to"] = "events"
                st.rerun()
        return

    col_g, col_a = st.columns(2)

    with col_g:
        st.markdown("#### 🎵 I tuoi Generi Preferiti")
        if genres_data:
            import pandas as pd
            df = pd.DataFrame(genres_data)
            df = df.rename(columns={"count": "Ticket Acquistati", "genre": "Genere"})
            render_altair_bar_chart(df, "Genere", "Ticket Acquistati", "Genere", "Biglietti Acquistati", "#EC4899")
        else:
            render_empty_state("🎵", "Nessun genere registrato")

    with col_a:
        st.markdown("#### 🎸 I tuoi Artisti Più Seguiti")
        if artists_data:
            import pandas as pd
            df = pd.DataFrame(artists_data)
            df = df.rename(columns={"count": "Ticket Acquistati", "name": "Artista"})
            render_altair_bar_chart(df, "Artista", "Ticket Acquistati", "Artista", "Biglietti Acquistati", "#8B5CF6")
        else:
            render_empty_state("🎸", "Nessun artista registrato")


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

    render_hero("🎶 Eventi", "Scopri i migliori eventi musicali")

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
    default_date_val = []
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

    has_active_filters = (
        current_city or current_artist or current_genre != "Tutti" or current_date_from or current_date_to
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
            st.markdown("Filtri attivi: " + " · ".join(badges))
        with cols[1]:
            if st.button("✕ Resetta", use_container_width=True):
                st.session_state["events_city"] = ""
                st.session_state["events_artist"] = ""
                st.session_state["events_genre"] = "Tutti"
                st.session_state["events_date_from"] = None
                st.session_state["events_date_to"] = None
                st.session_state["events_limit"] = 10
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
    if st.button("← Torna alla lista"):
        st.session_state.pop("selected_event_id", None)
        st.rerun()

    try:
        with st.spinner("Caricamento dettaglio evento..."):
            event = get_event_details(event_id)
    except ApiClientError as error:
        if error.status_code == 404:
            st.error("Evento non trovato.")
        else:
            st.error(str(error))
        return

    title = get_event_title(event)
    status = get_event_status(event)
    poster_url = get_event_poster_url(event)

    # Hero with poster
    if poster_url:
        st.image(poster_url, use_container_width=True)

    # Title and status
    col_t, col_s = st.columns([4, 1])
    with col_t:
        render_hero(title)
    with col_s:
        st.markdown(f"<div style='margin-top:12px;'>{status_pill_html(status)}</div>", unsafe_allow_html=True)

    # Key info
    col_date, col_genre, col_tickets = st.columns(3)
    col_date.metric("📅 Data", format_date_human(str(event.get("date") or "")))
    col_genre.metric("🎵 Genere", str(event.get("genre") or "—"))
    col_tickets.metric("🎫 Disponibili", str(event.get("available_tickets", "—")))

    # Favorite
    render_favorite_toggle(event_id, key_suffix="detail")

    # Buyability notice
    if is_event_buyable(event):
        st.success("✅ Questo evento è acquistabile!")
    elif status.lower() in {"offsale", "cancelled"}:
        st.warning("⚠️ Questo evento non è attualmente acquistabile.")

    st.divider()

    # Venue section
    st.markdown("#### 📍 Venue")
    venue_col, city_col = st.columns(2)
    with venue_col:
        st.markdown(f"**{get_event_venue(event)}**")
    with city_col:
        st.markdown(f"📍 {get_event_city(event)}")
    st.caption(get_event_address(event))

    st.divider()

    # Artists
    st.markdown("#### 🎤 Artisti")
    render_artist_details(event)

    st.divider()

    # Purchase section
    st.markdown("#### 🎫 Acquista")
    if is_event_buyable(event):
        if st.button("🎫 Acquista Biglietto", use_container_width=True):
            st.session_state["ticket_event_id"] = event_id
            st.session_state["ticket_event_title"] = title
            st.success("Evento selezionato! Vai alla sezione **I miei Ticket** per completare l'acquisto.")
    else:
        st.info("Il biglietto non può essere acquistato per lo stato corrente dell'evento.")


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

    render_hero("❤️ I tuoi Preferiti", f"Gli eventi salvati da {username}")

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
    render_hero("📍 Venue vicine", "Trova i locali più vicini a te con query geospaziali")

    saved_lng = float(st.session_state.get("venues_lng", 9.19))
    saved_lat = float(st.session_state.get("venues_lat", 45.46))
    saved_distance = int(st.session_state.get("venues_max_distance", 50000))
    saved_limit = int(st.session_state.get("venues_limit", 10))

    # City presets
    st.markdown("**Città rapide:**")
    preset_cols = st.columns(len(CITY_PRESETS))
    for i, (city_name, (lng, lat)) in enumerate(CITY_PRESETS.items()):
        with preset_cols[i]:
            if st.button(f"📍 {city_name}", key=f"preset-{city_name}", use_container_width=True):
                st.session_state["venues_lng"] = lng
                st.session_state["venues_lat"] = lat
                st.rerun()

    st.markdown("<div style='margin:12px 0;'></div>", unsafe_allow_html=True)

    # Search form
    with st.form("nearby-venues-form"):
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            longitude = st.number_input("Longitudine", min_value=-180.0, max_value=180.0, value=saved_lng, step=0.01, format="%.4f")
        with col2:
            latitude = st.number_input("Latitudine", min_value=-90.0, max_value=90.0, value=saved_lat, step=0.01, format="%.4f")
        with col3:
            max_distance = st.number_input(
                "Distanza massima (m)",
                min_value=1,
                max_value=100000,
                value=saved_distance,
                step=1000,
            )
        with col4:
            limit = st.number_input("Risultati", min_value=1, max_value=50, value=saved_limit, step=1)

        submitted = st.form_submit_button("🔍 Cerca venue", use_container_width=True)

    if submitted:
        st.session_state["venues_lng"] = float(longitude)
        st.session_state["venues_lat"] = float(latitude)
        st.session_state["venues_max_distance"] = int(max_distance)
        st.session_state["venues_limit"] = int(limit)

    current_lng = float(st.session_state.get("venues_lng", 9.19))
    current_lat = float(st.session_state.get("venues_lat", 45.46))
    current_distance = int(st.session_state.get("venues_max_distance", 50000))
    current_limit = int(st.session_state.get("venues_limit", 10))

    try:
        with st.spinner("Ricerca venue vicine..."):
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
        render_empty_state("📍", "Nessuna venue trovata", "Prova ad aumentare la distanza di ricerca o cambiare posizione.")
        return

    st.markdown(f"**{len(venues)}** venue trovate entro **{format_distance(current_distance)}**")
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

        with st.container(border=True):
            col_name, col_dist = st.columns([4, 1])
            with col_name:
                st.markdown(f'<div class="event-card-title">{venue.get("name", "Venue senza nome")}</div>', unsafe_allow_html=True)
            with col_dist:
                if venue.get("distance") is not None:
                    st.markdown(
                        f'<span class="venue-distance-badge">📏 {format_distance(venue["distance"])}</span>',
                        unsafe_allow_html=True,
                    )

            info_parts = []
            city = get_nested_value(venue, ["address", "city"])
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


# ─────────────────────────────────────────────
# Tickets Page
# ─────────────────────────────────────────────

def render_tickets_page() -> None:
    render_hero("🎫 I miei Ticket", "Acquista biglietti e consulta il tuo storico")

    purchase_tab, history_tab = st.tabs(["🛒 Acquista", "📋 Storico"])

    with purchase_tab:
        render_ticket_purchase_form()

    with history_tab:
        render_ticket_history()


def render_ticket_purchase_form() -> None:
    prepared_event_id = st.session_state.get("ticket_event_id", "")
    prepared_event_title = st.session_state.get("ticket_event_title", "")
    active_user_id = get_active_user_id()
    active_username = st.session_state.get("active_username", active_user_id)

    if prepared_event_title:
        st.info(f"🎶 Stai acquistando un biglietto per: **{prepared_event_title}**")

    with st.form("ticket-purchase-form"):
        st.markdown("#### 📍 Dettagli Posto")

        event_id = st.text_input(
            "Evento",
            value=str(prepared_event_id),
            placeholder="Seleziona un evento dalla pagina Eventi",
            help="ID dell'evento per il quale acquistare il biglietto",
        )

        seat_col_1, seat_col_2, seat_col_3 = st.columns(3)
        with seat_col_1:
            section = st.text_input("🪑 Sezione", value="A")
        with seat_col_2:
            row = st.text_input("📐 Fila", value="1")
        with seat_col_3:
            seat = st.text_input("💺 Posto", value="20")

        st.caption(f"Acquisto come: **{active_username}**")

        submitted = st.form_submit_button("🎫 Acquista Biglietto", use_container_width=True)

    if not submitted:
        return

    event_id_clean = (event_id or "").strip()
    section_clean = (section or "").strip()
    row_clean = (row or "").strip()
    seat_clean = (seat or "").strip()

    if not event_id_clean:
        st.error("Seleziona prima un evento dalla pagina Eventi.")
        return

    missing = []
    if not section_clean:
        missing.append("Sezione")
    if not row_clean:
        missing.append("Fila")
    if not seat_clean:
        missing.append("Posto")

    if missing:
        st.error(f"Campi obbligatori mancanti: {', '.join(missing)}")
        return

    # Auto-generate ticket ID
    auto_ticket_id = generate_ticket_id()
    seat_info = {"section": section_clean, "row": row_clean, "seat": seat_clean}

    try:
        with st.spinner("Acquisto biglietto in corso..."):
            ticket = purchase_ticket(
                event_id=event_id_clean,
                user_id=active_user_id,
                ticket_id=auto_ticket_id,
                seat_info=seat_info,
            )
    except ApiClientError as error:
        st.error(str(error))
        return

    st.success("🎉 Biglietto acquistato con successo!")
    st.session_state["last_ticket_id"] = str(ticket.get("_id", auto_ticket_id))
    st.session_state.pop("ticket_event_id", None)
    st.session_state.pop("ticket_event_title", None)
    render_ticket_summary(ticket)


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

def render_admin_page() -> None:
    role = get_active_user_role()
    if role != "admin":
        render_hero("⚙️ Pannello Admin")
        st.warning("⚠️ Accesso riservato agli amministratori. Seleziona un utente admin dalla sidebar.")
        return

    render_hero("⚙️ Pannello Admin", "Gestisci eventi, locandine e stato del sistema")

    status_tab, poster_tab, delete_tab = st.tabs([
        "📊 Stato Evento",
        "🖼️ Locandina",
        "🗑️ Elimina Evento",
    ])

    with status_tab:
        render_admin_event_status_form()
        updated_event = st.session_state.get("admin_updated_event")
        if isinstance(updated_event, dict):
            st.markdown("<div style='margin:16px 0;'></div>", unsafe_allow_html=True)
            st.markdown("#### Ultimo aggiornamento")
            render_admin_event_summary(updated_event)

    with poster_tab:
        render_admin_event_poster_form()

    with delete_tab:
        render_admin_event_delete_form()


def render_admin_event_status_form() -> None:
    saved_event_id = str(st.session_state.get("admin_event_id", st.session_state.get("selected_event_id", "")))
    saved_status = str(st.session_state.get("admin_status", "offsale"))
    status_index = EVENT_STATUSES.index(saved_status) if saved_status in EVENT_STATUSES else 1

    with st.form("admin-event-status-form"):
        col_event, col_status = st.columns([3, 1])
        with col_event:
            event_id = st.text_input("ID Evento", value=saved_event_id, placeholder="Z59rmIYnyZae6")
        with col_status:
            status = st.selectbox("Nuovo stato", EVENT_STATUSES, index=status_index)

        submitted = st.form_submit_button("📊 Aggiorna stato", use_container_width=True)

    if not submitted:
        return

    event_id = event_id.strip()
    admin_user_id = get_active_user_id()

    if not event_id:
        st.error("Inserisci l'ID dell'evento.")
        return

    try:
        with st.spinner("Aggiornamento stato evento..."):
            event = update_event_status(event_id=event_id, admin_user_id=admin_user_id, status=status)
    except ApiClientError as error:
        st.error(str(error))
        return

    st.success("✅ Stato evento aggiornato!")
    st.session_state["admin_event_id"] = event_id
    st.session_state["admin_status"] = status
    st.session_state["admin_updated_event"] = event
    st.session_state["selected_event_id"] = event_id
    render_admin_event_summary(event)


def render_admin_event_poster_form() -> None:
    saved_event_id = str(st.session_state.get("poster_event_id", st.session_state.get("selected_event_id", "")))

    with st.form("admin-event-poster-form"):
        event_id = st.text_input("ID Evento", value=saved_event_id, placeholder="Z59rmIYnyZae6")
        poster_url = st.text_input("URL Locandina", placeholder="https://example.com/poster.jpg")
        st.caption("Lascia vuoto l'URL e premi Rimuovi per eliminare la locandina personalizzata.")

        col_update, col_remove = st.columns(2)
        with col_update:
            submitted_update = st.form_submit_button("🖼️ Aggiorna locandina")
        with col_remove:
            submitted_remove = st.form_submit_button("🗑️ Rimuovi locandina")

    if not submitted_update and not submitted_remove:
        return

    event_id = event_id.strip()
    if not event_id:
        st.error("Inserisci l'ID dell'evento.")
        return

    if submitted_update:
        poster_url = poster_url.strip()
        if not poster_url:
            st.error("URL locandina obbligatorio per l'aggiornamento.")
            return

        try:
            with st.spinner("Aggiornamento locandina..."):
                event = update_event_poster(event_id=event_id, poster_url=poster_url)
        except ApiClientError as error:
            st.error(str(error))
            return

        st.success("✅ Locandina aggiornata!")
        st.session_state["poster_event_id"] = event_id

        poster_display = get_event_poster_url(event)
        if poster_display:
            st.image(poster_display, caption=get_event_title(event), use_container_width=True)

    elif submitted_remove:
        try:
            with st.spinner("Rimozione locandina..."):
                update_event_poster(event_id=event_id, poster_url=None)
        except ApiClientError as error:
            st.error(str(error))
            return

        st.success("✅ Locandina rimossa. Verrà usata l'immagine di default.")
        st.session_state["poster_event_id"] = event_id


def render_admin_event_delete_form() -> None:
    st.markdown(
        '<div class="danger-zone">'
        '<strong>⚠️ Zona pericolosa</strong><br>'
        '<span style="font-size:0.85rem; color:rgba(255,255,255,0.5);">'
        'L\'eliminazione è irreversibile. Tutti i biglietti associati verranno annullati '
        'e gli utenti riceveranno una notifica.</span>'
        '</div>',
        unsafe_allow_html=True,
    )

    st.markdown("<div style='margin:12px 0;'></div>", unsafe_allow_html=True)

    saved_event_id = str(st.session_state.get("selected_event_id", ""))

    with st.form("admin-event-delete-form"):
        event_id = st.text_input("ID Evento da eliminare", value=saved_event_id, placeholder="Z59rmIYnyZae6")
        confirm = st.checkbox("Confermo di voler eliminare definitivamente questo evento.")
        submitted = st.form_submit_button("💥 Elimina Evento", use_container_width=True)

    if submitted:
        event_id = event_id.strip()
        if not event_id:
            st.error("Inserisci l'ID dell'evento.")
            return
        if not confirm:
            st.error("Devi confermare l'eliminazione selezionando la casella.")
            return

        active_uid = get_active_user_id()
        try:
            with st.spinner("Eliminazione evento in corso..."):
                res = delete_admin_event(event_id, active_uid)
                notified = res.get("notified_users", 0)
                st.success(f"✅ Evento eliminato. {notified} biglietti annullati e notifiche inviate.")
                if st.session_state.get("selected_event_id") == event_id:
                    st.session_state["selected_event_id"] = ""
        except ApiClientError as error:
            st.error(str(error))


def render_admin_event_summary(event: dict) -> None:
    title = get_event_title(event)
    event_id = str(event.get("_id", "—"))
    status = get_event_status(event)

    with st.container(border=True):
        col_t, col_s = st.columns([4, 1])
        with col_t:
            st.markdown(f"**{title}**")
            st.caption(event_id)
        with col_s:
            st.markdown(status_pill_html(status), unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        col1.metric("📅 Data", format_date_human(str(event.get("date") or "")))
        col2.metric("🎫 Disponibili", str(event.get("available_tickets", "—")))

        if st.button("🔍 Apri dettaglio", key=f"admin-open-event-{event_id}", disabled=event_id == "—"):
            st.session_state["selected_event_id"] = event_id
            st.rerun()


# ─────────────────────────────────────────────
# Notifications Page
# ─────────────────────────────────────────────

def render_notifications_page() -> None:
    render_hero("🔔 Notifiche", "Rimani aggiornato sui tuoi eventi")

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

    page = render_sidebar()

    # Load favorites on first run
    if "active_user_favorites" not in st.session_state:
        refresh_active_user_favorites()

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