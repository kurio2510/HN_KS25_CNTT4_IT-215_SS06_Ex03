from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI()

rooms = [
    {"id": 1, "code": "R101", "name": "Room 101", "capacity": 30, "status": "AVAILABLE"},
    {"id": 2, "code": "R102", "name": "Room 102", "capacity": 20, "status": "AVAILABLE"},
    {"id": 3, "code": "R103", "name": "Room 103", "capacity": 40, "status": "MAINTENANCE"}
]
room_bookings = [
    {
        "id": 1,
        "room_id": 1,
        "class_name": "Python Basic",
        "student_count": 25,
        "date": "2026-07-01",
        "slot": "MORNING"
    }
]

class Room(BaseModel):
    id: int 
    code: str = Field(min_length=1)
    name: str = Field(min_length=1)
    capacity: int = Field(gt=0)
    status: str

class RoomBooking(BaseModel):
    room_id: int
    class_name: str = Field(min_length=1)
    student_count: int = Field(gt=0)
    date: str
    slot: str

@app.post("/rooms")
def create_room(room: Room):
    if room.status not in ["AVAILABLE", "IN_USE", "MAINTENANCE"]:
        raise HTTPException(status_code=400, detail="Invalid status")
    for r in rooms:
        if r["code"] == room.code:
            raise HTTPException(status_code=400, detail="Code already exists")
        elif r["id"] == room.id:
            raise HTTPException(status_code=400, detail="Id already exists")
    rooms.append({
        "id": room.id,
        "code": room.code,
        "name": room.name,
        "capacity": room.capacity,
        "status": room.status
    })
    return {
        "message": "Created room successfully",
        "data": rooms
    }

@app.get("/rooms")
def get_rooms(
        keyword: str | None = None,
        status: str | None = None,
        min_capacity: int | None = None
    ):
    result = []
    for room in rooms:
        if keyword is not None:
            if keyword.lower() not in room["name"].lower() and keyword.lower() not in room["code"].lower():
                continue
        if status is not None and room["status"] != status:
            continue
        if min_capacity is not None and room["capacity"] < min_capacity:
            continue
        result.append(room)
    return result

@app.get("/rooms/{room_id}")
def get_room(room_id: int):
    for room in rooms:
        if room["id"] == room_id:
            return room
    raise HTTPException(status_code=404, detail="Room not found")

@app.put("/rooms/{room_id}")
def update_room(room_id: int, room: Room):
    if room.status not in ["AVAILABLE", "IN_USE", "MAINTENANCE"]:
        raise HTTPException(status_code=400, detail="Invalid status")
    for r in rooms:
        if r["id"] == room_id:
            r["code"] = room.code
            r["name"] = room.name
            r["capacity"] = room.capacity
            r["status"] = room.status
            return r
    raise HTTPException(status_code=404, detail="Room not found")

@app.delete("/rooms/{room_id}")
def delete_room(room_id: int):
    for room in rooms:
        if room["id"] == room_id:
            rooms.remove(room)
            return {"message": "Deleted successfully"}
    raise HTTPException(status_code=404, detail="Room not found")

@app.post("/room-bookings")
def create_booking(booking: RoomBooking):
    if booking.slot not in ["MORNING", "AFTERNOON", "EVENING"]:
        raise HTTPException(status_code=400, detail="Invalid slot")
    room = None
    for r in rooms:
        if r["id"] == booking.room_id:
            room = r
    if room is None:
        raise HTTPException(status_code=404, detail="Room not found")
    if room["status"] != "AVAILABLE":
        raise HTTPException(status_code=400, detail="Room is not available")
    if booking.student_count > room["capacity"]:
        raise HTTPException(status_code=400, detail="Room capacity exceeded")
    for b in room_bookings:
        if (
            b["room_id"] == booking.room_id
            and b["date"] == booking.date
            and b["slot"] == booking.slot
        ):
            raise HTTPException(status_code=400, detail="Room already booked")
    new_booking = booking.model_dump()
    new_booking["id"] = len(room_bookings) + 1
    room_bookings.append(new_booking)
    return new_booking

@app.get("/room-bookings")
def get_bookings():
    return room_bookings