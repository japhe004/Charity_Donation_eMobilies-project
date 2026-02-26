from django.shortcuts import render,redirect,reverse
from . import forms,models
from django.db.models import Sum,Q
from django.contrib.auth.models import Group
from django.http import HttpResponseRedirect
from django.contrib.auth.decorators import login_required,user_passes_test
from django.conf import settings
from datetime import date, timedelta
from django.core.mail import send_mail
from django.contrib.auth.models import User
from django.contrib.auth import logout as auth_logout
from donor import models as dmodels
from patient import models as pmodels
from donor import forms as dforms
from patient import forms as pforms

def logout_view(request):
    auth_logout(request)
    return render(request, 'blood/logout.html')

def home_view(request):
    x=models.Stock.objects.all()
    print(x)
    if len(x)==0:
        blood1=models.Stock()
        blood1.bloodgroup="Books"
        blood1.save()

        blood2=models.Stock()
        blood2.bloodgroup="Food"
        blood2.save()

        blood3=models.Stock()
        blood3.bloodgroup="Fee Support"
        blood3.save()        

        blood4=models.Stock()
        blood4.bloodgroup="Ladies Requirements"
        blood4.save()

        blood5=models.Stock()
        blood5.bloodgroup="Ladies Clothing"
        blood5.save()

        blood6=models.Stock()
        blood6.bloodgroup="Gents Clothing"
        blood6.save()

        blood7=models.Stock()
        blood7.bloodgroup="Counselling"
        blood7.save()

        blood8=models.Stock()
        blood8.bloodgroup="Others"
        blood8.save()

    if request.user.is_authenticated:
        return HttpResponseRedirect('afterlogin')  
    return render(request,'blood/index.html')

def is_donor(user):
    return user.groups.filter(name='DONOR').exists()

def is_patient(user):
    return user.groups.filter(name='PATIENT').exists()


def afterlogin_view(request):
    if is_donor(request.user):      
        return redirect('/donor/donor-dashboard')
                
    elif is_patient(request.user):
        return redirect('/patient/patient-dashboard')
    else:
        return redirect('/admin-dashboard')

@login_required(login_url='adminlogin')
def admin_dashboard_view(request):
    totalunit=models.Stock.objects.aggregate(Sum('unit'))
    total_sum = totalunit['unit__sum'] if totalunit['unit__sum'] is not None else 0
    try:
        dict={
            'books':models.Stock.objects.get(bloodgroup="Books"),
            'food':models.Stock.objects.get(bloodgroup="Food"),
            'fee_support':models.Stock.objects.get(bloodgroup="Fee Support"),
            'ladies_requirements':models.Stock.objects.get(bloodgroup="Ladies Requirements"),
            'ladies_clothing':models.Stock.objects.get(bloodgroup="Ladies Clothing"),
            'gents_clothing':models.Stock.objects.get(bloodgroup="Gents Clothing"),
            'counselling':models.Stock.objects.get(bloodgroup="Counselling"),
            'others':models.Stock.objects.get(bloodgroup="Others"),
            'totaldonors':dmodels.Donor.objects.all().count(),
            'totalbloodunit':total_sum,
            'totalrequest':models.BloodRequest.objects.all().count(),
            'totalapprovedrequest':models.BloodRequest.objects.all().filter(status='Approved').count()
        }
    except models.Stock.DoesNotExist:
        # If stock items don't exist yet, redirect to admin-blood to set them up
        return redirect('/admin-blood')
    return render(request,'blood/admin_dashboard.html',context=dict)

@login_required(login_url='adminlogin')
def admin_blood_view(request):
    if request.method=='POST':
        bloodgroup = request.POST.get('bloodgroup')
        unit = request.POST.get('unit')
        
        # Validate inputs
        if bloodgroup and unit:
            try:
                unit = int(unit)
                stock = models.Stock.objects.get(bloodgroup=bloodgroup)
                stock.unit = unit
                stock.save()
            except (ValueError, models.Stock.DoesNotExist):
                pass
        
        return HttpResponseRedirect('admin-blood')
    
    try:
        dict={
            'bloodForm':forms.BloodForm(),
            'books':models.Stock.objects.get(bloodgroup="Books"),
            'food':models.Stock.objects.get(bloodgroup="Food"),
            'fee_support':models.Stock.objects.get(bloodgroup="Fee Support"),
            'ladies_requirements':models.Stock.objects.get(bloodgroup="Ladies Requirements"),
            'ladies_clothing':models.Stock.objects.get(bloodgroup="Ladies Clothing"),
            'gents_clothing':models.Stock.objects.get(bloodgroup="Gents Clothing"),
            'counselling':models.Stock.objects.get(bloodgroup="Counselling"),
            'others':models.Stock.objects.get(bloodgroup="Others"),
        }
    except models.Stock.DoesNotExist:
        # Initialize stock items if they don't exist
        stock_items = ["Books", "Food", "Fee Support", "Ladies Requirements", "Ladies Clothing", "Gents Clothing", "Counselling", "Others"]
        for item in stock_items:
            models.Stock.objects.get_or_create(bloodgroup=item, defaults={'unit': 0})
        # Redirect to refresh
        return redirect('/admin-blood')
    
    return render(request,'blood/admin_blood.html',context=dict)


@login_required(login_url='adminlogin')
def admin_donor_view(request):
    donors=dmodels.Donor.objects.all()
    return render(request,'blood/admin_donor.html',{'donors':donors})

@login_required(login_url='adminlogin')
def update_donor_view(request,pk):
    donor=dmodels.Donor.objects.get(id=pk)
    user=dmodels.User.objects.get(id=donor.user_id)
    userForm=dforms.DonorUserForm(instance=user)
    donorForm=dforms.DonorForm(instance=donor)
    mydict={'userForm':userForm,'donorForm':donorForm}
    if request.method=='POST':
        userForm=dforms.DonorUserForm(request.POST,instance=user)
        donorForm=dforms.DonorForm(request.POST,request.FILES,instance=donor)
        if userForm.is_valid() and donorForm.is_valid():
            user=userForm.save()
            user.set_password(user.password)
            user.save()
            donor=donorForm.save(commit=False)
            donor.user=user
            donor.bloodgroup=donorForm.cleaned_data['bloodgroup']
            donor.save()
            return redirect('admin-donor')
    return render(request,'blood/update_donor.html',context=mydict)


@login_required(login_url='adminlogin')
def delete_donor_view(request,pk):
    donor=dmodels.Donor.objects.get(id=pk)
    user=User.objects.get(id=donor.user_id)
    user.delete()
    donor.delete()
    return HttpResponseRedirect('/admin-donor')

@login_required(login_url='adminlogin')
def admin_patient_view(request):
    patients=pmodels.Patient.objects.all()
    return render(request,'blood/admin_patient.html',{'patients':patients})


@login_required(login_url='adminlogin')
def update_patient_view(request,pk):
    patient=pmodels.Patient.objects.get(id=pk)
    user=pmodels.User.objects.get(id=patient.user_id)
    userForm=pforms.PatientUserForm(instance=user)
    patientForm=pforms.PatientForm(instance=patient)
    mydict={'userForm':userForm,'patientForm':patientForm}
    if request.method=='POST':
        userForm=pforms.PatientUserForm(request.POST,instance=user)
        patientForm=pforms.PatientForm(request.POST,request.FILES,instance=patient)
        if userForm.is_valid() and patientForm.is_valid():
            user=userForm.save()
            user.set_password(user.password)
            user.save()
            patient=patientForm.save(commit=False)
            patient.user=user
            patient.bloodgroup=patientForm.cleaned_data['bloodgroup']
            patient.save()
            return redirect('admin-patient')
    return render(request,'blood/update_patient.html',context=mydict)


@login_required(login_url='adminlogin')
def delete_patient_view(request,pk):
    patient=pmodels.Patient.objects.get(id=pk)
    user=User.objects.get(id=patient.user_id)
    user.delete()
    patient.delete()
    return HttpResponseRedirect('/admin-patient')

@login_required(login_url='adminlogin')
def admin_request_view(request):
    requests=models.BloodRequest.objects.all().filter(status='Pending')
    return render(request,'blood/admin_request.html',{'requests':requests})

@login_required(login_url='adminlogin')
def admin_request_history_view(request):
    requests=models.BloodRequest.objects.all().exclude(status='Pending')
    return render(request,'blood/admin_request_history.html',{'requests':requests})

@login_required(login_url='adminlogin')
def admin_donation_view(request):
    donations=dmodels.BloodDonate.objects.all()
    return render(request,'blood/admin_donation.html',{'donations':donations})

@login_required(login_url='adminlogin')
def update_approve_status_view(request,pk):
    req=models.BloodRequest.objects.get(id=pk)
    message=None
    bloodgroup=req.bloodgroup
    unit=req.unit
    
    stock=models.Stock.objects.get(bloodgroup=bloodgroup)
    if stock.unit > unit:
        stock.unit=stock.unit-unit
        stock.save()
        req.status="Approved"
        
    else:
        message="Stock Does Not Have Enough Items To Approve This Request, Only "+str(stock.unit)+" Unit Available"
    req.save()

    requests=models.BloodRequest.objects.all().filter(status='Pending')
    return render(request,'blood/admin_request.html',{'requests':requests,'message':message})

@login_required(login_url='adminlogin')
def update_reject_status_view(request,pk):
    req=models.BloodRequest.objects.get(id=pk)
    req.status="Rejected"
    req.save()
    return HttpResponseRedirect('/admin-request')

@login_required(login_url='adminlogin')
def approve_donation_view(request,pk):
    donation=dmodels.BloodDonate.objects.get(id=pk)
    donation_blood_group=donation.bloodgroup
    donation_blood_unit=donation.unit

    stock=models.Stock.objects.get(bloodgroup=donation_blood_group)
    stock.unit=stock.unit+donation_blood_unit
    stock.save()

    donation.status='Approved'
    donation.save()
    return HttpResponseRedirect('/admin-donation')


@login_required(login_url='adminlogin')
def reject_donation_view(request,pk):
    donation=dmodels.BloodDonate.objects.get(id=pk)
    donation.status='Rejected'
    donation.save()
    return HttpResponseRedirect('/admin-donation')