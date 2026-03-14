from icecream import ic
from app.models import Card, Device, Access, AccessLog, Log

from tortoise.exceptions import DoesNotExist


async def create_access_log(cat, dev, car, acc, reason):
    try:
        log = AccessLog(category = cat, device = dev, card = car, access = acc, reason = reason)
        await log.save()
    except Exception as e:
        ic(f"ERROR - {e}")


async def check_device(name):
    try:
        device = await Device.get(name=name)
        ic(device)
        if device.active:
            ic("Device active")
        else:
            ic("Device inactive")
        return device
    except DoesNotExist:
        ic("Device not regestered") # TODO
        return False


async def check_card(uid):
    try:
        card = await Card.get(uid=uid)
        ic(card)
        if card.active:
            ic("Card active")
        else:
            ic("Card inactive")
        return card
    except DoesNotExist:
        ic("Card not regestered") # TODO
        return False


async def check_access(type, device):
    try:
        access = await Access.filter(device=device, user_type=type).first()
        ic(access)
        if access:
            return access
        return False
    except Exception as e:
        return False
    

async def clear_cards():
    try:
        card_number = Card.all().count()
        card_number = ""
        await Card.all().delete()
        return f"Deleted all {card_number}"
    except Exception as e:
        return str(e)


async def truncate_database():
    try:
        Card.all().delete()
        Log.all().delete()
        Device.all().delete()
        AccessLog.all().delete()
        
        return f"Deleted all"
    except Exception as e:
        return str(e)
    