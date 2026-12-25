
# Tomato Live
### Food Order Dispatch and Live Tracking Backend

## Project Overview
Tomato Live is a backend system designed to manage food orders, automatically assign the nearest available delivery rider, and track delivery progress.

## Features
- Create food orders
- Register delivery riders
- Update rider GPS location
- Store restaurant and customer locations
- Automatically assign the nearest available rider
- Prevent rider capacity overflow
- Manage order status
- Calculate delivery distance and estimated time
- Track rider location
- Release rider capacity after delivery

## Technologies Used
- Python
- FastAPI
- SQLite
- Pydantic
- Pytest
- Uvicorn

## Project Structure
```text
Tomato Live/
│
├── main.py
├── database.py
├── models.py
├── schemas.py
├── dispatch.py
├── tracking.py
├── requirements.txt
├── README.md
│
└── tests/
    └── test_api.py
```

## Installation

```bash
python -m pip install -r requirements.txt
```

## Run the Application

```bash
python -m uvicorn main:app --reload
```

## API Documentation

Open:

http://127.0.0.1:8000/docs

## Run Tests

```bash
python -m pytest -q
```

## Project Status
Core backend APIs implemented and basic automated tests passed.
