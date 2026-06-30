# 🎵 MusicEvent Manager

Progetto per il corso di **Basi di Dati 2** basato su paradigma **NoSQL (MongoDB)**.

## 📌 Descrizione

MusicEvent Manager è una piattaforma per la gestione di concerti ed eventi musicali.  
Il sistema consente di:

- consultare eventi musicali
- cercare venue vicine tramite query geospaziali
- gestire utenti e ticket
- analizzare dati tramite aggregazioni

Il progetto sfrutta la flessibilità di MongoDB per gestire dati eterogenei e semi-strutturati.

---

## 🧱 Architettura del Sistema

Il database è composto da 5 collection principali:

- Artists  
- Venues  
- Events  
- Users  
- Tickets  

### 🔗 Relazioni
- Events → Artists (array di `artist_ids`)
- Events → Venues (`venue_id`)
- Tickets → Events + Users

Le relazioni vengono gestite tramite referencing e tramite operazioni di aggregazione ($lookup).

---

## ⚙️ Tecnologie Utilizzate

- MongoDB  
- Python
- Flask
- Streamlit
- Aggregation Framework  
- Indici:
  - 2dsphere (geo-spaziali)
  - univoci
  - composti  
- Dataset:
  - Ticketmaster API / Kaggle (oppure dati sintetici)

---

## 📁 Struttura della Repository

music-event-manager/
├── docs/               # Documentazione progetto  
├── database/           # Script MongoDB  
│   ├── schema/         # Struttura collection  
│   ├── indexes/        # Creazione indici  
│   ├── seed/           # Dati iniziali  
│   └── queries/        # Query (CRUD, GEO, Aggregation)  
├── frontend/           # Interfaccia Streamlit
├── dataset/            # Dataset utilizzati  
├── report/             # Relazione finale  

---

## 🗄️ Modellazione dei Dati

### 📍 GeoJSON

Le venue utilizzano il formato GeoJSON:

{
  "location": {
    "type": "Point",
    "coordinates": [lng, lat]
  }
}

Questo consente query geospaziali efficienti tramite indice 2dsphere.

---

## 🔍 Funzionalità Principali

### CRUD
- Creazione utenti, eventi, ticket  
- Aggiornamento stato eventi  
- Eliminazione ticket  

### 🌍 Geo Query

Esempio di ricerca venue vicine:

db.Venues.find({
  location: {
    $near: {
      $geometry: {
        type: "Point",
        coordinates: [lng, lat]
      },
      $maxDistance: 5000
    }
  }
})

### 🔗 Aggregation ($lookup)

Simulazione JOIN tra collection:

db.Events.aggregate([
  {
    $lookup: {
      from: "Artists",
      localField: "artist_ids",
      foreignField: "_id",
      as: "artists"
    }
  }
])

---

## ⚡ Indici

- 2dsphere su Venues.location  
- Indici univoci su Users (username, email)  
- Indici composti su Tickets ed Events  

---

## 🧠 Teorema CAP

Il sistema segue un approccio ibrido:

- AP (Availability + Partition Tolerance) per consultazione eventi  
- CP (Consistency + Partition Tolerance) per acquisto ticket  

---

## ▶️ Come eseguire

1. Avvia MongoDB  
2. Installa le dipendenze:
   ```bash
   pip install -r requirements.txt
   ```
3. Esegui gli script:
   - `python3 -m database.indexes.create_indexes`
   - `python3 -m database.seed.seed_data`
4. Testa le query nella cartella:
   - database/queries/  

### Avviare le API Flask

Avvia il backend locale:

```bash
flask --app api.app run
```

### Avviare il frontend Streamlit

In un secondo terminale, con il backend Flask gia avviato:

```bash
streamlit run frontend/app.py
```

Di default il frontend chiama `http://127.0.0.1:5000`.
Per usare un backend diverso:

```bash
MUSIC_EVENT_API_URL=http://127.0.0.1:5000 streamlit run frontend/app.py
```

Verifica lo stato del servizio:

```bash
curl http://127.0.0.1:5000/api/health
```

Endpoint eventi:

```bash
curl "http://127.0.0.1:5000/api/events?limit=10"
curl "http://127.0.0.1:5000/api/events?city=Milano&limit=5"
curl "http://127.0.0.1:5000/api/events/Z59rmIYnyZae6"
curl "http://127.0.0.1:5000/api/events/genres"
```

Endpoint venue vicine:

```bash
curl "http://127.0.0.1:5000/api/venues/nearby?lng=9.19&lat=45.46&max_distance=50000&limit=10"
```

Endpoint utenti:

```bash
curl "http://127.0.0.1:5000/api/users?limit=10"
curl "http://127.0.0.1:5000/api/users/user_demo_001"
curl -X POST "http://127.0.0.1:5000/api/users" \
  -H "Content-Type: application/json" \
  -d '{"_id":"user_demo_003","username":"matteo","email":"matteo@example.com","password_hash":"demo_hash_not_for_production","role":"user"}'
curl -X PATCH "http://127.0.0.1:5000/api/users/user_demo_003" \
  -H "Content-Type: application/json" \
  -d '{"email":"matteo.new@example.com"}'
curl -X DELETE "http://127.0.0.1:5000/api/users/user_demo_003"
```

Endpoint ticket:

```bash
curl -X POST "http://127.0.0.1:5000/api/tickets/purchase" \
  -H "Content-Type: application/json" \
  -d '{"event_id":"Z59rmIYnyZae6","user_id":"user_demo_001","ticket_id":"ticket_demo_999","seat_info":{"section":"A","row":"1","seat":"20"}}'
curl "http://127.0.0.1:5000/api/tickets/ticket_demo_999"
curl "http://127.0.0.1:5000/api/users/user_demo_001/tickets?limit=10"
curl -X PATCH "http://127.0.0.1:5000/api/tickets/ticket_demo_999" \
  -H "Content-Type: application/json" \
  -d '{"status":"cancelled"}'
curl -X DELETE "http://127.0.0.1:5000/api/tickets/ticket_demo_999"
```

Endpoint admin:

```bash
curl -X PATCH "http://127.0.0.1:5000/api/admin/events/Z59rmIYnyZae6/status" \
  -H "Content-Type: application/json" \
  -d '{"admin_user_id":"user_demo_001","status":"offsale"}'
```

### Smoke test backend

Prima prepara il database e avvia Flask:

```bash
python3 -m database.setup_database
python3 -m database.seed.seed_data
python3 -m api.app
```

In un altro terminale verifica le route principali:

```bash
curl http://127.0.0.1:5000/api/health
curl "http://127.0.0.1:5000/api/events?limit=5"
curl "http://127.0.0.1:5000/api/events/Z59rmIYnyZae6"
curl "http://127.0.0.1:5000/api/events/genres"
curl "http://127.0.0.1:5000/api/venues/nearby?lng=9.19&lat=45.46&max_distance=50000&limit=5"
curl "http://127.0.0.1:5000/api/users?limit=5"
curl -X POST "http://127.0.0.1:5000/api/users" \
  -H "Content-Type: application/json" \
  -d '{"_id":"user_smoke_001","username":"smoke","email":"smoke@example.com","password_hash":"demo_hash_not_for_production","role":"user"}'
curl -X POST "http://127.0.0.1:5000/api/tickets/purchase" \
  -H "Content-Type: application/json" \
  -d '{"event_id":"Z59rmIYnyZae6","user_id":"user_smoke_001","ticket_id":"ticket_smoke_001","seat_info":{"section":"A","row":"1","seat":"30"}}'
curl "http://127.0.0.1:5000/api/tickets/ticket_smoke_001"
curl "http://127.0.0.1:5000/api/users/user_smoke_001/tickets?limit=5"
curl -X PATCH "http://127.0.0.1:5000/api/tickets/ticket_smoke_001" \
  -H "Content-Type: application/json" \
  -d '{"status":"cancelled"}'
curl -X PATCH "http://127.0.0.1:5000/api/admin/events/Z59rmIYnyZae6/status" \
  -H "Content-Type: application/json" \
  -d '{"admin_user_id":"user_demo_001","status":"offsale"}'
```

Variabili principali nel file `.env`:

```bash
MONGODB_URI=mongodb://localhost:27017
MONGODB_DB_NAME=music_event_manager
MONGODB_TIMEOUT_MS=3000
```

### Acquisto ticket e benchmark

Esegui una demo di acquisto ticket atomico:

```bash
python3 -m database.tickets.demo_purchase_ticket
```

Esegui il benchmark degli indici:

```bash
python3 -m database.benchmark.benchmark_indexes
```

### Scaricare dati da Ticketmaster

1. Installa le dipendenze Python:

```bash
pip install -r requirements.txt
```

2. Crea un file `.env` partendo da `.env.example` e inserisci la tua API key:

```bash
TICKETMASTER_API_KEY=la_tua_api_key
```

3. Esegui lo script per scaricare eventi musicali:

```bash
python3 scripts/fetch_ticketmaster_events.py --country IT --pages 2 --size 50
```

Lo script genera questi file nella cartella `dataset/`:

- `ticketmaster_raw_events.json`
- `artists.json`
- `venues.json`
- `events.json`

4. Importa i dati scaricati nel database locale MongoDB:

```bash
python3 -m database.seed.seed_data
```

Lo script eseguirà automaticamente un wipe delle collezioni esistenti (`Artists`, `Venues`, `Events`, `Users`, `Tickets`) prima del caricamento, così da avere un ambiente pulito e allineato agli eventi live correnti.

---

## 📄 Documentazione

👉 Proposta di progetto: docs/proposta_progetto.pdf  


## 👤 Autori

Alfio Marra
Andrea Senatore 
Matteo Nocerino
