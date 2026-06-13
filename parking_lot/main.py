#!/usr/bin/env python3
"""
Parking Lot Management System
Run: python main.py
"""

import sys
from models import ParkingLot
from config import VEHICLE_LABELS, VEHICLE_SPOT_SIZE
import display as D


def prompt(text: str, strip: bool = True) -> str:
    try:
        val = input(f"\n  {text}: ")
        return val.strip() if strip else val
    except (KeyboardInterrupt, EOFError):
        print()
        D.info("Goodbye!")
        sys.exit(0)


def choose(options: list[str], label: str = "Choice") -> int | None:
    for i, opt in enumerate(options, 1):
        print(f"    {D.cyan(str(i))}.  {opt}")
    raw = prompt(label)
    try:
        idx = int(raw) - 1
        if 0 <= idx < len(options):
            return idx
        D.error("Invalid choice.")
    except ValueError:
        D.error("Please enter a number.")
    return None


# ── Actions ──────────────────────────────────────────────────────────────────

def action_park(lot: ParkingLot):
    D.section("Park a vehicle")
    s = lot.summary()
    if s["free"] == 0:
        D.error("Parking lot is full. No spots available.")
        return

    vehicle_num = prompt("Vehicle number (e.g. MH12 AB 1234)")
    if not vehicle_num:
        D.error("Vehicle number cannot be empty.")
        return

    D.blank()
    print("  Select vehicle type:")
    types = list(VEHICLE_LABELS.keys())
    idx = choose([VEHICLE_LABELS[t] for t in types], "Type")
    if idx is None:
        return
    vehicle_type = types[idx]

    ok, result = lot.park_vehicle(vehicle_num, vehicle_type)
    if ok:
        D.print_ticket(result)
    else:
        D.error(result)


def action_remove(lot: ParkingLot):
    D.section("Remove a vehicle")
    active = lot.active_tickets()
    if not active:
        D.info("No vehicles are currently parked.")
        return

    D.print_active_tickets(active)
    D.blank()
    ticket_id = prompt("Enter Ticket ID to check out (e.g. TKT-0001)")
    if not ticket_id:
        D.error("Ticket ID cannot be empty.")
        return

    ok, result = lot.remove_vehicle(ticket_id)
    if ok:
        D.print_receipt(result)
    else:
        D.error(result)


def action_availability(lot: ParkingLot):
    floors = lot.availability_by_floor()
    types  = lot.availability_by_type()
    D.print_availability(floors, types)


def action_active_tickets(lot: ParkingLot):
    D.print_active_tickets(lot.active_tickets())


def action_pricing(_: ParkingLot):
    D.print_pricing()


def action_summary(lot: ParkingLot):
    D.print_summary(lot.summary())


# ── Menu ─────────────────────────────────────────────────────────────────────

MENU = [
    ("Park a vehicle",          action_park),
    ("Remove a vehicle",        action_remove),
    ("Check availability",      action_availability),
    ("View active tickets",     action_active_tickets),
    ("View pricing rules",      action_pricing),
    ("Lot summary",             action_summary),
    ("Exit",                    None),
]


def main():
    lot = ParkingLot()

    D.print_banner()
    D.print_summary(lot.summary())

    while True:
        D.section("Main menu")
        for i, (label, _) in enumerate(MENU, 1):
            icon = ["🚗","🚪","📊","🎫","💰","📋","👋"][i-1]
            print(f"  {D.cyan(str(i))}.  {icon}  {label}")

        raw = prompt("Select option")
        try:
            idx = int(raw) - 1
            if not (0 <= idx < len(MENU)):
                raise ValueError
        except ValueError:
            D.error("Enter a number between 1 and 7.")
            continue

        label, action = MENU[idx]
        if action is None:
            D.blank()
            D.dline()
            print(D.bold(f"{'  Goodbye! Drive safe.  ':^{D.WIDTH}}"))
            D.dline()
            break

        action(lot)

        D.blank()
        prompt("Press Enter to continue")
        D.dline()


if __name__ == "__main__":
    main()
