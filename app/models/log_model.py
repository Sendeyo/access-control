from tortoise import fields,models
from .card_model import Card

# TODO Get rid of this and impliment Users


class Log(models.Model):
    id = fields.IntField(pk=True)
    card = fields.ForeignKeyField(model_name="models.Card", related_name="cards")
    time = fields.IntField()
    stamp = fields.TimeField()
    # point = 
    activity = fields.CharField(max_length=100, null=True)

    def __str__(self):
        return f"{self.time} - "