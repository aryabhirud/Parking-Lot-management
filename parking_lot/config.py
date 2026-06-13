"""
Parking Lot System — Configuration
"""

# ── Floors & spot layout ────────────────────────────────────────────────────
# Each floor entry: (floor_id, name, spot_sizes_list)
# Spot sizes: "S" = small, "M" = medium, "L" = large
FLOORS = [
    (1, "Floor 1 (Ground)", ["S","S","S","M","M","M","M","L","L","M"]),
    (2, "Floor 2",           ["M","M","S","S","L","L","M","M","M","S"]),
    (3, "Floor 3",           ["M","L","M","M","S","M","L","M"]),
]

# ── Vehicle types ───────────────────────────────────────────────────────────
# Maps vehicle type → required spot size (best fit)
VEHICLE_SPOT_SIZE = {
    "motorcycle": "S",
    "compact":    "M",
    "sedan":      "M",
    "suv":        "L",
    "electric":   "M",
}

VEHICLE_LABELS = {
    "motorcycle": "Motorcycle",
    "compact":    "Compact Car",
    "sedan":      "Sedan",
    "suv":        "SUV / Large",
    "electric":   "Electric Vehicle",
}

# ── Pricing (₹) ─────────────────────────────────────────────────────────────
# base_rate    : ₹/hr for first 3 hours
# extended_rate: ₹/hr after 3 hours
# daily_cap    : maximum charge per 24-hour period
PRICING = {
    "motorcycle": {"base_rate": 20,  "extended_rate": 15, "daily_cap": 100},
    "compact":    {"base_rate": 40,  "extended_rate": 30, "daily_cap": 200},
    "sedan":      {"base_rate": 50,  "extended_rate": 40, "daily_cap": 250},
    "suv":        {"base_rate": 70,  "extended_rate": 55, "daily_cap": 350},
    "electric":   {"base_rate": 45,  "extended_rate": 35, "daily_cap": 220},
}

# Minimum billing duration in hours (30 minutes)
MIN_BILLING_HOURS = 0.5

# Hours after which extended rate applies
EXTENDED_RATE_AFTER_HOURS = 3

# Data file paths
DATA_DIR  = "data"
SPOTS_FILE   = "data/spots.json"
TICKETS_FILE = "data/tickets.json"
