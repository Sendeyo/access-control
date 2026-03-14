from tortoise import fields, models


class UserType(models.Model):
    id = fields.IntField(pk=True)
    name = fields.CharField(max_length = 100, unique = True)

    def __str__(self):
        return self.name
