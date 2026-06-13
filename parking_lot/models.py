"""
Parking Lot System — Data Models & Business Logic
"""

import json
import os
import math
from datetime import datetime
from config import (
    FLOORS, VEHICLE_SPOT_SIZE, PRICING,
    MIN_BILLING_HOURS, EXTENDED_RATE_AFTER_HOURS,
    SPOTS_FILE, TICKETS_FILE
)


# ── Helpers ──────────────────────────────────────────────────────────────────

def now_ts() -> str:
    return datetime.now().isoformat(timespec="seconds")

def fmt_time(iso: str) -> str:
    return datetime.fromisoformat(iso).strftime("%d %b %Y  %I:%M:%S %p")

def hours_elapsed(entry_iso: str) -> float:
    entry = datetime.fromisoformat(entry_iso)
    delta = datetime.now() - entry
    return delta.total_seconds() / 3600


# ── Fee calculation ──────────────────────────────────────────────────────────

def calculate_fee(vehicle_type: str, entry_iso: str) -> tuple[float, float]:
    """
    Returns (hours_billed, fee_in_rupees).
    Applies minimum billing, extended rate after threshold, and daily cap.
    """
    hrs = max(MIN_BILLING_HOURS, hours_elapsed(entry_iso))
    p   = PRICING[vehicle_type]

    if hrs <= EXTENDED_RATE_AFTER_HOURS:
        raw = hrs * p["base_rate"]
    else:
        raw = (EXTENDED_RATE_AFTER_HOURS * p["base_rate"] +
               (hrs - EXTENDED_RATE_AFTER_HOURS) * p["extended_rate"])

    fee = min(math.ceil(raw), p["daily_cap"])
    return round(hrs, 2), fee


# ── Spot model ───────────────────────────────────────────────────────────────

class ParkingSpot:
    def __init__(self, spot_id: str, floor_id: int, floor_name: str, size: str):
        self.spot_id    = spot_id
        self.floor_id   = floor_id
        self.floor_name = floor_name
        self.size       = size          # "S" | "M" | "L"
        self.occupied   = False
        self.ticket_id  = None

    def to_dict(self) -> dict:
        return {
            "spot_id":    self.spot_id,
            "floor_id":   self.floor_id,
            "floor_name": self.floor_name,
            "size":       self.size,
            "occupied":   self.occupied,
            "ticket_id":  self.ticket_id,
        }

    @classmethod
    def from_dict(cls, d: dict) -> "ParkingSpot":
        s = cls(d["spot_id"], d["floor_id"], d["floor_name"], d["size"])
        s.occupied  = d["occupied"]
        s.ticket_id = d["ticket_id"]
        return s


# ── Ticket model ─────────────────────────────────────────────────────────────

class Ticket:
    def __init__(self, ticket_id: str, vehicle_num: str, vehicle_type: str,
                 floor_id: int, floor_name: str, spot_id: str):
        self.ticket_id    = ticket_id
        self.vehicle_num  = vehicle_num
        self.vehicle_type = vehicle_type
        self.floor_id     = floor_id
        self.floor_name   = floor_name
        self.spot_id      = spot_id
        self.entry_time   = now_ts()
        self.exit_time    = None
        self.fee_paid     = None

    def is_active(self) -> bool:
        return self.exit_time is None

    def to_dict(self) -> dict:
        return {
            "ticket_id":    self.ticket_id,
            "vehicle_num":  self.vehicle_num,
            "vehicle_type": self.vehicle_type,
            "floor_id":     self.floor_id,
            "floor_name":   self.floor_name,
            "spot_id":      self.spot_id,
            "entry_time":   self.entry_time,
            "exit_time":    self.exit_time,
            "fee_paid":     self.fee_paid,
        }

    @classmethod
    def from_dict(cls, d: dict) -> "Ticket":
        t = cls(
            d["ticket_id"], d["vehicle_num"], d["vehicle_type"],
            d["floor_id"], d["floor_name"], d["spot_id"],
        )
        t.entry_time = d["entry_time"]
        t.exit_time  = d["exit_time"]
        t.fee_paid   = d["fee_paid"]
        return t


# ── Parking Lot ───────────────────────────────────────────────────────────────

class ParkingLot:
    def __init__(self):
        self.spots:   dict[str, ParkingSpot] = {}
        self.tickets: dict[str, Ticket]      = {}
        self._ticket_counter = 1
        self._load()

    # ── Persistence ──────────────────────────────────────────────────────────

    def _load(self):
        os.makedirs("data", exist_ok=True)

        if os.path.exists(SPOTS_FILE):
            with open(SPOTS_FILE) as f:
                for d in json.load(f):
                    s = ParkingSpot.from_dict(d)
                    self.spots[s.spot_id] = s
        else:
            self._init_spots()

        if os.path.exists(TICKETS_FILE):
            with open(TICKETS_FILE) as f:
                for d in json.load(f):
                    t = Ticket.from_dict(d)
                    self.tickets[t.ticket_id] = t
            nums = [int(tid.split("-")[1]) for tid in self.tickets]
            self._ticket_counter = max(nums) + 1 if nums else 1

    def _save(self):
        with open(SPOTS_FILE, "w") as f:
            json.dump([s.to_dict() for s in self.spots.values()], f, indent=2)
        with open(TICKETS_FILE, "w") as f:
            json.dump([t.to_dict() for t in self.tickets.values()], f, indent=2)

    def _init_spots(self):
        for floor_id, floor_name, sizes in FLOORS:
            for i, size in enumerate(sizes, start=1):
                sid = f"{floor_id}-{i:02d}"
                self.spots[sid] = ParkingSpot(sid, floor_id, floor_name, size)
        self._save()

    # ── Spot allocation ───────────────────────────────────────────────────────

    def _find_spot(self, vehicle_type: str) -> ParkingSpot | None:
        need = VEHICLE_SPOT_SIZE[vehicle_type]
        # Best-fit preference order
        pref = {"S": ["S","M","L"], "M": ["M","L","S"], "L": ["L","M","S"]}[need]
        for floor_id, _, _ in FLOORS:               # prefer lower floors
            for sz in pref:
                for spot in self.spots.values():
                    if (spot.floor_id == floor_id and
                            spot.size == sz and not spot.occupied):
                        return spot
        return None

    # ── Operations ────────────────────────────────────────────────────────────

    def park_vehicle(self, vehicle_num: str, vehicle_type: str
                     ) -> tuple[bool, str | Ticket]:
        vehicle_num = vehicle_num.upper()

        # Duplicate check
        for t in self.tickets.values():
            if t.vehicle_num == vehicle_num and t.is_active():
                return False, f"Vehicle {vehicle_num} is already parked (ticket {t.ticket_id})."

        spot = self._find_spot(vehicle_type)
        if not spot:
            return False, "No suitable spot available right now."

        tid = f"TKT-{self._ticket_counter:04d}"
        self._ticket_counter += 1

        spot.occupied  = True
        spot.ticket_id = tid

        ticket = Ticket(tid, vehicle_num, vehicle_type,
                        spot.floor_id, spot.floor_name, spot.spot_id)
        self.tickets[tid] = ticket
        self._save()
        return True, ticket

    def remove_vehicle(self, ticket_id: str) -> tuple[bool, str | dict]:
        ticket_id = ticket_id.upper()
        t = self.tickets.get(ticket_id)
        if not t:
            return False, f"Ticket '{ticket_id}' not found."
        if not t.is_active():
            return False, f"Ticket {ticket_id} has already been checked out."

        hrs, fee = calculate_fee(t.vehicle_type, t.entry_time)
        t.exit_time = now_ts()
        t.fee_paid  = fee

        spot = self.spots.get(t.spot_id)
        if spot:
            spot.occupied  = False
            spot.ticket_id = None

        self._save()
        return True, {
            "ticket_id":    t.ticket_id,
            "vehicle_num":  t.vehicle_num,
            "vehicle_type": t.vehicle_type,
            "floor":        t.floor_name,
            "spot":         t.spot_id,
            "entry_time":   fmt_time(t.entry_time),
            "exit_time":    fmt_time(t.exit_time),
            "hours_billed": hrs,
            "fee":          fee,
        }

    # ── Queries ───────────────────────────────────────────────────────────────

    def availability_by_floor(self) -> list[dict]:
        result = []
        for floor_id, floor_name, _ in FLOORS:
            floor_spots = [s for s in self.spots.values() if s.floor_id == floor_id]
            free  = [s for s in floor_spots if not s.occupied]
            taken = [s for s in floor_spots if s.occupied]
            by_size = {}
            for sz in ["S","M","L"]:
                free_sz  = sum(1 for s in free  if s.size == sz)
                total_sz = sum(1 for s in floor_spots if s.size == sz)
                by_size[sz] = {"free": free_sz, "total": total_sz}
            result.append({
                "floor_id":   floor_id,
                "floor_name": floor_name,
                "total":      len(floor_spots),
                "free":       len(free),
                "taken":      len(taken),
                "by_size":    by_size,
                "spots":      floor_spots,
            })
        return result

    def availability_by_type(self) -> dict[str, int]:
        result = {}
        for vtype in VEHICLE_SPOT_SIZE:
            need = VEHICLE_SPOT_SIZE[vtype]
            pref = {"S": ["S","M","L"], "M": ["M","L","S"], "L": ["L","M","S"]}[need]
            count = sum(
                1 for s in self.spots.values()
                if not s.occupied and s.size in pref
            )
            result[vtype] = count
        return result

    def active_tickets(self) -> list[Ticket]:
        return [t for t in self.tickets.values() if t.is_active()]

    def summary(self) -> dict:
        total = len(self.spots)
        taken = sum(1 for s in self.spots.values() if s.occupied)
        return {
            "total": total,
            "taken": taken,
            "free":  total - taken,
            "pct":   round((taken / total * 100) if total else 0, 1),
            "floors": len(FLOORS),
            "active_tickets": len(self.active_tickets()),
        }
