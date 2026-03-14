from tortoise import fields, models

class Access(models.Model):
    id = fields.IntField(pk=True)
    device = fields.CharField(max_length = 20)
    user_type = fields.CharField(max_length = 20)
    created_at = fields.DatetimeField(auto_now_add=True)  # Automatically set when created
    updated_at = fields.DatetimeField(auto_now =True) # Automatically set when updated

    def __str__(self):
        return f"{self.device} - {self.acess_type}"



# TODO Impliment logs
class AccessLog(models.Model):
    id = fields.IntField(pk=True)
    category = fields.CharField(max_length =  20)
    device = fields.CharField(max_length = 20)
    card = fields.CharField(max_length = 20)
    access = fields.BooleanField()
    reason = fields.CharField(max_length = 200, null = True)
    created_at = fields.DatetimeField(auto_now_add=True)  # Automatically set when created

    def __str__(self):
        return f"{self.card} on {self.device} - {self.access}"

