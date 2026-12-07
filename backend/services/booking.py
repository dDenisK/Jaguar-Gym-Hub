def book_slot(slot_id: int, client_id: int, free_spots: int) -> dict:
    if free_spots <= 0:
        raise ValueError("No free spots available")
    return {"status": "confirmed", "slot_id": slot_id, "client_id": client_id}