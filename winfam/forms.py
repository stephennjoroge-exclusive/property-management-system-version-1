from django.forms import ModelForm
from .models import *

class TenantForm(ModelForm):
    class Meta:
        model = Tenants
        fields = "__all__"

