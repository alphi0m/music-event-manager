import streamlit as st

try:
    from frontend.api_client import ApiClientError, get_api_base_url, get_health, list_events
except ModuleNotFoundError:
    from api_client import ApiClientError, get_api_base_url, get_health, list_events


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


def get_nested_value(data: dict, path: list[str], default: str = "-") -> str:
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
        return "-"

    names = [artist.get("name") for artist in artists if isinstance(artist, dict) and artist.get("name")]
    return ", ".join(names) if names else "-"


def get_event_status(event: dict) -> str:
    return str(event.get("status") or "sconosciuto")


def get_event_city(event: dict) -> str:
    return get_nested_value(event, ["venue", "address", "city"])


def get_event_venue(event: dict) -> str:
    return get_nested_value(event, ["venue", "name"])


def render_event_card(event: dict) -> None:
    event_id = str(event.get("_id", ""))
    title = get_event_title(event)
    status = get_event_status(event)

    with st.container(border=True):
        header, status_col = st.columns([4, 1])
        with header:
            st.subheader(title)
        with status_col:
            st.caption("Stato")
            st.code(status, language="text")

        col_date, col_city, col_venue, col_tickets = st.columns(4)
        col_date.metric("Data", str(event.get("date") or "-"))
        col_city.metric("Citta", get_event_city(event))
        col_venue.metric("Venue", get_event_venue(event))
        col_tickets.metric("Ticket", str(event.get("available_tickets", "-")))

        artists = get_event_artists(event)
        if artists != "-":
            st.caption(f"Artisti: {artists}")

        action_col, id_col = st.columns([1, 3])
        with action_col:
            if st.button("Apri dettaglio", key=f"event-detail-{event_id}", disabled=not event_id):
                st.session_state["selected_event_id"] = event_id
                st.info("Evento selezionato. Il dettaglio completo sara implementato nella prossima issue.")
        with id_col:
            if event_id:
                st.code(event_id, language="text")


def render_events_page() -> None:
    st.header("Eventi")

    saved_city = st.session_state.get("events_city", "")
    saved_limit = int(st.session_state.get("events_limit", 10))

    with st.form("events-filter-form"):
        city, limit, submit = st.columns([2, 1, 1])
        with city:
            city_filter = st.text_input("Citta", value=saved_city, placeholder="Milano")
        with limit:
            result_limit = st.number_input("Limite", min_value=1, max_value=50, value=saved_limit, step=1)
        with submit:
            st.write("")
            st.write("")
            submitted = st.form_submit_button("Cerca")

    if submitted:
        st.session_state["events_city"] = city_filter.strip()
        st.session_state["events_limit"] = int(result_limit)

    current_city = st.session_state.get("events_city", "")
    current_limit = int(st.session_state.get("events_limit", 10))

    try:
        with st.spinner("Caricamento eventi..."):
            events = list_events(limit=current_limit, city=current_city or None)
    except ApiClientError as error:
        st.error(str(error))
        return

    if not events:
        st.info("Nessun evento trovato con i filtri selezionati.")
        return

    st.caption(f"Risultati: {len(events)}")
    if current_city:
        st.caption(f"Filtro citta: {current_city}")

    for event in events:
        render_event_card(event)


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
