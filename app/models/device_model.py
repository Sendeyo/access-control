from tortoise import fields, models

class Device(models.Model):
    id = fields.IntField(pk=True)
    name = fields.CharField(max_length=100, unique =True)
    mac_address = fields.CharField(max_length =20, null=True)
    ip_address = fields.CharField(max_length =20, null=True)
    description = fields.CharField(max_length = 100, null=True)
    active = fields.BooleanField(default =True)
    created_at = fields.DatetimeField(auto_now_add=True)  # Automatically set when created
    updated_at = fields.DatetimeField(auto_now =True) # Automatically set when updated

    def __str__(self):
        return self.name



class DeviceLog(models.Model):
    id = fields.IntField(pk=True)
    device = fields.ForeignKeyField(model_name="models.Device", related_name="logs")
    action = fields.CharField(max_length = 100, null=True)
    description = fields.TextField(null=True)
    created_at = fields.DatetimeField(auto_now_add=True)  # Automatically set when created

    def __str__(self):
        return f"{self.device} - {self.action}"
