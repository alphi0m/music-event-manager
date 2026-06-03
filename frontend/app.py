import streamlit as st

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
    )


PAGES = {
    "Dashboard": "dashboard",
    "Eventi": "events",
    "Preferiti": "favorites",
    "Venue vicine": "venues",
    "Ticket utente": "tickets",
    "Admin": "admin",
}

EVENT_STATUSES = ["onsale", "offsale", "cancelled", "postponed", "rescheduled"]


def configure_page() -> None:
    st.set_page_config(
        page_title="MusicEvent Manager",
        layout="wide",
        initial_sidebar_state="expanded",
    )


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


def render_sidebar() -> str:
    active_uid = st.session_state.get("active_user_id", "user_demo_001")
    unread_count = 0
    try:
        notif_res = list_user_notifications(active_uid)
        unread_count = notif_res.get("unread_count", 0)
    except Exception:
        pass

    sidebar_pages = {
        "Dashboard": "dashboard",
        "Eventi": "events",
        "Preferiti": "favorites",
        "Venue vicine": "venues",
        "Ticket utente": "tickets",
    }
    role = st.session_state.get("active_user_role", "user")
    if role == "admin":
        sidebar_pages["Admin"] = "admin"
        
    notif_label = f"Notifiche ({unread_count}) 🔔" if unread_count > 0 else "Notifiche 🔔"
    sidebar_pages[notif_label] = "notifications"

    with st.sidebar:
        st.title("MusicEvent Manager")

        # --- Demo session switcher ---
        st.subheader("Sessione demo")
        try:
            users = list_users(limit=50)
        except ApiClientError:
            users = []

        if users:
            user_options = {
                f"{u.get('username', u['_id'])} ({u.get('role', 'user')})": u
                for u in users
                if isinstance(u, dict) and u.get("_id")
            }
            option_labels = list(user_options.keys())

            # Find current selection index
            current_id = get_active_user_id()
            current_index = 0
            for i, label in enumerate(option_labels):
                if user_options[label]["_id"] == current_id:
                    current_index = i
                    break

            selected_label = st.selectbox(
                "Utente attivo",
                option_labels,
                index=current_index,
                key="session_user_select",
            )

            selected_user = user_options[selected_label]
            new_user_id = selected_user["_id"]

            # Update session state when user changes
            if new_user_id != st.session_state.get("active_user_id"):
                st.session_state["active_user_id"] = new_user_id
                st.session_state["active_user_role"] = selected_user.get("role", "user")
                st.session_state["active_username"] = selected_user.get("username", new_user_id)
                refresh_active_user_favorites()
                st.rerun()

            # Ensure state is set on first load
            if "active_user_id" not in st.session_state:
                st.session_state["active_user_id"] = new_user_id
                st.session_state["active_user_role"] = selected_user.get("role", "user")
                st.session_state["active_username"] = selected_user.get("username", new_user_id)
                refresh_active_user_favorites()

            role_badge = "🔑 Admin" if role == "admin" else "👤 User"
            st.caption(f"{role_badge} — `{get_active_user_id()}`")
        else:
            st.warning("Impossibile caricare la lista utenti.")
            st.session_state.setdefault("active_user_id", "user_demo_001")
            st.session_state.setdefault("active_user_role", "admin")
            st.session_state.setdefault("active_username", "alfio")

        st.divider()

        # --- Navigation ---
        selected_page = st.radio("Navigazione", list(sidebar_pages.keys()), label_visibility="collapsed")
        st.divider()

        st.caption("Backend Flask")
        st.code(get_api_base_url(), language="text")

    return sidebar_pages[selected_page]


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
    
    user_id = st.session_state.get("active_user_id", "user_demo_001")
    user_role = st.session_state.get("active_user_role", "admin")
    username = st.session_state.get("active_username", "alfio")
    
    st.markdown(f"Benvenuto, **{username}**! Ruolo attivo: `{user_role.upper()}`")
    st.divider()

    if user_role == "admin":
        st.subheader("📊 Statistiche di Vendita Globali (Admin)")
        
        try:
            with st.spinner("Caricamento statistiche vendite..."):
                stats = get_admin_sales_stats(user_id)
        except ApiClientError as error:
            st.error(f"Errore nel caricamento delle statistiche: {error}")
            return

        events_data = stats.get("events", [])
        venues_data = stats.get("venues", [])
        artists_data = stats.get("artists", [])

        # Calculate KPIs
        total_tickets = sum(item.get("tickets_sold", 0) for item in events_data)
        total_revenue = sum(item.get("revenue", 0.0) for item in events_data)

        kpi_col1, kpi_col2 = st.columns(2)
        with kpi_col1:
            st.metric("Fatturato Totale", f"€ {total_revenue:,.2f}")
        with kpi_col2:
            st.metric("Ticket Venduti", f"{total_tickets} biglietti")

        st.divider()

        # Tables / Graphs
        tab_events, tab_venues, tab_artists = st.tabs([
            "📅 Vendite per Evento", 
            "📍 Vendite per Venue", 
            "🎸 Vendite per Artista"
        ])

        with tab_events:
            if events_data:
                import pandas as pd
                df_events = pd.DataFrame(events_data)
                df_events.columns = ["Fatturato (€)", "Ticket Venduti", "ID Evento", "Titolo Evento"]
                df_events = df_events[["Titolo Evento", "Ticket Venduti", "Fatturato (€)", "ID Evento"]]
                st.dataframe(df_events, use_container_width=True, hide_index=True)
            else:
                st.info("Nessuna vendita registrata per gli eventi.")

        with tab_venues:
            if venues_data:
                import pandas as pd
                df_venues = pd.DataFrame(venues_data)
                df_venues.columns = ["Fatturato (€)", "Ticket Venduti", "Città", "Nome Venue", "ID Venue"]
                df_venues = df_venues[["Nome Venue", "Città", "Ticket Venduti", "Fatturato (€)", "ID Venue"]]
                st.dataframe(df_venues, use_container_width=True, hide_index=True)
            else:
                st.info("Nessuna vendita registrata per le venue.")

        with tab_artists:
            if artists_data:
                import pandas as pd
                df_artists = pd.DataFrame(artists_data)
                df_artists.columns = ["Fatturato (€)", "Ticket Venduti", "Nome Artista"]
                df_artists = df_artists[["Nome Artista", "Ticket Venduti", "Fatturato (€)"]]
                st.dataframe(df_artists, use_container_width=True, hide_index=True)
            else:
                st.info("Nessuna vendita registrata per gli artisti.")

    else:
        st.subheader("🎵 Il Tuo Profilo Musicale (User)")
        
        try:
            with st.spinner("Caricamento del tuo profilo musicale..."):
                stats = get_user_stats(user_id)
        except ApiClientError as error:
            st.error(f"Errore nel caricamento del tuo profilo: {error}")
            return

        genres_data = stats.get("genres", [])
        artists_data = stats.get("artists", [])

        if not genres_data and not artists_data:
            st.info("Non hai ancora acquistato biglietti. Acquista il tuo primo biglietto per visualizzare qui le tue statistiche personalizzate!")
            st.write("Clicca su **Eventi** nel menu laterale per iniziare!")
        else:
            col_g, col_a = st.columns(2)

            with col_g:
                st.write("#### 🎵 Generi Preferiti")
                if genres_data:
                    import pandas as pd
                    df_genres = pd.DataFrame(genres_data)
                    df_genres.columns = ["Ticket Acquistati", "Genere"]
                    st.bar_chart(df_genres.set_index("Genere"))
                else:
                    st.info("Nessun genere registrato.")

            with col_a:
                st.write("#### 🎸 Artisti Più Seguiti")
                if artists_data:
                    import pandas as pd
                    df_artists = pd.DataFrame(artists_data)
                    df_artists.columns = ["Ticket Acquistati", "Artista"]
                    st.bar_chart(df_artists.set_index("Artista"))
                else:
                    st.info("Nessun artista registrato.")

    st.divider()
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

    names = [str(artist.get("name")) for artist in artists if isinstance(artist, dict) and artist.get("name")]
    return ", ".join(names) if names else "-"


def get_event_status(event: dict) -> str:
    return str(event.get("status") or "sconosciuto")


def get_event_poster_url(event: dict) -> str | None:
    """Return the poster URL for the event.

    Prefers the dedicated poster_url field, then falls back to the
    first suitable image in the images array (16:9 ratio preferred).
    """
    poster_url = event.get("poster_url")
    if poster_url and isinstance(poster_url, str):
        return poster_url

    images = event.get("images")
    if not isinstance(images, list) or not images:
        return None

    # Prefer 16:9 ratio images
    for img in images:
        if isinstance(img, dict) and img.get("ratio") == "16_9" and img.get("url"):
            return str(img["url"])

    # Fallback to any image with a URL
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
        return "-"

    parts = [
        address.get("street") or address.get("line1"),
        address.get("postal_code"),
        address.get("city"),
        address.get("country"),
    ]
    clean_parts = [str(part) for part in parts if part]
    return ", ".join(clean_parts) if clean_parts else "-"


def format_address(address: dict) -> str:
    if not isinstance(address, dict):
        return "-"

    parts = [
        address.get("line1") or address.get("street"),
        address.get("postal_code"),
        address.get("city"),
        address.get("country"),
    ]
    clean_parts = [str(part) for part in parts if part]
    return ", ".join(clean_parts) if clean_parts else "-"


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
        return "-"

    amount = price.get("amount")
    currency = price.get("currency", "EUR")
    if amount is None:
        return "-"

    return f"{amount} {currency}"


def format_seat(seat_info: dict) -> str:
    if not isinstance(seat_info, dict):
        return "-"

    parts = [
        seat_info.get("section"),
        seat_info.get("row"),
        seat_info.get("seat"),
    ]
    clean_parts = [str(part) for part in parts if part]
    return " / ".join(clean_parts) if clean_parts else "-"


def get_available_tickets(event: dict) -> int | None:
    tickets = event.get("available_tickets")
    return tickets if isinstance(tickets, int) else None


def is_event_buyable(event: dict) -> bool:
    available_tickets = get_available_tickets(event)
    return get_event_status(event).lower() == "onsale" and (available_tickets is None or available_tickets > 0)


def render_favorite_toggle(event_id: str, key_suffix: str = "") -> None:
    """Render a heart toggle button for adding/removing an event from favorites."""
    if not event_id:
        return

    user_id = get_active_user_id()
    favorites = get_active_user_favorites()
    is_favorite = event_id in favorites

    button_label = "❤️ Nei preferiti" if is_favorite else "🤍 Aggiungi ai preferiti"
    button_key = f"fav-toggle-{event_id}-{key_suffix}"

    if st.button(button_label, key=button_key):
        try:
            if is_favorite:
                remove_favorite(user_id, event_id)
                st.toast("Rimosso dai preferiti.")
            else:
                add_favorite(user_id, event_id)
                st.toast("Aggiunto ai preferiti!")
            refresh_active_user_favorites()
            st.rerun()
        except ApiClientError as error:
            st.error(str(error))


def render_event_card(event: dict) -> None:
    event_id = str(event.get("_id", ""))
    title = get_event_title(event)
    status = get_event_status(event)
    poster_url = get_event_poster_url(event)

    with st.container(border=True):
        # Layout: poster thumbnail on the left, info on the right
        if poster_url:
            poster_col, info_col = st.columns([1, 3])
            with poster_col:
                st.image(poster_url, use_container_width=True)
            with info_col:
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
        else:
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

        action_col, fav_col, id_col = st.columns([1, 1, 2])
        with action_col:
            if st.button("Apri dettaglio", key=f"event-detail-{event_id}", disabled=not event_id):
                st.session_state["selected_event_id"] = event_id
                st.rerun()
        with fav_col:
            render_favorite_toggle(event_id, key_suffix="card")
        with id_col:
            if event_id:
                st.code(event_id, language="text")


def render_artist_details(event: dict) -> None:
    artists = event.get("artists")
    if not isinstance(artists, list) or not artists:
        st.info("Nessun artista associato a questo evento.")
        return

    for artist in artists:
        if not isinstance(artist, dict):
            continue

        with st.container(border=True):
            st.write(artist.get("name", "Artista senza nome"))
            genres = artist.get("genres")
            if isinstance(genres, list) and genres:
                st.caption(", ".join(str(genre) for genre in genres))


def render_event_detail(event_id: str) -> None:
    if st.button("Torna alla lista eventi"):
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

    st.header(title)
    st.caption(event_id)

    # Show poster at top of detail view
    if poster_url:
        st.image(poster_url, use_container_width=True)

    status_col, date_col, tickets_col, genre_col = st.columns(4)
    status_col.metric("Stato", status)
    date_col.metric("Data", str(event.get("date") or "-"))
    tickets_col.metric("Ticket disponibili", str(event.get("available_tickets", "-")))
    genre_col.metric("Genere", str(event.get("genre") or "-"))

    # Favorite toggle in detail view
    render_favorite_toggle(event_id, key_suffix="detail")

    if is_event_buyable(event):
        st.success("Evento acquistabile.")
    elif status.lower() in {"offsale", "cancelled"}:
        st.warning("Evento non acquistabile.")
    else:
        st.info("Stato evento da verificare.")

    st.subheader("Venue")
    venue_col, city_col = st.columns(2)
    venue_col.write(get_event_venue(event))
    city_col.write(get_event_city(event))
    st.caption(get_event_address(event))

    st.subheader("Artisti")
    render_artist_details(event)

    st.subheader("Acquisto")
    if is_event_buyable(event):
        if st.button("Prepara acquisto ticket"):
            st.session_state["ticket_event_id"] = event_id
            st.success("Evento salvato per il flusso ticket.")
    else:
        st.info("Il ticket non puo essere acquistato per lo stato corrente dell'evento.")


def render_events_page() -> None:
    import datetime

    st.header("Eventi")

    selected_event_id = st.session_state.get("selected_event_id")
    if selected_event_id:
        render_event_detail(str(selected_event_id))
        return

    # Recupera generi per il dropdown
    try:
        genres_data = list_event_genres()
        genres = ["Tutti"] + [g["_id"] for g in genres_data if g.get("_id")]
    except Exception:
        genres = ["Tutti"]

    saved_city = st.session_state.get("events_city", "")
    saved_artist = st.session_state.get("events_artist", "")
    saved_genre = st.session_state.get("events_genre", "Tutti")
    saved_limit = int(st.session_state.get("events_limit", 10))

    # Costruisci i valori di default delle date
    default_date_val = []
    if st.session_state.get("events_date_from"):
        try:
            d_from = datetime.datetime.fromisoformat(st.session_state["events_date_from"]).date()
            default_date_val.append(d_from)
        except ValueError:
            pass
    if st.session_state.get("events_date_to"):
        try:
            d_to = datetime.datetime.fromisoformat(st.session_state["events_date_to"]).date()
            default_date_val.append(d_to)
        except ValueError:
            pass

    with st.form("events-filter-form"):
        col_city, col_artist, col_genre = st.columns([1, 1, 1])
        with col_city:
            city_filter = st.text_input("Città", value=saved_city, placeholder="Milano, Roma...")
        with col_artist:
            artist_filter = st.text_input("Artista", value=saved_artist, placeholder="Coldplay, Muse...")
        with col_genre:
            default_index = 0
            if saved_genre in genres:
                default_index = genres.index(saved_genre)
            genre_filter = st.selectbox("Genere", options=genres, index=default_index)

        col_dates, col_limit, col_submit = st.columns([2, 1, 1])
        with col_dates:
            date_range = st.date_input(
                "Intervallo date",
                value=default_date_val,
                help="Seleziona una data di inizio e una di fine",
            )
        with col_limit:
            result_limit = st.number_input("Limite", min_value=1, max_value=50, value=saved_limit, step=1)
        with col_submit:
            st.write("")
            st.write("")
            submitted = st.form_submit_button("🔍 Cerca con Smart Finder", use_container_width=True)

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
                badges.append(f"📍 Città: **{current_city}**")
            if current_artist:
                badges.append(f"🎸 Artista: **{current_artist}**")
            if current_genre != "Tutti":
                badges.append(f"🎵 Genere: **{current_genre}**")
            if current_date_from:
                if current_date_to:
                    badges.append(f"📅 Date: **{current_date_from}** a **{current_date_to}**")
                else:
                    badges.append(f"📅 Da: **{current_date_from}**")
            st.markdown("Filtri attivi: " + " | ".join(badges))
        with cols[1]:
            if st.button("Resetta filtri 🗑️", use_container_width=True):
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
        st.info("Nessun evento trovato con i filtri selezionati.")
        return

    st.caption(f"Risultati trovati: {len(events)}")

    for event in events:
        render_event_card(event)


def render_favorites_page() -> None:
    st.header("Preferiti")

    user_id = get_active_user_id()
    username = st.session_state.get("active_username", user_id)
    st.write(f"Eventi preferiti di **{username}**.")

    try:
        with st.spinner("Caricamento preferiti..."):
            favorites = list_user_favorites(user_id, limit=50)
    except ApiClientError as error:
        st.error(str(error))
        return

    if not favorites:
        st.info("Nessun evento nei preferiti. Aggiungi eventi dalla pagina Eventi!")
        return

    st.caption(f"Preferiti: {len(favorites)}")

    for fav_event in favorites:
        fav_event_id = str(fav_event.get("_id", ""))
        title = get_event_title(fav_event)
        status = get_event_status(fav_event)

        with st.container(border=True):
            header, status_col = st.columns([4, 1])
            with header:
                st.subheader(title)
            with status_col:
                st.caption("Stato")
                st.code(status, language="text")

            col_date, col_city, col_venue, col_tickets = st.columns(4)
            col_date.metric("Data", str(fav_event.get("date") or "-"))
            col_city.metric("Citta", get_nested_value(fav_event, ["venue", "address", "city"]))
            col_venue.metric("Venue", get_nested_value(fav_event, ["venue", "name"]))
            col_tickets.metric("Ticket", str(fav_event.get("available_tickets", "-")))

            action_col, remove_col, id_col = st.columns([1, 1, 2])
            with action_col:
                if st.button("Apri dettaglio", key=f"fav-detail-{fav_event_id}", disabled=not fav_event_id):
                    st.session_state["selected_event_id"] = fav_event_id
                    st.session_state[st.session_state.get("_page_radio_key", "")] = "Eventi"
                    st.rerun()
            with remove_col:
                if st.button("❌ Rimuovi", key=f"fav-remove-{fav_event_id}", disabled=not fav_event_id):
                    try:
                        remove_favorite(user_id, fav_event_id)
                        refresh_active_user_favorites()
                        st.toast("Rimosso dai preferiti.")
                        st.rerun()
                    except ApiClientError as error:
                        st.error(str(error))
            with id_col:
                if fav_event_id:
                    st.code(fav_event_id, language="text")


def render_venues_page() -> None:
    st.header("Venue vicine")

    saved_lng = float(st.session_state.get("venues_lng", 9.19))
    saved_lat = float(st.session_state.get("venues_lat", 45.46))
    saved_distance = int(st.session_state.get("venues_max_distance", 50000))
    saved_limit = int(st.session_state.get("venues_limit", 10))

    with st.form("nearby-venues-form"):
        lng_col, lat_col, distance_col, limit_col = st.columns([1, 1, 1, 1])
        with lng_col:
            longitude = st.number_input("Longitudine", min_value=-180.0, max_value=180.0, value=saved_lng, step=0.01)
        with lat_col:
            latitude = st.number_input("Latitudine", min_value=-90.0, max_value=90.0, value=saved_lat, step=0.01)
        with distance_col:
            max_distance = st.number_input(
                "Distanza massima (m)",
                min_value=1,
                max_value=100000,
                value=saved_distance,
                step=1000,
            )
        with limit_col:
            limit = st.number_input("Limite", min_value=1, max_value=50, value=saved_limit, step=1)

        submitted = st.form_submit_button("Cerca venue")

    if submitted:
        st.session_state["venues_lng"] = float(longitude)
        st.session_state["venues_lat"] = float(latitude)
        st.session_state["venues_max_distance"] = int(max_distance)
        st.session_state["venues_limit"] = int(limit)

    current_lng = float(st.session_state.get("venues_lng", 9.19))
    current_lat = float(st.session_state.get("venues_lat", 45.46))
    current_distance = int(st.session_state.get("venues_max_distance", 50000))
    current_limit = int(st.session_state.get("venues_limit", 10))

    params_col, endpoint_col = st.columns([1, 2])
    with params_col:
        st.caption("Parametri ricerca")
        st.code(
            f"lng={current_lng}\nlat={current_lat}\nmax_distance={current_distance}\nlimit={current_limit}",
            language="text",
        )
    with endpoint_col:
        st.caption("Endpoint")
        st.code(
            "/api/venues/nearby?"
            f"lng={current_lng}&lat={current_lat}&max_distance={current_distance}&limit={current_limit}",
            language="text",
        )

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
        st.info("Nessuna venue trovata con i parametri selezionati.")
        return

    st.caption(f"Risultati: {len(venues)}")

    for venue in venues:
        venue_id = str(venue.get("_id", ""))
        venue_lng, venue_lat = get_coordinates(venue)

        with st.container(border=True):
            st.subheader(str(venue.get("name") or "Venue senza nome"))

            city_col, capacity_col, coords_col = st.columns(3)
            city_col.metric("Citta", get_nested_value(venue, ["address", "city"]))
            capacity_col.metric("Capacita", str(venue.get("capacity", "-")))
            if venue_lng is not None and venue_lat is not None:
                coords_col.metric("Coordinate", f"{venue_lng:.5f}, {venue_lat:.5f}")
            else:
                coords_col.metric("Coordinate", "-")

            st.caption(format_address(venue.get("address", {})))
            if venue.get("distance") is not None:
                st.caption(f"Distanza: {venue['distance']} m")
            if venue_id:
                st.code(venue_id, language="text")


def render_tickets_page() -> None:
    st.header("Ticket utente")

    purchase_tab, history_tab = st.tabs(["Acquisto", "Storico utente"])

    with purchase_tab:
        render_ticket_purchase_form()

    with history_tab:
        render_ticket_history()


def render_ticket_purchase_form() -> None:
    st.subheader("Acquisto ticket")

    prepared_event_id = st.session_state.get("ticket_event_id", "")
    active_user_id = get_active_user_id()

    with st.form("ticket-purchase-form"):
        event_id = st.text_input("Event ID", value=str(prepared_event_id), placeholder="Z59rmIYnyZae6")
        user_id = st.text_input("User ID", value=st.session_state.get("active_user_id", "user_demo_001"))
        ticket_id = st.text_input("Ticket ID", placeholder="ticket_demo_999")

        seat_col_1, seat_col_2, seat_col_3 = st.columns(3)
        with seat_col_1:
            section = st.text_input("Sezione", value="A")
        with seat_col_2:
            row = st.text_input("Fila", value="1")
        with seat_col_3:
            seat = st.text_input("Posto", value="20")

        submitted = st.form_submit_button("Acquista ticket")

    if not submitted:
        return

    required_values = {
        "event_id": (event_id or "").strip(),
        "user_id": (user_id or "").strip(),
        "ticket_id": (ticket_id or "").strip(),
        "section": (section or "").strip(),
        "row": (row or "").strip(),
        "seat": (seat or "").strip(),
    }
    missing_fields = [field for field, value in required_values.items() if not value]

    if missing_fields:
        st.error(f"Campi obbligatori mancanti: {', '.join(missing_fields)}")
        return

    seat_info = {
        "section": required_values["section"],
        "row": required_values["row"],
        "seat": required_values["seat"],
    }

    try:
        with st.spinner("Acquisto ticket in corso..."):
            ticket = purchase_ticket(
                event_id=required_values["event_id"],
                user_id=required_values["user_id"],
                ticket_id=required_values["ticket_id"],
                seat_info=seat_info,
            )
    except ApiClientError as error:
        st.error(str(error))
        return

    st.success("Ticket acquistato correttamente.")
    st.session_state["last_ticket_id"] = str(ticket.get("_id", required_values["ticket_id"]))
    st.session_state["ticket_history_user_id"] = required_values["user_id"]
    render_ticket_summary(ticket)


def render_ticket_summary(ticket: dict) -> None:
    ticket_id = str(ticket.get("_id", "-"))

    with st.container(border=True):
        st.subheader(ticket_id)
        status_col, event_col, seat_col, price_col = st.columns(4)
        status_col.metric("Stato", str(ticket.get("status", "-")))
        event_col.metric("Evento", str(ticket.get("event_id", "-")))
        seat_col.metric("Posto", format_seat(ticket.get("seat_info", {})))
        price_col.metric("Prezzo", format_price(ticket.get("price", {})))

        if ticket.get("purchased_at"):
            st.caption(f"Acquistato: {ticket['purchased_at']}")


def render_ticket_history() -> None:
    st.subheader("Storico ticket")

    saved_user_id = st.session_state.get("ticket_history_user_id", st.session_state.get("active_user_id", "user_demo_001"))
    saved_limit = int(st.session_state.get("ticket_history_limit", 10))

    with st.form("ticket-history-form"):
        user_col, limit_col, submit_col = st.columns([2, 1, 1])
        with user_col:
            user_id = st.text_input("User ID", value=str(saved_user_id), key="ticket-history-user-input")
        with limit_col:
            limit = st.number_input("Limite", min_value=1, max_value=50, value=saved_limit, step=1)
        with submit_col:
            st.write("")
            st.write("")
            submitted = st.form_submit_button("Carica storico")

    if submitted:
        st.session_state["ticket_history_user_id"] = user_id.strip()
        st.session_state["ticket_history_limit"] = int(limit)

    current_user_id = str(st.session_state.get("ticket_history_user_id", st.session_state.get("active_user_id", "user_demo_001"))).strip()
    current_limit = int(st.session_state.get("ticket_history_limit", 10))

    if not current_user_id:
        st.error("User ID obbligatorio.")
        return

    try:
        with st.spinner("Caricamento storico ticket..."):
            tickets = list_user_tickets(current_user_id, limit=current_limit)
    except ApiClientError as error:
        st.error(str(error))
        return

    if not tickets:
        st.info("Nessun ticket trovato per questo utente.")
        return

    st.caption(f"Ticket trovati: {len(tickets)}")
    for ticket in tickets:
        render_ticket_history_card(ticket)


def render_ticket_history_card(ticket: dict) -> None:
    event = ticket.get("event", {}) if isinstance(ticket.get("event"), dict) else {}
    venue = ticket.get("venue", {}) if isinstance(ticket.get("venue"), dict) else {}
    ticket_id = str(ticket.get("_id", "-"))

    with st.container(border=True):
        st.subheader(str(event.get("title") or ticket.get("event_id") or "Evento non disponibile"))

        status_col, date_col, venue_col, price_col = st.columns(4)
        status_col.metric("Ticket", str(ticket.get("status", "-")))
        date_col.metric("Data", str(event.get("date", "-")))
        venue_col.metric("Venue", str(venue.get("name", "-")))
        price_col.metric("Prezzo", format_price(ticket.get("price", {})))

        detail_col, seat_col = st.columns([1, 3])
        with detail_col:
            if st.button("Dettaglio ticket", key=f"ticket-detail-{ticket_id}", disabled=ticket_id == "-"):
                render_ticket_detail(ticket_id)
        with seat_col:
            city = get_nested_value(venue, ["address", "city"])
            st.caption(f"Posto: {format_seat(ticket.get('seat_info', {}))} | Citta: {city}")
            st.code(ticket_id, language="text")


def render_ticket_detail(ticket_id: str) -> None:
    try:
        with st.spinner("Caricamento dettaglio ticket..."):
            ticket = get_ticket_details(ticket_id)
    except ApiClientError as error:
        st.error(str(error))
        return

    st.session_state["last_ticket_id"] = ticket_id
    render_ticket_summary(ticket)


def render_admin_page() -> None:
    role = get_active_user_role()
    if role != "admin":
        st.header("Admin")
        st.warning("Accesso riservato agli amministratori. Seleziona un utente admin dalla sidebar.")
        return

    st.header("Admin")
    
    if st.session_state.get("active_user_role", "user") != "admin":
        st.error("Accesso negato. Privilegi di amministratore richiesti per accedere a questa sezione.")
        st.info("Usa lo switcher nella barra laterale per selezionare l'utente demo 'alfio' (admin).")
        return

    st.write("Pannello demo per aggiornare lo stato di un evento, la locandina ed eliminare eventi.")

    status_tab, poster_tab, delete_tab = st.tabs(["Stato evento", "Locandina evento", "Elimina evento"])

    with status_tab:
        render_admin_event_status_form()

        updated_event = st.session_state.get("admin_updated_event")
        if isinstance(updated_event, dict):
            st.subheader("Ultimo aggiornamento")
            render_admin_event_summary(updated_event)

    with poster_tab:
        render_admin_event_poster_form()

    with delete_tab:
        render_admin_event_delete_form()


def render_admin_event_delete_form() -> None:
    st.subheader("Elimina definitivamente un evento")
    st.warning("⚠️ ATTENZIONE: Questa azione è irreversibile. Eliminerà l'evento dal database, annullerà tutti i ticket ad esso associati e invierà una notifica a tutti gli utenti interessati.")

    saved_event_id = str(st.session_state.get("selected_event_id", ""))

    with st.form("admin-event-delete-form"):
        event_id = st.text_input("Event ID da eliminare", value=saved_event_id, placeholder="Z59rmIYnyZae6")
        confirm = st.checkbox("Confermo di voler eliminare definitivamente questo evento e annullare tutti i biglietti collegati.")
        submitted = st.form_submit_button("💥 ELIMINA EVENTO", use_container_width=True)

    if submitted:
        event_id = event_id.strip()
        if not event_id:
            st.error("Inserisci l'Event ID.")
            return
        if not confirm:
            st.error("Devi selezionare la casella di conferma prima di procedere.")
            return

        active_uid = st.session_state.get("active_user_id", "user_demo_001")
        try:
            with st.spinner("Eliminazione evento in corso..."):
                res = delete_admin_event(event_id, active_uid)
                st.success(f"Evento {event_id} eliminato con successo. Annullati in cascata {res.get('notified_users', 0)} ticket e inviate le notifiche.")
                # Clear selected event if deleted
                if st.session_state.get("selected_event_id") == event_id:
                    st.session_state["selected_event_id"] = ""
        except ApiClientError as error:
            st.error(str(error))


def render_admin_event_poster_form() -> None:
    st.subheader("Aggiorna locandina evento")

    saved_event_id = str(st.session_state.get("poster_event_id", st.session_state.get("selected_event_id", "")))

    with st.form("admin-event-poster-form"):
        event_id = st.text_input("Event ID", value=saved_event_id, placeholder="Z59rmIYnyZae6")
        poster_url = st.text_input("URL locandina", placeholder="https://example.com/poster.jpg")
        st.caption("Lascia vuoto e premi Rimuovi per eliminare la locandina personalizzata.")

        col_update, col_remove = st.columns(2)
        with col_update:
            submitted_update = st.form_submit_button("Aggiorna locandina")
        with col_remove:
            submitted_remove = st.form_submit_button("Rimuovi locandina")

    if not submitted_update and not submitted_remove:
        return

    event_id = event_id.strip()
    if not event_id:
        st.error("Event ID obbligatorio.")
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

        st.success("Locandina aggiornata correttamente.")
        st.session_state["poster_event_id"] = event_id

        poster_display = get_event_poster_url(event)
        if poster_display:
            st.image(poster_display, caption=get_event_title(event), use_container_width=True)

    elif submitted_remove:
        try:
            with st.spinner("Rimozione locandina..."):
                event = update_event_poster(event_id=event_id, poster_url=None)
        except ApiClientError as error:
            st.error(str(error))
            return

        st.success("Locandina rimossa. Verra usata l'immagine di default dal dataset.")
        st.session_state["poster_event_id"] = event_id


def render_admin_event_status_form() -> None:
    saved_event_id = str(st.session_state.get("admin_event_id", st.session_state.get("selected_event_id", "")))
    saved_admin_user_id = str(st.session_state.get("admin_user_id", get_active_user_id()))
    saved_status = str(st.session_state.get("admin_status", "offsale"))
    status_index = EVENT_STATUSES.index(saved_status) if saved_status in EVENT_STATUSES else 1

    with st.form("admin-event-status-form"):
        event_col, admin_col, status_col = st.columns([2, 2, 1])
        with event_col:
            event_id = st.text_input("Event ID", value=saved_event_id, placeholder="Z59rmIYnyZae6")
        with admin_col:
            admin_user_id = st.text_input("Admin user ID", value=saved_admin_user_id)
        with status_col:
            status = st.selectbox("Nuovo stato", EVENT_STATUSES, index=status_index)

        submitted = st.form_submit_button("Aggiorna stato evento")

    if not submitted:
        return

    event_id = event_id.strip()
    admin_user_id = admin_user_id.strip()

    missing_fields = []
    if not event_id:
        missing_fields.append("event_id")
    if not admin_user_id:
        missing_fields.append("admin_user_id")

    if missing_fields:
        st.error(f"Campi obbligatori mancanti: {', '.join(missing_fields)}")
        return

    try:
        with st.spinner("Aggiornamento stato evento..."):
            event = update_event_status(event_id=event_id, admin_user_id=admin_user_id, status=status)
    except ApiClientError as error:
        st.error(str(error))
        return

    st.success("Stato evento aggiornato correttamente.")
    st.session_state["admin_event_id"] = event_id
    st.session_state["admin_user_id"] = admin_user_id
    st.session_state["admin_status"] = status
    st.session_state["admin_updated_event"] = event
    st.session_state["selected_event_id"] = event_id
    render_admin_event_summary(event)


def render_admin_event_summary(event: dict) -> None:
    title = get_event_title(event)
    event_id = str(event.get("_id", "-"))

    with st.container(border=True):
        st.subheader(title)
        status_col, date_col, tickets_col = st.columns(3)
        status_col.metric("Stato", get_event_status(event))
        date_col.metric("Data", str(event.get("date") or "-"))
        tickets_col.metric("Ticket disponibili", str(event.get("available_tickets", "-")))

        st.code(event_id, language="text")

        if st.button("Apri dettaglio evento", key=f"admin-open-event-{event_id}", disabled=event_id == "-"):
            st.session_state["selected_event_id"] = event_id
            st.rerun()


def render_notifications_page() -> None:
    st.header("Notifiche 🔔")

    active_uid = st.session_state.get("active_user_id", "user_demo_001")

    try:
        with st.spinner("Caricamento notifiche..."):
            notif_res = list_user_notifications(active_uid)
            notifications = notif_res.get("notifications", [])
            unread_count = notif_res.get("unread_count", 0)
    except ApiClientError as error:
        st.error(f"Errore nel caricamento delle notifiche: {error}")
        return

    if unread_count > 0:
        st.info(f"Hai {unread_count} notifiche non lette.")
    else:
        st.success("Tutte le notifiche sono state lette! 🎉")

    if not notifications:
        st.info("Nessuna notifica presente.")
        return

    for notif in notifications:
        is_unread = not notif.get("read", False)

        with st.container(border=True):
            cols = st.columns([5, 1])
            with cols[0]:
                title_prefix = "🟢 [NUOVA] " if is_unread else "⚪ "
                st.markdown(f"#### {title_prefix}{notif.get('type', 'Notifica').replace('event_', 'Evento ').upper()}")
                st.write(notif.get("message", "-"))
                st.caption(f"Data: {notif.get('created_at', '-')}")
            with cols[1]:
                if is_unread:
                    st.write("")
                    if st.button("Segna come letta 👁️", key=f"read-{notif.get('_id')}", use_container_width=True):
                        try:
                            mark_notification_read(active_uid, notif["_id"])
                            st.rerun()
                        except ApiClientError as error:
                            st.error(str(error))


def main() -> None:
    configure_page()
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
