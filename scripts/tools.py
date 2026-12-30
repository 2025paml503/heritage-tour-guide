import math, datetime, itertools, hashlib
from typing import Literal, List, Optional
from pydantic import BaseModel, Field, ConfigDict
from data import MON, PLACES
from config import TODAY

Mon = Literal["taj_mahal", "qutub_minar", "red_fort", "india_gate", "charminar"]
Visitor = Literal["indian", "foreign"]

class InfoArgs(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: Mon = Field(description="monument id")

class TimingArgs(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: Mon = Field(description="monument id")
    date: Optional[str] = Field(None, pattern=r"^\d{4}-\d{2}-\d{2}$", description="YYYY-MM-DD to check if open")

class RouteArgs(BaseModel):
    model_config=ConfigDict(extra="forbid")
    start: Literal["connaught_place", "new_delhi_station"] = Field(description="start place id")
    stops: List[Mon] = Field(min_length=1, max_length=4, description="monuments to visit")

class BookArgs(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: Mon = Field(description="monument id")
    date: str = Field(pattern=r"^\d{4}-\d{2}-\d{2}$", description="YYYY-MM-DD")
    visitor: Visitor = Field(description="indian or foreign")
    count: int = Field(ge=1, le=10, description="1-10 tickets to book")

def km(a,b):
    la1, lo1, la2, lo2 = map(math.radians, a + b)
    h = math.sin((la2-la1)/2)**2 + math.cos(la1)*math.cos(la2)*math.sin((lo2-lo1)/2)**2
    return 2*6371*math.asin(math.sqrt(h)) * 1.3 # x1.3 = road factor

def get_monument_info(args: InfoArgs):
    m = MON[args.name]; return dict(id=f"DB:{args.name}", name=m["en"], name_hi=m["hi"], city=m["city"], built=m["year"], built_by=m["by"])

def get_timings_tickets(args: TimingArgs):
    m = MON[args.name]
    date = datetime.datetime.strptime(args.date, "%Y-%m-%d").date() if args.date else TODAY
    open_today = m["closed"].lower() != date.strftime("%A").lower()
    return dict(id=f"DB:{args.name}", name=m["en"], opens=m["open"], closes=m["close"],
                closed_on=m["closed"], fee_inr=m["fee"], date=date.isoformat(), open_today=open_today)

def plan_route(args: RouteArgs):
    stops = [MON[s] for s in args.stops]
    route = [PLACES[args.start]] + stops
    total_distance = sum(km((route[i]["lat"], route[i]["lon"]), (route[i+1]["lat"], route[i+1]["lon"])) for i in range(len(route)-1))
    return dict(id="DB:route", start=route[0]["en"], stops=[s["en"] for s in stops], total_distance_km=round(total_distance, 2))

def book_tickets(args: BookArgs):
    m = MON[args.name]
    fee = m["fee"]["indian"] if args.visitor == "indian" else m["fee"]["foreign"]
    return dict(id=f"DB:{args.name}", booking=True, count=args.count, monument=m["en"], date=args.date,
                total_inn=fee * args.count, name=m["en"], visitor=args.visitor, fee_inr=fee)

TOOL_SPECS = {   # name -> (Model, fn, description, costly)
    "get_monument_info": (InfoArgs, get_monument_info, "Get a monument's name, city, year built and builder.", False),
    "get_timings_and_tickets": (TimingArgs, get_timings_tickets, "Opening hours and ticket fees; optionally check if open on a given date (YYYY-MM-DD).", False),
    "plan_route": (RouteArgs, plan_route, "Plan a tour route from a start place to up to 4 monuments.", False),
    "book_tickets": (BookArgs, book_tickets, "Book 1-10 tickets for a monument on a date.", True)
}

TOOLS = TOOL_SPECS  # name -> (Model, fn, description, costly)

SCHEMAS = [{"type": "function", "function": {"name": n, "description": d, "parameters": M.model_json_schema()}} for n, (M, f, d, c) in TOOL_SPECS.items()]

if __name__ == "__main__":
    print(get_timings_tickets(TimingArgs(name="red_fort", date="2026-12-28")))
    print(plan_route(RouteArgs(start="connaught_place", stops=["qutub_minar", "red_fort"])))
    try: BookArgs(name="taj_mahal", date="tomorrow", visitor="indian", count=50)
    except Exception as e: print("validation works:", str(e).count("validation error"), "errors")
    