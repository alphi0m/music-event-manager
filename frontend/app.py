import streamlit as st

from frontend.api_client import ApiClientError, get_api_base_url, get_health


PAGES = {
    "Dashboard": "dashboard",
    "Eventi": "events",
    "Venue vicine": "venues",
    "Ticket utente": "tickets",
    "Admin": "admin",
}


def configure_page() -> None:
    st.set_page_config(
        page_title="MusicEvent Manager",
        layout="wide",
        initial_sidebar_state="expanded",
    )


def render_sidebar() -> str:
    with st.sidebar:
        st.title("MusicEvent Manager")
        selected_page = st.radio("Navigazione", list(PAGES.keys()), label_visibility="collapsed")
        st.divider()
        st.caption("Backend Flask")
        st.code(get_api_base_url(), language="text")

    return PAGES[selected_page]


def render_status_badge(label: str, value: str) -> None:
    st.metric(label, value)


def render_backend_status() -> None:
    st.subheader("Stato backend")

    try:
        health = get_health()
    except ApiClientError as error:
        st.error(str(error))
        return

    database = health.get("database", {})
    col_status, col_database = st.columns(2)
    with col_status:
        render_status_badge("API", health.get("status", "sconosciuto"))
    with col_database:
        render_status_badge("Database", database.get("status", "sconosciuto"))

    if database.get("name"):
        st.caption(f"Database: `{database['name']}`")


def render_dashboard() -> None:
    st.header("Dashboard")
    st.write("Base frontend Streamlit per consultare eventi, venue, ticket e funzioni admin.")

    col_events, col_venues, col_tickets, col_admin = st.columns(4)
    col_events.info("Eventi")
    col_venues.info("Venue vicine")
    col_tickets.info("Ticket utente")
    col_admin.info("Admin")

    render_backend_status()


def render_placeholder(title: str, description: str, endpoints: list[str]) -> None:
    st.header(title)
    st.write(description)

    st.subheader("Endpoint previsti")
    for endpoint in endpoints:
        st.code(endpoint, language="text")

    st.info("Schermata predisposta per la prossima issue frontend.")


def render_events_page() -> None:
    render_placeholder(
        "Eventi",
        "Lista eventi con filtri principali.",
        [
            "GET /api/events?limit=10",
            "GET /api/events?city=Milano&limit=5",
            "GET /api/events/<event_id>",
        ],
    )


def render_venues_page() -> None:
    render_placeholder(
        "Venue vicine",
        "Ricerca venue tramite coordinate e distanza massima.",
        ["GET /api/venues/nearby?lng=9.19&lat=45.46&max_distance=50000&limit=10"],
    )


def render_tickets_page() -> None:
    render_placeholder(
        "Ticket utente",
        "Acquisto ticket e storico dei ticket di un utente demo.",
        [
            "POST /api/tickets/purchase",
            "GET /api/tickets/<ticket_id>",
            "GET /api/users/<user_id>/tickets?limit=10",
        ],
    )


def render_admin_page() -> None:
    render_placeholder(
        "Admin",
        "Pannello demo per aggiornare lo stato di un evento.",
        ["PATCH /api/admin/events/<event_id>/status"],
    )


def main() -> None:
    configure_page()
    page = render_sidebar()

    if page == "dashboard":
        render_dashboard()
    elif page == "events":
        render_events_page()
    elif page == "venues":
        render_venues_page()
    elif page == "tickets":
        render_tickets_page()
    elif page == "admin":
        render_admin_page()


if __name__ == "__main__":
    main()
