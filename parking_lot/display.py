"""
Parking Lot System — Terminal display helpers
"""

from config import PRICING, VEHICLE_LABELS, EXTENDED_RATE_AFTER_HOURS

# ── ANSI colours ─────────────────────────────────────────────────────────────
R  = "\033[0m"        # reset
B  = "\033[1m"        # bold
DIM= "\033[2m"        # dim

FG_GREEN  = "\033[92m"
FG_RED    = "\033[91m"
FG_YELLOW = "\033[93m"
FG_CYAN   = "\033[96m"
FG_BLUE   = "\033[94m"
FG_WHITE  = "\033[97m"
FG_GRAY   = "\033[90m"

BG_GREEN  = "\033[42m"
BG_RED    = "\033[41m"
BG_YELLOW = "\033[43m"
BG_BLUE   = "\033[44m"

def green(s):  return f"{FG_GREEN}{s}{R}"
def red(s):    return f"{FG_RED}{s}{R}"
def yellow(s): return f"{FG_YELLOW}{s}{R}"
def cyan(s):   return f"{FG_CYAN}{s}{R}"
def blue(s):   return f"{FG_BLUE}{s}{R}"
def bold(s):   return f"{B}{s}{R}"
def gray(s):   return f"{FG_GRAY}{s}{R}"
def dim(s):    return f"{DIM}{s}{R}"

WIDTH = 62

def line(char="─"):  print(char * WIDTH)
def dline():         print("═" * WIDTH)
def blank():         print()

def header(title: str):
    dline()
    print(f"{'  🅿  ' + title:^{WIDTH}}")
    dline()

def section(title: str):
    blank()
    print(f" {cyan(bold(title))}")
    print(" " + "─" * (WIDTH - 2))

def success(msg: str): print(f"\n {green('✔')}  {msg}")
def error(msg: str):   print(f"\n {red('✘')}  {msg}")
def info(msg: str):    print(f"\n {cyan('ℹ')}  {msg}")


# ── Specific views ────────────────────────────────────────────────────────────

def print_banner():
    dline()
    print(bold(f"{'  🅿  PARKING LOT MANAGEMENT SYSTEM':^{WIDTH}}"))
    print(dim(f"{'Multi-level smart parking — v1.0':^{WIDTH}}"))
    dline()

def print_summary(s: dict):
    section("Lot summary")
    occ_color = red if s["pct"] >= 80 else yellow if s["pct"] >= 50 else green
    print(f"  {'Total spots':<20} {bold(str(s['total']))}")
    print(f"  {'Available':<20} {green(bold(str(s['free'])))}")
    print(f"  {'Occupied':<20} {red(bold(str(s['taken'])))}")
    print(f"  {'Occupancy':<20} {occ_color(bold(str(s['pct']) + '%'))}")
    print(f"  {'Floors':<20} {s['floors']}")
    print(f"  {'Active tickets':<20} {s['active_tickets']}")

def print_ticket(ticket) -> None:
    section("Parking ticket")
    print(f"  {'Ticket ID':<20} {bold(cyan(ticket.ticket_id))}")
    print(f"  {'Vehicle No.':<20} {bold(ticket.vehicle_num)}")
    print(f"  {'Vehicle type':<20} {VEHICLE_LABELS[ticket.vehicle_type]}")
    print(f"  {'Floor':<20} {ticket.floor_name}")
    print(f"  {'Spot':<20} {ticket.spot_id}")
    from models import fmt_time
    print(f"  {'Entry time':<20} {fmt_time(ticket.entry_time)}")
    p = PRICING[ticket.vehicle_type]
    print(f"  {'Rate':<20} ₹{p['base_rate']}/hr  (₹{p['extended_rate']}/hr after {EXTENDED_RATE_AFTER_HOURS}h)")
    print(f"  {'Daily cap':<20} ₹{p['daily_cap']}")
    blank()
    print(f"  {green('✔ Vehicle parked successfully')}")

def print_receipt(r: dict) -> None:
    section("Checkout receipt")
    print(f"  {'Ticket ID':<20} {bold(cyan(r['ticket_id']))}")
    print(f"  {'Vehicle No.':<20} {bold(r['vehicle_num'])}")
    print(f"  {'Type':<20} {VEHICLE_LABELS[r['vehicle_type']]}")
    print(f"  {'Floor / Spot':<20} {r['floor']}  ·  {r['spot']}")
    print()
    print(f"  {'Entry':<20} {r['entry_time']}")
    print(f"  {'Exit':<20} {r['exit_time']}")
    print(f"  {'Duration':<20} {r['hours_billed']} hrs")
    print()
    print("  " + "─" * (WIDTH - 4))
    print(f"  {'TOTAL FEE':<20} {bold(green('₹' + str(r['fee'])))}")
    print("  " + "─" * (WIDTH - 4))
    blank()
    print(f"  {green('✔ Spot freed. Thank you!')}")

def print_availability(floors_data: list, type_data: dict) -> None:
    SIZE_LABEL = {"S": "Small", "M": "Medium", "L": "Large"}

    section("Floor-wise availability")
    for f in floors_data:
        pct = round((f["taken"] / f["total"] * 100) if f["total"] else 0)
        bar_filled = int(pct / 5)
        bar = green("█" * bar_filled) + gray("░" * (20 - bar_filled))
        status_color = red if pct >= 80 else yellow if pct >= 50 else green
        print(f"\n  {bold(f['floor_name'])}")
        print(f"  {bar}  {status_color(f'{pct}% full')}")
        print(f"  {green(str(f['free']))} free  /  {f['total']} total")
        for sz in ["S","M","L"]:
            d = f["by_size"][sz]
            if d["total"] > 0:
                free_str = green(str(d["free"])) if d["free"] > 0 else red("0")
                print(f"    {SIZE_LABEL[sz]:<10}  {free_str} / {d['total']} spots", end="   ")
        print()

        # Spot map
        print(f"  {'Spot map':}")
        row = "  "
        for spot in sorted(f["spots"], key=lambda s: s.spot_id):
            if spot.occupied:
                cell = red(f"[{spot.spot_id}]")
            else:
                cell = green(f"[{spot.spot_id}]")
            row += cell + " "
        print(row)

    section("Available spots by vehicle type")
    for vtype, count in type_data.items():
        color = green if count > 0 else red
        bar_f = min(count, 20)
        bar = color("▮" * bar_f) + gray("▯" * (20 - bar_f))
        print(f"  {VEHICLE_LABELS[vtype]:<20}  {bar}  {color(bold(str(count)))}")

def print_active_tickets(tickets: list) -> None:
    section("Active parking tickets")
    if not tickets:
        print(f"  {dim('No vehicles currently parked.')}")
        return
    hdr = f"  {'Ticket':<12} {'Vehicle':<16} {'Type':<18} {'Floor/Spot':<18} {'Since'}"
    print(gray(hdr))
    print(gray("  " + "─" * (WIDTH - 2)))
    for t in sorted(tickets, key=lambda x: x.entry_time):
        from models import fmt_time, hours_elapsed
        hrs = round(hours_elapsed(t.entry_time), 1)
        p = PRICING[t.vehicle_type]
        spot_label = f"F{t.floor_id} · {t.spot_id}"
        print(f"  {cyan(t.ticket_id):<20} {t.vehicle_num:<16} "
              f"{VEHICLE_LABELS[t.vehicle_type]:<18} {spot_label:<18} {hrs}h ago")

def print_pricing() -> None:
    section("Pricing rules")
    print(f"  {gray('─'*56)}")
    hdr = f"  {'Type':<20} {'Base /hr':>10} {'After 3h /hr':>14} {'Daily cap':>10}"
    print(bold(hdr))
    print(f"  {gray('─'*56)}")
    for vtype, p in PRICING.items():
        print(f"  {VEHICLE_LABELS[vtype]:<20} {'₹'+str(p['base_rate']):>10} "
              f"{'₹'+str(p['extended_rate']):>14} {'₹'+str(p['daily_cap']):>10}")
    print(f"  {gray('─'*56)}")
    blank()
    print(f"  {dim('• Minimum billing: 30 minutes')}")
    print(f"  {dim('• Extended rate kicks in after 3 hours')}")
    print(f"  {dim('• Daily cap applies per 24-hour period')}")
    print(f"  {dim('• Spot assignment: best-fit (smallest suitable spot)')}")
