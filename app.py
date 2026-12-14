"""mock-data-api — generate fake records from a simple field schema.

POST /generate takes {schema: {field: type}, count} and returns that many
records. Types include Indonesian-flavoured names, +62 phone numbers and
Indonesian addresses, plus the usual uuid/int/float/date/lorem helpers.

No LLM, no API key, no faker dependency — the generator is hand-written
on top of the standard-library `random` module. Built with FastAPI.
"""

import random
import re
import uuid as uuidlib
from datetime import date, timedelta
from typing import Any, Dict, List, Optional

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from starlette.exceptions import HTTPException as StarletteHTTPException

SERVICE = "mock-data-api"
MAX_COUNT = 100

app = FastAPI(title=SERVICE, version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------------- errors
def error_response(status_code: int, message: str) -> JSONResponse:
    return JSONResponse(status_code=status_code, content={"error": message})


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    errors = exc.errors()
    first = errors[0] if errors else {}
    loc = ".".join(str(p) for p in first.get("loc", []) if p != "body")
    msg = first.get("msg", "Invalid input")
    return error_response(422, f"{loc}: {msg}" if loc else msg)


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    return error_response(exc.status_code, str(exc.detail))


# ---------------------------------------------------------------- models
class GenerateRequest(BaseModel):
    schema_: Dict[str, str] = Field(..., alias="schema")
    count: int = Field(default=1, ge=1)

    class Config:
        populate_by_name = True


class GenerateResponse(BaseModel):
    data: List[Dict[str, Any]]
    count: int


# ---------------------------------------------------------------- word lists
FIRST_NAMES = [
    "Budi", "Agus", "Slamet", "Joko", "Bambang", "Dedi", "Eko", "Hendra",
    "Rudi", "Andi", "Rina", "Siti", "Dewi", "Sri", "Ayu", "Putri",
    "Ratna", "Fitri", "Nur", "Wulan", "James", "Mary", "John", "Sarah",
    "Michael", "Emma", "David", "Olivia", "Daniel", "Sophia",
]
LAST_NAMES = [
    "Santoso", "Wijaya", "Pratama", "Nugroho", "Saputra", "Hidayat",
    "Kusuma", "Putra", "Putri", "Rahmawati", "Nugraha", "Setiawan",
    "Firmansyah", "Anggraini", "Purnama", "Ramadhan", "Smith", "Johnson",
    "Brown", "Taylor", "Miller", "Davies",
]
STREETS = [
    "Jl. Merdeka", "Jl. Sudirman", "Jl. Thamrin", "Jl. Diponegoro",
    "Jl. Gajah Mada", "Jl. Ahmad Yani", "Jl. Pahlawan", "Jl. Cendana",
    "Jl. Kenanga", "Jl. Melati",
]
CITIES = [
    "Jakarta", "Bandung", "Surabaya", "Semarang", "Yogyakarta",
    "Medan", "Makassar", "Denpasar", "Palembang", "Malang",
]
COMPANIES = [
    "PT Nusantara Teknologi", "CV Berkah Abadi", "PT Sinar Jaya",
    "PT Karya Mandiri", "PT Global Informatika", "PT Cipta Kreasi",
    "PT Mitra Usaha", "PT Arunika Digital", "PT Lentera Data",
    "PT Wira Solusi",
]
JOBS = [
    "Software Engineer", "Backend Developer", "Frontend Developer",
    "Data Analyst", "Product Manager", "UI Designer", "DevOps Engineer",
    "QA Engineer", "System Analyst", "Project Manager",
]
WORDS = [
    "data", "sistem", "aplikasi", "server", "jaringan", "kode", "fungsi",
    "layanan", "pengguna", "proses", "digital", "teknologi", "cloud",
    "keamanan", "platform", "integrasi", "otomatis", "efisien", "modern",
    "cepat",
]
DOMAINS = ["gmail.com", "yahoo.com", "outlook.com", "example.com", "mail.id"]


# ---------------------------------------------------------------- generators
def gen_full_name() -> str:
    return f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"


def gen_email() -> str:
    first = random.choice(FIRST_NAMES).lower()
    last = random.choice(LAST_NAMES).lower()
    num = random.choice(["", "", str(random.randint(1, 99))])
    return f"{first}.{last}{num}@{random.choice(DOMAINS)}"


def gen_username() -> str:
    base = random.choice(FIRST_NAMES).lower() + random.choice(["", "_", "."]) + random.choice(LAST_NAMES).lower()
    return base + random.choice(["", str(random.randint(1, 999))])


def gen_phone_id() -> str:
    prefix = random.choice(["812", "813", "821", "822", "852", "853", "856", "878", "895"])
    return "+62" + prefix + "".join(str(random.randint(0, 9)) for _ in range(7))


def gen_address_id() -> str:
    return f"{random.choice(STREETS)} No. {random.randint(1, 200)}, {random.choice(CITIES)}"


def gen_lorem() -> str:
    n = random.randint(6, 12)
    words = [random.choice(WORDS) for _ in range(n)]
    sentence = " ".join(words)
    return sentence[:1].upper() + sentence[1:] + "."


def gen_date() -> str:
    start = date(2020, 1, 1)
    delta = random.randint(0, 2000)
    return (start + timedelta(days=delta)).isoformat()


def gen_ipv4() -> str:
    return ".".join(str(random.randint(0, 255)) for _ in range(4))


def gen_url() -> str:
    host = random.choice(["example.com", "example.org", "mysite.id", "acme.co.id"])
    path = random.choice(["", "/about", "/products", "/blog", "/contact", "/api/v1"])
    return f"https://www.{host}{path}"


SIMPLE_TYPES = {
    "full_name": gen_full_name,
    "first_name": lambda: random.choice(FIRST_NAMES),
    "last_name": lambda: random.choice(LAST_NAMES),
    "email": gen_email,
    "username": gen_username,
    "phone_id": gen_phone_id,
    "address_id": gen_address_id,
    "company": lambda: random.choice(COMPANIES),
    "job_title": lambda: random.choice(JOBS),
    "uuid": lambda: str(uuidlib.uuid4()),
    "float": lambda: round(random.uniform(0, 1000), 2),
    "boolean": lambda: random.choice([True, False]),
    "date": gen_date,
    "lorem": gen_lorem,
    "word": lambda: random.choice(WORDS),
    "url": gen_url,
    "ipv4": gen_ipv4,
}

INT_RE = re.compile(r"^int(?::(-?\d+):(-?\d+))?$")


class UnknownTypeError(Exception):
    def __init__(self, field: str, type_name: str):
        self.field = field
        self.type_name = type_name


def generate_value(field: str, type_spec: str):
    spec = type_spec.strip()
    if spec in SIMPLE_TYPES:
        return SIMPLE_TYPES[spec]()
    m = INT_RE.match(spec)
    if m:
        if m.group(1) is None:
            return random.randint(0, 100)
        lo, hi = int(m.group(1)), int(m.group(2))
        if lo > hi:
            raise UnknownTypeError(field, f"{type_spec} (min greater than max)")
        return random.randint(lo, hi)
    raise UnknownTypeError(field, type_spec)


# ---------------------------------------------------------------- routes
@app.get("/")
def root():
    return {
        "service": SERVICE,
        "description": "Generate fake records from a {field: type} schema — Indonesian-flavoured names, phones and addresses included.",
        "endpoints": {
            "GET /": "Service info",
            "GET /health": "Health check",
            "POST /generate": "Generate records {schema, count}",
        },
        "types": sorted(SIMPLE_TYPES.keys()) + ["int", "int:min:max"],
    }


@app.get("/health")
def health():
    return {"status": "ok", "service": SERVICE}


@app.post("/generate")
def generate(payload: GenerateRequest):
    if payload.count > MAX_COUNT:
        return error_response(400, f"count too large (max {MAX_COUNT})")
    if not payload.schema_:
        return error_response(400, "schema must not be empty")
    records: List[Dict[str, Any]] = []
    try:
        for _ in range(payload.count):
            record = {}
            for field, type_spec in payload.schema_.items():
                record[field] = generate_value(field, type_spec)
            records.append(record)
    except UnknownTypeError as exc:
        return error_response(
            400,
            f"Unknown type {exc.type_name!r} for field {exc.field!r}. "
            f"Supported types: {', '.join(sorted(SIMPLE_TYPES.keys()))}, int, int:min:max",
        )
    return GenerateResponse(data=records, count=len(records))
