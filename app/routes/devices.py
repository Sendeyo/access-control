from fastapi import APIRouter, status, HTTPException
from app.models import Device, DeviceLog
from app.schemas import DeviceSchema
from icecream import ic



from tortoise.exceptions import DoesNotExist

router = APIRouter()

# CREATE
@router.post("/device", tags=["Devices"], status_code=status.HTTP_201_CREATED)
async def create_device(device : DeviceSchema):
    try:
        new_device = Device(**device.dict())
        await new_device.save()
        return new_device
    except Exception as e:
        # TODO Add logs for the error
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))

# READ
@router.get("/devices", tags=["Devices"])
async def Read_devices():
    try:
        devices = await Device.all()
    except Exception as error:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=error)
    if not devices:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No Device found")
    return devices



@router.get("/device/{id}", tags=["Devices"])
async def Read_device(id : int):
    try:
        device = await Device.get(id=id)
    except Exception as error:
        raise HTTPException(status_code=status.WS_1011_INTERNAL_ERROR, detail=error)
    if not device:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No Device found")
    return device

# READ LOGS

# UPDATE
@router.put("/device/{id}", tags=["Devices"])
async def update_device(id: int, update_device : DeviceSchema):
    try:
        device = await Device.get(id=id)
        if not device:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,  detail=f"No device of id {id} found")
        device.name = update_device.name
        device.mac_address = update_device.mac_address
        device.ip_address = update_device.ip_address
        device.description = update_device.description
        device.active = update_device.active
        await device.save()
        return device
    except DoesNotExist:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"No device with id {id} found")
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))



# DELETE
@router.delete("/device/{id}",  tags=["Devices"], status_code=status.HTTP_204_NO_CONTENT)
async def delete_device(id: int):
    try:
        device = await Device.get(id=id)
        if not device:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"No device of id {id} found")
        await device.delete()
        return
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))
