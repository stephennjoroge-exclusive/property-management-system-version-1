from django.db import models
from django.utils import timezone

class Properties(models.Model):
    property_name = models.CharField(max_length=100)
    unit_number = models.IntegerField()  # Assuming this is the count of units
    property_status = models.CharField(
        max_length=50,
        choices=[
            ("Available", "Available"),
            ("Occupied", "Occupied"),
            ("Under Maintenance", "Under Maintenance"),
        ],
    )
    property_date = models.DateField(default=timezone.now)

    class Meta:
        ordering = ['-property_date']

    def __str__(self):
        return f"{self.property_name}"


class Units(models.Model):
    property = models.ForeignKey(Properties, on_delete=models.CASCADE, related_name="units")
    unit = models.CharField(max_length=255)
    rent_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    status = models.CharField(
        max_length=100,
        choices=[
            ("Available", "Available"),
            ("Occupied", "Occupied"),
            ("Under Maintenance", "Under Maintenance"),
        ],
    )
    date = models.DateField(default=timezone.now)

    class Meta:
        ordering = ['-date']

    def __str__(self):
        return f"{self.unit}"


class Tenants(models.Model):
    property = models.ForeignKey(Properties, on_delete=models.CASCADE, related_name="tenants")
    unit = models.ForeignKey(Units, on_delete=models.CASCADE, related_name="tenants")
    firstname = models.CharField(max_length=50)
    lastname = models.CharField(max_length=50)
    phone = models.CharField(max_length=50)
    deposit = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    date = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['-date']

    def __str__(self):
        return f"{self.firstname}"


class Payments(models.Model):
    property = models.ForeignKey(Properties, on_delete=models.CASCADE, related_name="payments")
    unit = models.ForeignKey(Units, on_delete=models.CASCADE, related_name="payments")
    paid_amount = models.IntegerField()
    payment_option = models.CharField(
        max_length=100,
        choices=[
            ("Mpesa", "Mpesa"),
            ("Equity", "Equity"),
            ("Cash", "Cash"),
        ],
    )
    status = models.CharField(
        max_length=100,
        choices=[
            ("Partially Paid", "Partially Paid"),
            ("Fully Paid", "Fully Paid"),
        ],
    )
    date = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['-date']

    def __str__(self):
        return f"{self.unit} + {self.paid_amount}"

class Invoice(models.Model):
    property = models.ForeignKey(Properties, on_delete=models.CASCADE, related_name="invoice")
    unit = models.ForeignKey(Units, on_delete=models.CASCADE, related_name="invoice")
    payment_option = models.CharField(
        max_length=100,
        choices=[
            ("Mpesa", "Mpesa"),
            ("Equity", "Equity"),
            ("Cash", "Cash"),
        ],
    )
    invoice_amount = models.IntegerField()
    invoice_status = models.CharField(
        max_length=100,
        choices=[
            ("Partially Paid", "Partially Paid"),
            ("Fully Paid", "Fully Paid"),
        ],
    )
    invoice_date = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['-invoice_date']

    def __str__(self):
        return f"{self.property} paid {self.invoice_amount}"
    

class Utilities(models.Model):
    property = models.ForeignKey(Properties, on_delete=models.CASCADE, related_name="utilities")
    unit = models.ForeignKey(Units, on_delete=models.CASCADE, related_name="utilities")
    item = models.CharField(max_length=100)
    previous_reading = models.CharField(max_length=100)
    current_reading = models.CharField(max_length=100)
    date = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ['-date']

    def __str__(self):
        return f"{self.item}"
    
