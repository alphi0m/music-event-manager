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
2. Esegui gli script:
   - database/indexes/create_indexes.js  
   - database/seed/seed_data.js  
3. Testa le query nella cartella:
   - database/queries/  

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

---

## 📄 Documentazione

👉 Proposta di progetto: docs/proposta_progetto.pdf  


## 👤 Autori

Alfio Marra
Andrea Senatore 
Matteo Nocerino
