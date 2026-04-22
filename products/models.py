from django.db import models
from datetime import datetime

# Create your models here.
class Product(models.Model):
    name = models.CharField(max_length=150)
    description = models.TextField()
    price = models.DecimalField(max_digits=6, decimal_places=2)
    photo = models.ImageField(upload_to ='photo/%Y/%m/%d/') #exemple folder photo/2021/04/07/
    is_active = models.BooleanField(default=True)
    public_date = models.DateTimeField(default=datetime.now)


    def __str__(self):
        return self.name

    class Meta:
        ordering = ['public_date'] #order products by ex: public_date

