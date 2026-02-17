from django.shortcuts import render, redirect,get_object_or_404
from .models import CustomUser
from django.contrib import messages
from django.contrib.auth import login,logout,authenticate
from plotapp.models import *
from django.contrib.auth.decorators import login_required


# Create your views here.
def index(request):
    if request.user.is_authenticated:
        plots = Plot.objects.filter(status="approved").exclude(user=request.user)
    else:
        plots = Plot.objects.filter(status="approved")
        
    context = {
        'plots': plots
    }
    return render(request,'index.html',context)

def about(request):
    return render(request,'about.html')
def services(request):
    return render(request,'services.html')
def contact(request):
    return render(request,'contact.html')
def plot(request): 
    if request.user.is_authenticated:
        plots = Plot.objects.filter(status="approved").exclude(user=request.user)
    else:
        plots = Plot.objects.filter(status="approved")
        
    context = {
        'plots': plots
    }
    return render(request, 'plot.html', context)

def register(request):
    return render(request,'register.html')
def loginpage(request):
    return render(request,'login.html')

def profile(request):
    return render(request,'profile.html')

def registeruser(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        address = request.POST.get('address')
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')
        if CustomUser.objects.filter(username=username).exists():
            messages.error(request, 'Username already taken')
            return redirect('uptownapp:register')
        elif CustomUser.objects.filter(email=email).exists():
            messages.error(request, 'Email already registered')
            return redirect('uptownapp:register')
        elif password1 != password2:
            messages.error(request, 'Passwords do not match')
            return redirect('uptownapp:register')
        else:
            user = CustomUser.objects.create_user(
                username=username,
                email=email,
                phone_number=phone,
                address=address,
                password=password1
            )
            user.save()
            return redirect('uptownapp:login_page')

def loginuser(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            
            login(request,user)
            if not hasattr(user, 'usersubscription'):
                free_plan = SubscriptionPlan.objects.filter(plantype='free').first()
                if free_plan:
                    UserSubscription.objects.create(
                        user=user,
                        plan=free_plan,
                        start_date=timezone.now(),
                        end_date=timezone.now() + timezone.timedelta(days=free_plan.duration_days or 0)
                    )
            return redirect('uptownapp:index_page')
        else:
            return redirect('uptownapp:login_page')
def user_logout(request):
    logout(request)
    return redirect('uptownapp:index_page')

def update_profile(request):
    if request.method == 'POST':
        user = request.user
        phone = request.POST.get('phone_number')
        address = request.POST.get('address')
        profile_picture = request.FILES.get('profile_image')
        user.phone_number = phone
        user.address = address
        if profile_picture:
            user.profile_picture = profile_picture
        
        user.save()
        messages.success(request, 'Profile updated successfully')
        return redirect('uptownapp:profile_page')

@login_required(login_url='uptownapp:login_page')
def plot_detail(request, id):
    plot = get_object_or_404(Plot, id=id)
    images = plot.images.all()

    user_plan = 'free'
    can_view_details = False
    
    if plot.user == request.user:
        can_view_details = True
    else:
        try:
            user_subscription = request.user.usersubscription
            user_plan = user_subscription.plan.plantype
            start_date = user_subscription.start_date
        except UserSubscription.DoesNotExist:
            user_plan = 'free'


        if user_plan == 'premium':
            can_view_details = True
        elif user_plan == 'basic':
               
            existing_view = PlotView.objects.filter(user=request.user,plot=plot,view_date__gte=start_date).first()
            views_count = PlotView.objects.filter(user=request.user, view_date__gte=start_date).count()

            if existing_view:
                can_view_details = True
            elif views_count < 10:
                can_view_details = True
                PlotView.objects.create(user=request.user, plot=plot)
            else:
                can_view_details = False
        elif user_plan == 'free':
            can_view_details = False


    context = {
        'plot': plot,
        'images': images,
        'user_plan': user_plan,
        'can_view_details': can_view_details,
    }
    return render(request, 'plot_detail.html', context)
  

