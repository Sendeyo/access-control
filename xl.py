from app.models import Device, Card, UserType, Access
from icecream import ic

from config import settings
import openpyxl

async def clean_database(): # Function to clean the database for fresh use
    ic("DELETING EVERYTHING ...")
    # TODO Log this action of cleaning everything and by who.
    await Device.all().delete()
    await Card.all().delete()
    await UserType.all().delete()
    await Access.all().delete()
    ic("... DELETED EVERYTHING")

    return {"Message" : "Everything Deleted"}



async def populate_database(): # Function to load the database from an excel sheet.
    try:
        workbook = openpyxl.load_workbook(settings.data_file)
        # sheets = ["Accesses"]
        sheets = ["Devices", "Cards", "UserTypes", "Accesses"]
        for sheet in sheets:
            ic(sheets)
            if sheet == "Devices":
                ic("MESSAGE: Populating Devices")
                devices = workbook[sheet]

                for device in devices.iter_rows(min_row=2, values_only=True):
                    try:
                        name, mac, ip, description, active = device
                        device = Device(name=name, mac_address = mac, ip_address = ip, description=description, active=active)
                        print(f"{device.name} -> saved")
                        await device.save()
                    except Exception as e:
                        ic(e)

            if sheet == "Cards":
                ic("MESSAGE: Populating Cards")
                cards = workbook[sheet]

                for card in cards.iter_rows(min_row=2, values_only=True):
                    try:
                        uid, serial, type, active, color, animation = card
                        card = Card(uid=uid, serial=serial, type=type, active=active, color=color, animation=animation)
                        print(f"{card.uid} -> saved")
                        await card.save()
                    except Exception as e:
                        ic(e)

            if sheet == "UserTypes":
                ic("MESSAGE: Populating UserTypes")
                userTypes = workbook[sheet]

                for userType in userTypes.iter_rows(min_row=2, values_only=True):
                    try:
                        name = userType
                        userType = UserType(name=name)
                        print(f"{userType.name} -> saved")
                        await userType.save()
                    except Exception as e:
                        ic(e)

            
            if sheet == "Accesses":
                ic("MESSAGE: Populating Accesses")
                accesses = workbook[sheet]

                for access in accesses.iter_rows(min_row=2, values_only=True):
                    try:
                        device, userType = access
                        access = Access(device=device, user_type=userType)
                        print(f"{access.device} -> saved")
                        await access.save()
                    except Exception as e:
                        ic(e)

        return "POPULATION DONE"

    except Exception as e:
        # TODO Log Error.
        ic(f"ERROR: {e}")
        return {"Message" : f"{e}"}
    


async def generate_report():
    return