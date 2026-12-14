# mock-data-api

Generate fake records from a simple `{field: type}` schema — with
Indonesian flavour built in: Indonesian names, `+62` phone numbers, and
Indonesian street addresses, alongside the usual uuid / email / date /
lorem generators. No LLM, no API key, and no `faker` dependency — the
generator is hand-written on the standard-library `random` module.

Built with FastAPI. The only runtime dependencies are `fastapi` and
`uvicorn`.

## Run locally

```bash
pip install -r requirements.txt
uvicorn app:app --port 8000
```

## Endpoints

| Method | Path        | Description                              |
| ------ | ----------- | ---------------------------------------- |
| GET    | `/`         | Service info, endpoint and type list     |
| GET    | `/health`   | Health check → `{"status": "ok", ...}`   |
| POST   | `/generate` | Generate records from a schema           |

All errors use a consistent shape: `{"error": "..."}`.
CORS is wide open — this is a developer tool.

## Example

```bash
curl -X POST http://localhost:8000/generate \
  -H 'Content-Type: application/json' \
  -d '{"schema": {"name": "full_name", "email": "email", "age": "int:18:60", "phone": "phone_id"}, "count": 2}'
```

Response (values are random — yours will differ):

```json
{
  "data": [
    {"name": "James Nugroho", "email": "budi.putri@yahoo.com", "age": 24, "phone": "+628951960013"},
    {"name": "Hendra Smith", "email": "wulan.santoso@mail.id", "age": 44, "phone": "+628227940265"}
  ],
  "count": 2
}
```

- `schema` (object, required) — maps field names to types.
- `count` (integer, optional, default 1) — records to generate, max 100
  (`400` above that).

## Supported types

| Type         | Produces                                                   |
| ------------ | ---------------------------------------------------------- |
| `full_name`  | e.g. `Siti Rahmawati` (Indonesian + international names)   |
| `first_name` | e.g. `Budi`                                                |
| `last_name`  | e.g. `Santoso`                                             |
| `email`      | e.g. `rina.santoso62@mail.id`                              |
| `username`   | e.g. `dewi.wijaya12`                                       |
| `phone_id`   | Indonesian mobile, e.g. `+628951960013`                    |
| `address_id` | e.g. `Jl. Sudirman No. 42, Bandung`                        |
| `company`    | e.g. `PT Nusantara Teknologi`                              |
| `job_title`  | e.g. `Backend Developer`                                   |
| `uuid`       | a random UUID v4                                           |
| `int`        | integer 0–100                                              |
| `int:min:max`| integer in the inclusive range, e.g. `int:18:60`           |
| `float`      | float 0–1000, two decimals                                 |
| `boolean`    | `true` / `false`                                           |
| `date`       | ISO date from 2020 onwards, e.g. `2023-05-17`              |
| `lorem`      | one pseudo-sentence of tech words, ending with `.`         |
| `word`       | one word from the built-in list                            |
| `url`        | e.g. `https://www.example.com/about`                       |
| `ipv4`       | e.g. `192.168.10.4`                                        |

An unknown type answers `400` naming the offending field, e.g.
`{"error": "Unknown type 'teleport' for field 'weird_field'. Supported types: ..."}`.

> Note: data is generated with Python's `random` module — great for
> fixtures, demos, and seed data; not suitable for anything
> security-sensitive.

## License

MIT — Yoga (yogaad)
