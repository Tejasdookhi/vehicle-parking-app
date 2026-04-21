# ER Diagram (Mermaid)

```mermaid
erDiagram
  USERS {
    int id PK
    string username
    string password
    string role
  }

  PARKING_LOTS {
    int id PK
    string prime_location_name
    float price
    string address
    string pin_code
    int max_spots
  }

  PARKING_SPOTS {
    int id PK
    int lot_id FK
    string status
  }

  RESERVATIONS {
    int id PK
    int spot_id FK
    int user_id FK
    datetime parking_timestamp
    datetime leaving_timestamp
    float cost
  }

  PARKING_LOTS ||--o{ PARKING_SPOTS : has
  USERS ||--o{ RESERVATIONS : makes
  PARKING_SPOTS ||--o{ RESERVATIONS : tracks
```

