from fastapi import APIRouter,Depends, status, HTTPException
from app.models import Card
from icecream import ic

from app.schemas import CardSchema
from tortoise.exceptions import DoesNotExist
from datetime import datetime

from actions import clear_cards

router = APIRouter()


@router.post("/card", tags=["Cards"], status_code=status.HTTP_201_CREATED)
async def create_card(uid :str, serial: str, type :str):
    try:
        new_card = Card(uid = uid, serial = serial, type = type)
        await new_card.save()
        ic(f"Card {uid} saved.")
        return {"Card" : new_card}
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))
    

@router.get("/cards",tags=["Cards"])
async def get_cards():
    try:
        cards = await Card.all()
    except Exception as error:
        raise HTTPException(status_code=status.WS_1011_INTERNAL_ERROR, detail=error)
    if not cards:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No Cards found")
    return cards


@router.get("/card/{uid}",tags=["Cards"])
async def get_card(uid: str):
    try:
        card = await Card.get(uid = uid)
    except Exception as error:
        raise HTTPException(status_code=status.WS_1011_INTERNAL_ERROR, detail=error)
    if not card:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No Cards found")
    return card



@router.put("/card/{uid}", tags=["Cards"])
async def update_card(uid: str, update_data: CardSchema):
    try:
        card = await Card.get(uid=uid)
    except DoesNotExist:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"No card with UID {uid} found")

    try:
        # Update only provided fields
        update_fields = {}
        for field, value in update_data.dict(exclude_unset=True).items():
            setattr(card, field, value)
            update_fields[field] = value

        # If scans were updated, set last_scan to now
        if "scans" in update_fields:
            card.last_scan = datetime.now()

        await card.save()
        return card
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.delete("/cards/all", tags=["Cards"])
async def delete_cards():
    res = await clear_cards()
    return res