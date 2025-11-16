from django.shortcuts import render,redirect,get_object_or_404
from . models import *
from django.contrib.auth import authenticate,login,logout
from django.contrib import messages
from django.contrib.auth.models import User
from .models import Properties
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.core.paginator import Paginator
from django.http import JsonResponse
import datetime
import openpyxl
from django.http import HttpResponse


# Create your views here.

def login_user(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        #authenticate
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request,user)
            return redirect("dashboard")
        else:
            messages.error(request,"Invalid username or password")
            return redirect("login_user") 
    return render(request,"winfam/login_user.html")        

def logout_user(request):
    logout(request)
    return redirect('login_user')

@login_required
def dashboard(request):
    tenants = Tenants.objects.all()
    prop = Properties.objects.all()
    context = {
        'units':units,
        'properties':prop,
        'tenants':tenants
    }
    return render (request,'winfam/dashboard.html',context)

##############################################################

def chart(request):
    label = []
    data = []

    # Fetch tenants and their deposits
    tenants = Tenants.objects.order_by('firstname')
    for tenant in tenants:
        label.append(tenant.firstname)
        data.append(float(tenant.deposit))  # Ensure deposit is float


    print("DEBUGGING DATA:")
    print("label:", label)
    print("data:", data)
    context = {
        "label": label, 
        "data": data,
    }
    return render(request, 'winfam/dashboard.html', context)

########################################################################

def properties(request):
    q = request.GET.get('q', '').strip() 

    if q:
        properties = Properties.objects.filter(
            Q(property_name__icontains=q) |  
            Q(property_status__icontains=q)
        )
    else:
        properties = Properties.objects.all()
    
    context = {
        'properties':properties,
        'q':q,

    }
    return render (request,'winfam/properties.html',context)


def units(request):
    q = request.GET.get('q', '').strip() 

    # Filter if there's a search query
    if q:
        unit_all = Units.objects.filter(
            Q(property__property_name__icontains=q) |
            Q(status__icontains=q) |
            Q(unit__icontains=q)
        )
    else:
        unit_all = Units.objects.all()

    # Setup pagination
    p = Paginator(unit_all, 18) 
    page = request.GET.get('page')
    units_p = p.get_page(page)

    current = units_p.number
    total = units_p.paginator.num_pages

    # Dynamic page range (show 5 pages max)
    if total <= 5:
        page_range = range(1, total + 1)
    else:
        if current <= 3:
            page_range = range(1, 6)
        elif current >= total - 2:
            page_range = range(total - 4, total + 1)
        else:
            page_range = range(current - 2, current + 3)

    context = {
        'unit_all': units_p,
        'units_p': units_p,
        'q': q,
        'page_range': page_range
    }
    return render(request, 'winfam/units.html', context)

def payments(request):
    q = request.GET.get('q', '').strip()  

    if q:
        pay = Payments.objects.filter(
            Q(property__property_name__icontains=q) | 
            Q(unit__unit__icontains=q) |
            Q(payment_option__icontains=q)
        )
    else:
        pay = Payments.objects.all()
    context = {
        "payments":pay,
        'q':q
    }
    return render (request,'winfam/payments.html',context)

def utilities(request):
    q = request.GET.get('q', '').strip() 
    if q:
        utility = Utilities.objects.filter(
            Q(property__property_name__icontains=q) | 
            Q(unit__unit__icontains=q) |
            Q(item__icontains=q)
        )
    else:
        utility = Utilities.objects.all()
    context = {
        "utility":utility,
        'q':q
    }
    return render (request,'winfam/utilities.html',context)

def tenants(request):
    q = request.GET.get('q', '').strip()
    
    if q:
        ten = Tenants.objects.filter(
            Q(property__property_name__icontains=q) | 
            Q(unit__unit__icontains=q) |
            Q(firstname__icontains=q) |
            Q(lastname__icontains=q)
        )
    else:
        ten = Tenants.objects.all()

    p = Paginator(ten, 18)
    page = request.GET.get('page')
    tenants_p = p.get_page(page)

    current = tenants_p.number
    total = tenants_p.paginator.num_pages

    if total <= 5:
        page_range = range(1, total + 1)
    else:
        if current <= 3:
            page_range = range(1, 6)
        elif current >= total - 2:
            page_range = range(total - 4, total + 1)
        else:
            page_range = range(current - 2, current + 3)

    context = {
        'tenants': tenants_p, 
        'page_range': page_range,
        'q': q,
    }
    return render(request, 'winfam/tenants.html', context)

def invoice(request):
    q = request.GET.get('q', '').strip() 

    if q:
        invoice = Invoice.objects.filter(
            Q(property__property_name__icontains=q) | 
            Q(unit__unit__icontains=q) |
            Q(payment_option__icontains=q)|
            Q(invoice_status__icontains=q)
        )
    else:
        invoice = Invoice.objects.all()
    context = {
        "invoice":invoice,
    }
    return render (request,'winfam/invoice.html',context)


########################################################################
def tenantsform(request):
    units = Units.objects.all()
    prop = Properties.objects.all()
    context = {
        'units':units,
        'properties':prop
    }
    if request.method == "POST":
        # Retrieve parameters from the form
        tfirstname = request.POST.get('tfirstname')
        tlastname = request.POST.get('tlastname')
        tphone = request.POST.get('tphone')
        tdeposit = request.POST.get('tdeposit')
        tdate = request.POST.get('tdate')
        tproperty = request.POST.get('tproperty')  # This is likely an ID (string)
        tunit = request.POST.get('tunit')
        submit_type = request.POST.get("submit") # This is likely an ID (string)

        try:
            property_instance = Properties.objects.get(id=tproperty)
            unit_instance = Units.objects.get(id=tunit)
        except Properties.DoesNotExist:
            messages.error(request, "Selected property does not exist.")
            return redirect('tenantsform')
        except Units.DoesNotExist:
            messages.error(request, "Selected unit does not exist.")
            return redirect('tenantsform')

     

        # Create the tenant object
        t = Tenants(
            property=property_instance,
            unit=unit_instance,
            firstname=tfirstname,
            lastname=tlastname,
            phone=tphone,
            deposit=tdeposit,
            date=tdate,
        )
        t.save()
        if submit_type == "Save & Add New":
            return redirect("tenantsform")
        messages.success(request, "Tenant added successfully!")
        return redirect('tenants')  
    
    if request.method == "GET" and request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        property_id = request.GET.get('property_id')
        units_for_property = Units.objects.filter(property_id=property_id)
        unit_choices = [{"id": unit.id, "name": unit.unit} for unit in units_for_property]
        return JsonResponse({'units': unit_choices})
    return render (request,'winfam/tenantsform.html',context)

def propertyform(request):
    properties = Properties.objects.all()
    units = Units.objects.all()
    context = {
        'units': units,
        'properties': properties,
    }

    if request.method == "POST":
        propertyname = request.POST.get("propertyname", "").strip()
        unitnumber = request.POST.get("unitnumber", "").strip()
        propertystatus = request.POST.get("propertystatus", "").strip()
        propertydate = request.POST.get("propertydate", "").strip()
        submit_type = request.POST.get("submit")  # Get which button was clicked

        p = Properties(
            property_name=propertyname,
            unit_number=unitnumber,
            property_status=propertystatus,
            property_date=propertydate,
        )
        p.save()
        
        if submit_type == "Save & Add New":
            return redirect("propertyform")  # Redirect back to form for new entry
        return redirect('properties')  # Redirect after saving
    return render (request,'winfam/propertyform.html',context)

def unitform(request):
    prop = Properties.objects.all()
    units = Units.objects.all()
    context = {
        'units':units,
        'properties':prop
    }
    if request.method == "POST":
        property = request.POST.get("property")
        unit = request.POST.get("unitname")
        rent_amount = request.POST.get("rentamount")
        unit_status = request.POST.get("unitstatus")
        date = request.POST.get("date")
        submit_type = request.POST.get("submit")
        property_instance = Properties.objects.get(id=property)

        try:
            property_instance = Properties.objects.get(id=property)
        except Properties.DoesNotExist:
            messages.error(request, "Selected property does not exist.")
            return redirect('unitform')

        u = Units(
            property=property_instance,
            unit = unit,
            rent_amount = rent_amount,
            status = unit_status,
            date = date
        )
        u.save()
        if submit_type == "Save & Add New":
            return redirect("unitform")
        return redirect('units')
    return render(request, 'winfam/unitform.html',context)

def paymentsform(request):
    pay = Payments.objects.all()
    units = Units.objects.all()
    prop = Properties.objects.all()
    context = {
        'payments':pay,
        'units':units,
        'properties':prop
    }
    if request.method == "POST":
        property = request.POST.get("property")
        unit = request.POST.get("unit")
        payment_option = request.POST.get("payoption")
        paid_amount = request.POST.get("paidamount")
        status = request.POST.get("paystatus")
        date = request.POST.get("date")
        submit_type = request.POST.get("submit")

        try:
            property_instance = Properties.objects.get(id=property)
            unit_instance = Units.objects.get(id=unit)
        except Properties.DoesNotExist:
            messages.error(request, "Selected property does not exist.")
            return redirect('paymentsform')
        except Units.DoesNotExist:
            messages.error(request, "Selected unit does not exist.")
            return redirect('paymentsform')


        p = Payments(
            property=property_instance,
            unit=unit_instance,
            payment_option=payment_option,
            paid_amount=paid_amount,
            status=status,
            date=date,
        )
        p.save()
        if submit_type == "Save & Add New":
            return redirect("paymentsform")
        return redirect('payments')
    if request.method == "GET" and request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        property_id = request.GET.get('property_id')
        units_for_property = Units.objects.filter(property_id=property_id)
        unit_choices = [{"id": unit.id, "name": unit.unit} for unit in units_for_property]
        return JsonResponse({'units': unit_choices})
    return render(request, 'winfam/paymentsform.html',context)


def invoiceform(request):
    invoice = Invoice.objects.all()
    units = Units.objects.all()
    properties = Properties.objects.all()
    
    context = {
        'invoice': invoice,
        'units': units,
        'properties': properties
    }
    if request.method == "POST":
        property = request.POST.get("property")
        unit = request.POST.get("unit")
        payment_option = request.POST.get("paymentoption")
        invoice_amount = request.POST.get("invoiceamount")
        invoice_status = request.POST.get("invoicestatus")
        invoice_date = request.POST.get("invoicedate")
        submit_type = request.POST.get("submit")

        try:
            property_instance = Properties.objects.get(id=property)
            unit_instance = Units.objects.get(id=unit)
        except Properties.DoesNotExist:
            messages.error(request, "Selected property does not exist.")
            return redirect('invoiceform')
        except Units.DoesNotExist:
            messages.error(request, "Selected unit does not exist.")
            return redirect('invoiceform')

        i = Invoice(
            property=property_instance,
            unit=unit_instance,
            payment_option=payment_option,
            invoice_amount=invoice_amount,
            invoice_status=invoice_status,
            invoice_date=invoice_date,
        )
        i.save()
        if submit_type == "Save & Add New":
            return redirect("invoiceform")
        return redirect("invoice")
    
    if request.method == "GET" and request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        property_id = request.GET.get('property_id')
        units_for_property = Units.objects.filter(property_id=property_id)
        unit_choices = [{"id": unit.id, "name": unit.unit} for unit in units_for_property]
        return JsonResponse({'units': unit_choices})
    return render(request, 'winfam/invoiceform.html',context)

def utilitiesform(request):
    utilities = Utilities.objects.all()
    units = Units.objects.all()
    properties = Properties.objects.all()
    
    context = {
        'utilities': utilities,
        'units': units,
        'properties': properties
    }
    if request.method == "POST":
        #take all the paremeters from the form by the name
        property = request.POST.get("property")
        unit = request.POST.get("unit")
        item = request.POST.get("item")
        previous_reading = request.POST.get("previousreading")
        current_reading = request.POST.get("currentreading")
        date = request.POST.get("date")
        submit_type = request.POST.get("submit")

        try:
            property_instance = Properties.objects.get(id=property)
            unit_instance = Units.objects.get(id=unit)
        except Properties.DoesNotExist:
            messages.error(request, "Selected property does not exist.")
            return redirect('utilitiesform')
        except Units.DoesNotExist:
            messages.error(request, "Selected unit does not exist.")
            return redirect('utilitiesform')

        u = Utilities(
            property=property_instance,
            unit=unit_instance,
            item=item,
            previous_reading=previous_reading,
            current_reading=current_reading,
            date=date,
        )
        u.save()
        if submit_type == "Save & Add New":
            return redirect("utilitiesform")
        return redirect("utilities")
    
    if request.method == "GET" and request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        property_id = request.GET.get('property_id')
        units_for_property = Units.objects.filter(property_id=property_id)
        unit_choices = [{"id": unit.id, "name": unit.unit} for unit in units_for_property]
        return JsonResponse({'units': unit_choices})
    return render(request, 'winfam/utilitiesform.html',context)


##############################################################

def export_tenants_excel(request):
    tenants = Tenants.objects.all() 

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Tenants"

    ws.append([
        'Property', 'Unit', 'First Name', 'Last Name', 'Phone', 'Deposit', 'Date'
    ])

    for tenant in tenants:
        ws.append([
            tenant.property.property_name,
            tenant.unit.unit,
            tenant.firstname,
            tenant.lastname,
            tenant.phone,
            tenant.deposit,
            tenant.date.strftime('%Y-%m-%d')
        ])

    # Response
    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
    )
    filename = f"tenants_{datetime.datetime.now().strftime('%Y%m%d')}.xlsx"
    response['Content-Disposition'] = f'attachment; filename={filename}'
    wb.save(response)
    return response


def export_invoice_excel(request):
    invoice = Invoice.objects.all()

    # Create workbook
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Invoice"

    # Header row
    ws.append([
        'Property', 'Unit', 'Payment Option', 'Invoice Amount', 'Invoice Status', 'Invoice Date',
    ])

    # Data rows
    for invoice in invoice:
        ws.append([
            invoice.property.property_name,
            invoice.unit.unit,
            invoice.payment_option,
            invoice.invoice_amount,
            invoice.invoice_status,
            invoice.invoice_date.strftime('%Y-%m-%d')
        ])

    # Response
    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
    )
    filename = f"invoice_{datetime.datetime.now().strftime('%Y%m%d')}.xlsx"
    response['Content-Disposition'] = f'attachment; filename={filename}'
    wb.save(response)
    return response


def export_payments_excel(request):
    payments = Payments.objects.all()

    # Create workbook
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Payments"

    # Header row
    ws.append([
        'Property', 'Unit', 'Paid Amount', 'Payment Option', 'Status', 'Date',
    ])

    # Data rows
    for payment in payments:
        ws.append([
            payment.property.property_name,
            payment.unit.unit,
            payment.paid_amount,
            payment.payment_option,
            payment.status,
            payment.date.strftime('%Y-%m-%d')
        ])

    # Response
    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
    )
    filename = f"payments_{datetime.datetime.now().strftime('%Y%m%d')}.xlsx"
    response['Content-Disposition'] = f'attachment; filename={filename}'
    wb.save(response)
    return response


def export_properties_excel(request):
    properties = Properties.objects.all()

    # Create workbook
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Properties"

    # Header row
    ws.append([
        'Property', 'No of Unit', 'Property Status', ' Property Date'
    ])

    # Data rows
    for property in properties:
        ws.append([
            property.property_name,
            property.unit_number,
            property.property_status,
            property.property_date.strftime('%Y-%m-%d')
        ])

    # Response
    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
    )
    filename = f"properties_{datetime.datetime.now().strftime('%Y%m%d')}.xlsx"
    response['Content-Disposition'] = f'attachment; filename={filename}'
    wb.save(response)
    return response

def export_units_excel(request):
    units = Units.objects.all()

    # Create workbook
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Units"

    # Header row
    ws.append([
        'Property', 'Unit', 'Rent Amount', 'Status','Date'
    ])

    # Data rows
    for unit in units:
        ws.append([
            unit.property.property_name,
            unit.unit,
            unit.rent_amount,
            unit.status,
            unit.date.strftime('%Y-%m-%d')
        ])

    # Response
    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
    )
    filename = f"units_{datetime.datetime.now().strftime('%Y%m%d')}.xlsx"
    response['Content-Disposition'] = f'attachment; filename={filename}'
    wb.save(response)
    return response


def export_utilities_excel(request):
    utilities = Utilities.objects.all()

    # Create workbook
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Utilities"

    # Header row
    ws.append([
        'Property', 'Unit', 'Item', 'Previous Reading','Current Reading','Date'
    ])

    # Data rows
    for utility in utilities:
        ws.append([
            utility.property.property_name,
            utility.unit.unit,
            utility.item,
            utility.previous_reading,
            utility.current_reading,
            utility.date.strftime('%Y-%m-%d')
        ])

    # Response
    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
    )
    filename = f"utilities_{datetime.datetime.now().strftime('%Y%m%d')}.xlsx"
    response['Content-Disposition'] = f'attachment; filename={filename}'
    wb.save(response)
    return response



##############################################################
def aside(request):
    return render (request,'aside.html')

def tenants_record(request,pk):
    tenant = Tenants.objects.get(id=pk)
    return render(request,'winfam/tenants_record.html',{'tenant':tenant})

def utility_record(request,pk):
    utility = Utilities.objects.get(id=pk)
    return render(request,'winfam/utility_record.html',{'utility':utility})

def property_record(request,pk):
    property = Properties.objects.get(id=pk)
    return render(request,'winfam/property_record.html',{'property':property})

def unit_record(request,pk):
    unit = Units.objects.get(id=pk)
    return render(request,'winfam/unit_record.html',{'unit':unit})
    
def invoice_record(request,pk):
    invoice = Invoice.objects.get(id=pk)
    return render(request,'winfam/invoice_record.html',{'invoice':invoice})

def payments_record(request,pk):
    pay = Payments.objects.get(id=pk)
    return render(request,'winfam/payments_record.html',{'payments':pay})

#######################################################################

def delete_tenant(request, tenantID):
    e = Tenants.objects.get(pk=tenantID)
    e.delete()
    return redirect("tenants")

def delete_invoice(request, invoiceID):
    e = Invoice.objects.get(pk=invoiceID)
    e.delete()
    return redirect("invoice")

def delete_payment(request, paymentID):
    e = Payments.objects.get(pk=paymentID)
    e.delete()
    return redirect("payments")

def delete_property(request, propertyID):
    e = Properties.objects.get(pk=propertyID)
    e.delete()
    return redirect("properties")

def delete_utility(request, utilityID):
    e = Utilities.objects.get(pk=utilityID)
    e.delete()
    return redirect("utilities")

def delete_unit(request, unitID):
    e = Units.objects.get(pk=unitID)
    e.delete()
    return redirect("units")

 
#######################################################################

def update_tenants(request, tenants_id):
    tenant = Tenants.objects.get(pk=tenants_id)
    properties = Properties.objects.all()
    units = Units.objects.all()
    
    context = {
        'tenant': tenant,
        'properties': properties,
        'units': units,
    }
    return render(request, "winfam/tenants_update.html", context)

def dotenantsformupdate(request, tenants_id):
    if request.method == "POST":
        try:
            tenant = Tenants.objects.get(pk=tenants_id)
            
            # Update fields
            tenant.firstname = request.POST.get("tfirstname")
            tenant.lastname = request.POST.get("tlastname")
            tenant.phone = request.POST.get("tphone")
            tenant.deposit = request.POST.get("tdeposit")
            tenant.date = request.POST.get("tdate")
            
            # Update foreign key relationships
            property_id = request.POST.get("tproperty")
            unit_id = request.POST.get("tunit")
            
            if property_id:
                tenant.property = Properties.objects.get(pk=property_id)
            if unit_id:
                tenant.unit = Units.objects.get(pk=unit_id)
            
            tenant.save()
            messages.success(request, "Tenant updated successfully!")
            
        except Properties.DoesNotExist:
            messages.error(request, "Selected property does not exist")
        except Units.DoesNotExist:
            messages.error(request, "Selected unit does not exist")
        except Exception as e:
            messages.error(request, f"Error updating tenant: {str(e)}")
    
    return redirect('tenants')


def update_invoice(request, invoice_id):
    invoice = Invoice.objects.get(pk=invoice_id)
    properties = Properties.objects.all()
    units = Units.objects.all()
    
    context = {
        'invoice': invoice,
        'properties': properties,
        'units': units,
    }
    return render(request, "winfam/invoice_update.html", context)

def doinvoiceformupdate(request, invoice_id):
    if request.method == "POST":
        try:
            invoice = Invoice.objects.get(id=invoice_id)

            # Get IDs
            property_id = request.POST.get("property")
            unit_id = request.POST.get("unit")

            # Update ForeignKey fields
            if property_id:
                invoice.property = Properties.objects.get(pk=property_id)
            if unit_id:
                invoice.unit = Units.objects.get(pk=unit_id)

            # Update other fields
            invoice.payment_option = request.POST.get("paymentoption")
            invoice.invoice_amount = float(request.POST.get("invoiceamount", 0))
            invoice.invoice_status = request.POST.get("invoicestatus")
            invoice.invoice_date = request.POST.get("invoicedate")

            invoice.save()

            messages.success(request, "Invoice updated successfully!")

        except Properties.DoesNotExist:
            messages.error(request, "Selected property does not exist")
        except Units.DoesNotExist:
            messages.error(request, "Selected unit does not exist")
        except Exception as e:
            messages.error(request, f"Error updating invoice: {str(e)}")

    return redirect('invoice')


def update_payments(request, payments_id):
    payments = Payments.objects.get(pk=payments_id)
    properties = Properties.objects.all()
    units = Units.objects.all()
    
    context = {
        'payments': payments,
        'properties': properties,
        'units': units,
    }
    return render(request, "winfam/payments_update.html", context)

def dopaymentsformupdate(request, payments_id):
    if request.method == "POST":
        try:
            payments = Payments.objects.get(id=payments_id)

            # Get IDs
            property_id = request.POST.get("property")
            unit_id = request.POST.get("unit")

            # Update ForeignKey fields
            if property_id:
                payments.property = Properties.objects.get(pk=property_id)
            if unit_id:
                payments.unit = Units.objects.get(pk=unit_id)

            # Update other fields          
            payments.payment_option = request.POST.get("payoption")
            payments.paid_amount = float(request.POST.get("paidamount", 0))
            payments.status = request.POST.get("paystatus")
            payments.date = request.POST.get("date")

            payments.save()

            messages.success(request, "Payments updated successfully!")

        except Properties.DoesNotExist:
            messages.error(request, "Selected property does not exist")
        except Units.DoesNotExist:
            messages.error(request, "Selected unit does not exist")
        except Exception as e:
            messages.error(request, f"Error updating Payment: {str(e)}")

    return redirect('payments')


def update_properties(request, property_id):
    property = Properties.objects.get(pk=property_id)
    units = Units.objects.all()
    
    context = {
        'property': property,
        'units': units,
    }
    return render(request, "winfam/property_update.html", context)

def dopropertyformupdate(request, property_id):
    if request.method == "POST":
        try:
            property = Properties.objects.get(pk=property_id)
            property.property_name = request.POST.get("propertyname")
            property.unit_number = request.POST.get("unitnumber")
            property.property_status = request.POST.get("propertystatus")
            property.property_date = request.POST.get("propertydate")
            property.save()
            messages.success(request, "Property updated successfully!")
        except Exception as e:
            messages.error(request, f"Failed to update property: {e}")

    return redirect('properties')

def update_units(request, unit_id):
    unit = Units.objects.get(pk=unit_id)
    properties = Properties.objects.all()
    context = {
        'unit': unit,
        'properties': properties,
    }
    return render(request, "winfam/unit_update.html", context)

def dounitformupdate(request, unit_id):
    if request.method == "POST":
        try:
            unit = Units.objects.get(id=unit_id)

            # Get IDs
            property_id = request.POST.get("property")

            # Update ForeignKey fields
            if property_id:
                unit.property = Properties.objects.get(pk=property_id)

            # Update other fields
            unit.unit = request.POST.get("unitname")
            unit.rent_amount = request.POST.get("rentamount")
            unit.status = request.POST.get("unitstatus")
            unit.date = request.POST.get("date")

            unit.save()

            messages.success(request, "Units updated successfully!")

        except Properties.DoesNotExist:
            messages.error(request, "Selected property does not exist")
        except Exception as e:
            messages.error(request, f"Error updating Unit: {str(e)}")

    return redirect('units')


def update_utilities(request, utility_id):
    utility = Utilities.objects.get(pk=utility_id)
    properties = Properties.objects.all()
    units = Units.objects.all()
    
    context = {
        'utility': utility,
        'properties': properties,
        'units': units,
    }
    return render(request, "winfam/utility_update.html", context)

def doutilityformupdate(request, utility_id):
    if request.method == "POST":
        try:
            utility = Utilities.objects.get(id=utility_id)

            # Get IDs
            property_id = request.POST.get("property")
            unit_id = request.POST.get("unit")

            # Update ForeignKey fields
            if property_id:
                utility.property = Properties.objects.get(pk=property_id)
            if unit_id:
                utility.unit = Units.objects.get(pk=unit_id)

            # Update other fields
            utility.item = request.POST.get("item")
            utility.previous_reading = request.POST.get("previousreading")
            utility.current_reading= request.POST.get("currentreading")
            utility.date = request.POST.get("date")

            utility.save()

            messages.success(request, "utilities updated successfully!")

        except Properties.DoesNotExist:
            messages.error(request, "Selected property does not exist")
        except Units.DoesNotExist:
            messages.error(request, "Selected unit does not exist")
        except Exception as e:
            messages.error(request, f"Error updating Utilities: {str(e)}")

    return redirect('utilities')


 
#######################################################################
def test(request):
    return render(request,'winfam/test.html')








    
