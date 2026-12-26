
sequenceDiagram
    actor User
    participant Dashboard
    participant FastAPI
    participant SQLite
    participant ML as ML Model

    User->>Dashboard: Open product page

    Dashboard->>FastAPI: GET /products/1/prices

    FastAPI->>SQLite: SELECT price history
    SQLite-->>FastAPI: rows

    FastAPI->>ML: Predict next prices
    ML-->>FastAPI: predictions

    FastAPI-->>Dashboard: JSON (history + predictions)

    Dashboard-->>User: Render chart
