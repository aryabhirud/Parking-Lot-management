# 🅿 Parking Lot Management System

A terminal-based multi-level parking lot system written in pure Python — no external dependencies required.

---

## Features

- **Park vehicles** — auto-assigns best available spot across 3 floors
- **Remove vehicles** — calculates fee with extended rates and daily cap
- **Check availability** — live floor map, spot grid, and per-vehicle-type availability
- **Active tickets** — view all currently parked vehicles
- **Persistent storage** — data saved to JSON files, survives restarts

---

## Requirements

- Python 3.10 or higher (uses `match`/`|` type hints)
- No pip installs needed — standard library only

---

## Setup & Run

```bash
# 1. Enter the project folder
cd parking_lot

# 2. Run
python main.py
```

Data files are created automatically in the `data/` folder on first run.

---

## Project Structure

```
parking_lot/
├── main.py       ← Entry point / CLI menu
├── models.py     ← Business logic (ParkingLot, Ticket, ParkingSpot)
├── display.py    ← Terminal output helpers (colours, tables)
├── config.py     ← Floors, pricing, vehicle types
├── README.md
└── data/
    ├── spots.json    ← Spot state (auto-created)
    └── tickets.json  ← All tickets (auto-created)
```

---

## Pricing Rules

| Vehicle type    | Base rate | After 3 hrs | Daily cap |
|-----------------|-----------|-------------|-----------|
| Motorcycle      | ₹20/hr    | ₹15/hr      | ₹100      |
| Compact car     | ₹40/hr    | ₹30/hr      | ₹200      |
| Sedan           | ₹50/hr    | ₹40/hr      | ₹250      |
| SUV / Large     | ₹70/hr    | ₹55/hr      | ₹350      |
| Electric vehicle| ₹45/hr    | ₹35/hr      | ₹220      |

- Minimum billing: **30 minutes**
- Extended rate applies **after 3 hours**
- Daily cap is the maximum charge per 24-hour period

---

## Spot Allocation Logic

Spots have three sizes: **S** (small), **M** (medium), **L** (large).

| Vehicle type | Preferred → Fallback |
|---|---|
| Motorcycle   | S → M → L |
| Compact / Sedan / Electric | M → L → S |
| SUV          | L → M → S |

The system always starts from **Floor 1** and picks the smallest suitable spot first to maximise utilisation.

---

## Customising the Lot

Edit `config.py` to change:
- **Number of floors and spots** — modify the `FLOORS` list
- **Pricing** — modify the `PRICING` dict
- **Vehicle types** — add/remove entries from `VEHICLE_SPOT_SIZE` and `PRICING`

After editing, delete `data/spots.json` and restart to regenerate the lot layout.
