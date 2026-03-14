from tortoise import fields,models

class Card(models.Model):
    id = fields.IntField(pk = True)
    uid = fields.CharField(max_length = 20, unique = True)
    serial = fields.CharField(max_length = 20, null=True)
    type = fields.CharField(max_length = 20, default="CUSTOMER")
    active = fields.BooleanField(default=True)
    holder = fields.CharField(max_length = 100, null=True)
    state = fields.CharField(max_length=20, null=True)
    last_scan = fields.DatetimeField(null=True)
    scans = fields.IntField(default=0)
    color = fields.CharField(max_length=20, null=True)
    animation = fields.CharField(max_length=20, null=True)

    def __str__(self):
        return f"{self.uid} - {self.serial}"
    

class Log(models.Model):
    id = fields.IntField(pk=True)
    card = fields.ForeignKeyField(model_name="models.Card", related_name="cards")
    time = fields.IntField()
    stamp = fields.TimeField()
    # point = 
    activity = fields.CharField(max_length=100, null=True)

    def __str__(self):
        return f"{self.time} - "