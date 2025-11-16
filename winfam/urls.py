from django.contrib import admin
from django.urls import path
from . import views
from django.conf.urls.static import static
from django.conf import settings
from .forms import *

urlpatterns = [
    path('', views.login_user, name='login_user'),
    path('logout_user/', views.logout_user, name='logout_user'),
    path('delete_tenant/<int:tenantID>/', views.delete_tenant, name='delete_tenant'),
    path('delete_invoice/<int:invoiceID>/', views.delete_invoice, name='delete_invoice'),
    path('delete_payment/<int:paymentID>/', views.delete_payment, name='delete_payment'),
    path('delete_property/<int:propertyID>/', views.delete_property, name='delete_property'),
    path('delete_utility/<int:utilityID>/', views.delete_utility, name='delete_utility'),
    path('delete_unit/<int:unitID>/', views.delete_unit, name='delete_unit'),

    path('update_tenants/<int:tenants_id>/', views.update_tenants, name='update_tenants'),
    path('dotenantsformupdate/<int:tenants_id>/', views.dotenantsformupdate, name='dotenantsformupdate'),
    path('update_invoice/<int:invoice_id>/', views.update_invoice, name='update_invoice'),
    path('doinvoiceformupdate/<int:invoice_id>/', views.doinvoiceformupdate, name='doinvoiceformupdate'),
    path('update_payments/<int:payments_id>/', views.update_payments, name='update_payments'),
    path('dopaymentsformupdate/<int:payments_id>/', views.dopaymentsformupdate, name='dopaymentsformupdate'),
    path('update_properties/<int:property_id>/', views.update_properties, name='update_properties'),
    path('dopropertyformupdate/<int:property_id>/', views.dopropertyformupdate, name='dopropertyformupdate'),
    path('update_units/<int:unit_id>/', views.update_units, name='update_units'),
    path('dounitformupdate/<int:unit_id>/', views.dounitformupdate, name='dounitformupdate'),
    path('update_utilities/<int:utility_id>/', views.update_utilities, name='update_utilities'),
    path('doutilityformupdate/<int:utility_id>/', views.doutilityformupdate, name='doutilityformupdate'),

    path('dashboard/', views.dashboard, name='dashboard'),
    path('tenantsform/', views.tenantsform, name='tenantsform'),
    path('tenants/', views.tenants, name='tenants'),
    path('aside/', views.aside, name='aside'),
    path('tenants_record/<int:pk>/', views.tenants_record, name='tenants_record'),
    path('payments/', views.payments, name='payments'),
    path('paymentsform/', views.paymentsform, name='paymentsform'),
    path('payments_record/<int:pk>/', views.payments_record, name='payments_record'),
    path('propertyform/', views.propertyform, name='propertyform'),
    path('properties/', views.properties, name='properties'),
    path('property_record/<int:pk>/', views.property_record, name='property_record'),
    path('utilitiesform/', views.utilitiesform, name='utilitiesform'),
    path('utilities/', views.utilities, name='utilities'),
    path('utility_record/<int:pk>/', views.utility_record, name='utility_record'),
    path('invoice/', views.invoice, name='invoice'),
    path('invoiceform/', views.invoiceform, name='invoiceform'),
    path('invoice_record/<int:pk>/', views.invoice_record, name='invoice_record'),
    path('unitform/', views.unitform, name='unitform'),
    path('unit_record/<int:pk>/', views.unit_record, name='unit_record'),
    path('units/', views.units, name='units'),


    path('export/tenants/', views.export_tenants_excel, name='export_tenants_excel'),
    path('export/invoice/', views.export_invoice_excel, name='export_invoice_excel'),
    path('export/payments/', views.export_payments_excel, name='export_payments_excel'),
    path('export/properties/', views.export_properties_excel, name='export_properties_excel'),
    path('export/units/', views.export_units_excel, name='export_units_excel'),
    path('export/utilities/', views.export_utilities_excel, name='export_utilities_excel'),

    ########################################################################################
    path('test/',views.test, name = 'test') 

]
