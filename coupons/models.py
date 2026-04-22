from django.db import models
from django.utils import timezone


class Coupon(models.Model):
    code = models.CharField(max_length=50, unique=True)
    discount_percentage = models.PositiveIntegerField()
    is_active = models.BooleanField(default=True)
    expiry_date = models.DateTimeField()

    class Meta:
        ordering = ["-expiry_date"]

    def __str__(self) -> str:
        return self.code

    def is_valid(self) -> bool:
        if not self.is_active:
            return False
        return self.expiry_date >= timezone.now()
