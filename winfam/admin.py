from django.contrib import admin
from . models import *

# Register your models here.
admin.site.register(Tenants)
admin.site.register(Properties)
admin.site.register(Units)
admin.site.register(Payments)
admin.site.register(Invoice)
admin.site.register(Utilities)

