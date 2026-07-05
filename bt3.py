from fastapi import FastAPI, HTTPException, Response, status
from pydantic import BaseModel, Field
from enum import Enum

app = FastAPI(title="Dedicated Desk Management")

# ==========================
# ENUM
# ==========================

class DeskStatus(str, Enum):
    AVAILABLE = "AVAILABLE"
    UNAVAILABLE = "UNAVAILABLE"
    MAINTENANCE = "MAINTENANCE"


class PaymentStatus(str, Enum):
    PENDING = "PENDING"
    PAID = "PAID"
    CANCELLED = "CANCELLED"


# ==========================
# DATABASE
# ==========================

desks = [
    {
        "id": 1,
        "desk_number": "DSK-A-01",
        "zone": "Zone A - Quiet Space",
        "price_per_day": 150000.0,
        "status": "AVAILABLE"
    },
    {
        "id": 2,
        "desk_number": "DSK-B-02",
        "zone": "Zone B - Creative",
        "price_per_day": 200000.0,
        "status": "AVAILABLE"
    },
    {
        "id": 3,
        "desk_number": "DSK-C-03",
        "zone": "Zone C - Panoramic",
        "price_per_day": 250000.0,
        "status": "MAINTENANCE"
    }
]

bookings = [
    {
        "id": 1,
        "desk_id": 1,
        "customer_name": "Nguyen Van A",
        "booking_date": "2026-07-01",
        "payment_status": "PAID"
    }
]


# ==========================
# SCHEMA
# ==========================

class DeskCreate(BaseModel):
    desk_number: str
    zone: str
    price_per_day: float = Field(..., gt=0)
    status: DeskStatus


class BookingCreate(BaseModel):
    desk_id: int
    customer_name: str
    booking_date: str
    payment_status: PaymentStatus


# ==========================
# DESKS API
# ==========================

@app.post("/desks", status_code=201)
def create_desk(payload: DeskCreate):

    for desk in desks:
        if desk["desk_number"].lower() == payload.desk_number.lower():
            raise HTTPException(
                status_code=400,
                detail="Desk number already exists"
            )

    new_desk = payload.model_dump()

    if desks:
        new_desk["id"] = max(d["id"] for d in desks) + 1
    else:
        new_desk["id"] = 1

    desks.append(new_desk)

    return new_desk


@app.get("/desks")
def get_desks(
    zone_keyword: str = "",
    max_price: float | None = None,
    status: DeskStatus | None = None
):

    result = desks

    if zone_keyword:
        result = [
            d for d in result
            if zone_keyword.lower() in d["zone"].lower()
        ]

    if max_price is not None:
        result = [
            d for d in result
            if d["price_per_day"] <= max_price
        ]

    if status:
        result = [
            d for d in result
            if d["status"] == status
        ]

    return result


@app.get("/desks/{desk_id}")
def get_desk(desk_id: int):

    for desk in desks:
        if desk["id"] == desk_id:
            return desk

    raise HTTPException(
        status_code=404,
        detail="Desk not found"
    )


@app.put("/desks/{desk_id}")
def update_desk(desk_id: int, payload: DeskCreate):

    for index, desk in enumerate(desks):

        if desk["id"] == desk_id:

            for item in desks:
                if (
                    item["desk_number"].lower() == payload.desk_number.lower()
                    and item["id"] != desk_id
                ):
                    raise HTTPException(
                        status_code=400,
                        detail="Desk number already exists"
                    )

            update_data = payload.model_dump()
            update_data["id"] = desk_id

            desks[index] = update_data

            return update_data

    raise HTTPException(
        status_code=404,
        detail="Desk not found"
    )


@app.delete("/desks/{desk_id}", status_code=204)
def delete_desk(desk_id: int):

    for index, desk in enumerate(desks):
        if desk["id"] == desk_id:
            desks.pop(index)
            return Response(status_code=204)

    raise HTTPException(
        status_code=404,
        detail="Desk not found"
    )


# ==========================
# BOOKINGS API
# ==========================

@app.post("/bookings", status_code=201)
def create_booking(payload: BookingCreate):

    desk = None

    for d in desks:
        if d["id"] == payload.desk_id:
            desk = d
            break

    if desk is None:
        raise HTTPException(
            status_code=404,
            detail="Desk not found"
        )

    if desk["status"] != "AVAILABLE":
        raise HTTPException(
            status_code=400,
            detail="Desk is not available"
        )

    for booking in bookings:
        if (
            booking["desk_id"] == payload.desk_id
            and booking["booking_date"] == payload.booking_date
        ):
            raise HTTPException(
                status_code=400,
                detail="This desk has already been booked on this date"
            )

    new_booking = payload.model_dump()

    if bookings:
        new_booking["id"] = max(b["id"] for b in bookings) + 1
    else:
        new_booking["id"] = 1

    bookings.append(new_booking)

    return new_booking


@app.get("/bookings")
def get_bookings():
    return bookings