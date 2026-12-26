# Tomato Live – Architecture

## 1. Overview
Tomato Live is a food order dispatch and rider tracking backend built using Python, FastAPI, and SQLite.

## 2. Architecture Flow

Customer
   |
   v
FastAPI Application
   |
   v
Order Management
   |
   v
Dispatch Engine
   |
   v
Nearest Available Rider
   |
   v
Rider Tracking
   |
   v
SQLite Database

## 3. Main Modules
- main.py: API endpoints and application logic.
- database.py: Database connection and initialization.
- models.py: Order status and transition rules.
- schemas.py: Request validation.
- dispatch.py: Nearest rider assignment and ETA calculation.
- tracking.py: Delivery tracking and distance calculation.

## 4. Data Model
- Orders: Customer, restaurant, amount, locations, status, and assigned rider.
- Riders: Name, GPS location, capacity, and current load.

## 5. Design Decisions and Trade-offs
- FastAPI provides REST API functionality.
- SQLite provides simple local data storage.
- Haversine formula calculates geographical distance.
- Rider capacity is checked before assignment.
- SQLite is suitable for this prototype; a production system may require a scalable database and persistent storage.

## 6. Current Limitations
- Rider GPS updates are received through an API.
- No customer authentication or payment integration.
- ETA is an estimate based on straight-line distance and assumed speed.