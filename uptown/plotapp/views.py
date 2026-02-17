from django.shortcuts import render,redirect,get_object_or_404
from .models import *
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
import random
from django.utils.timezone import now

# Create your views here.
def upload_plot(request):
    # Restrict Free users from accessing the upload page
    if not request.user.is_authenticated:
        messages.error(request, "Please login to upload plots.")
        return redirect('uptownapp:login_page')

    if hasattr(request.user, 'usersubscription'):
        plan_type = request.user.usersubscription.plan.plantype
        if plan_type == 'free':
            messages.error(request, "Free users cannot upload plots. Please upgrade your plan.")
            return redirect('uptownapp:subscription_plans')
    else:
        messages.error(request, "You have no active subscription. Please upgrade your plan.")
        return redirect('uptownapp:subscription_plans')

    return render(request, 'myplots/upload_plot.html')
def plotsale(request):
    # Restrict Free users from submitting
    if not request.user.is_authenticated:
        messages.error(request, "Please login to upload plots.")
        return redirect('uptownapp:login_page')
    
    # Get user plan
    try:
        plan_type = request.user.usersubscription.plan.plantype
    except UserSubscription.DoesNotExist:
        plan_type = 'free'

    # Restrict Free users
    if plan_type == 'free':
        messages.error(request, "Free users cannot upload plots. Please upgrade your plan.")
        return redirect('uptownapp:subscription_plans')
    
     # Restrict Basic users to 5 uploads per month
    if plan_type == 'basic':
        now = timezone.now()
        month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        uploaded_count = Plot.objects.filter(user=request.user, date__gte=month_start).count()
        if uploaded_count >= 5:
            messages.error(request, "You have reached your monthly upload limit (5 plots). Please upgrade to Premium for more uploads.")
            return redirect('uptownapp:subscription_plans')
        
    # Proceed with upload for Basic & Premium
    if request.method == 'POST':
        seller_name = request.POST.get('seller_name')
        seller_phone = request.POST.get('seller_phone')
        title = request.POST.get('title')
        location = request.POST.get('location')
        cent = request.POST.get('cent')
        price = request.POST.get('price')
        description = request.POST.get('description')
        images = request.FILES.getlist('images')

        plot = Plot(
            seller_name=seller_name,
            seller_phone=seller_phone,
            title=title,
            location=location,
            cent=cent,
            price=price,
            description=description,
            user=request.user,
            status='pending'
            
        )
        plot.save()

        for i in images:
            PropertyImage.objects.create(property=plot, image=i)
        
        for doc in request.FILES.getlist("documents"):
            PlotDocument.objects.create(property=plot, document=doc)

        messages.success(request, "Plot submitted for verification!")
        return redirect('plotapp:plotsale')

    return render(request, 'myplots/upload_plot.html')
def my_plots(request):
    user = request.user
    plots = Plot.objects.filter(user=user).order_by('-date')
    return render(request, 'myplots/my_plots.html', {'plots': plots})


def update_plot(request,plot_id):
    plot = Plot.objects.get(id=plot_id)

    if request.method == "POST":

        plot.title = request.POST.get('title')
        plot.location = request.POST.get('location')
        plot.price = request.POST.get('price')
        plot.cent = request.POST.get('cent')
        plot.description = request.POST.get('description')
        plot.seller_name = request.POST.get('sellername')
        plot.seller_phone = request.POST.get('sellerphone')
        plot.save()

        delete_img = request.POST.getlist("delete_images")
        if delete_img:
            for img_id in delete_img:
                img_obj = PropertyImage.objects.filter(id=img_id, property=plot).first()
                if img_obj:
                    img_obj.image.delete()
                    img_obj.delete()

        images = request.FILES.getlist("images")
        for img in images:
            PropertyImage.objects.create(plot=plot, image=img)

        messages.success(request, "Plot updated successfully!")
        return redirect("plotapp:my_plots") 



def delete_plot(request, plot_id):
    plot = Plot.objects.get(id=plot_id)

    
    for img in plot.images.all():
        img.image.delete()

    plot.delete()

    messages.success(request, "Plot deleted successfully!")
    return redirect("plotapp:my_plots")



def subscription_plans(request):


    plans = SubscriptionPlan.objects.exclude(plantype='free')

    user_plan = None
    days_left = None

    if request.user.is_authenticated:

        
        if hasattr(request.user, 'usersubscription'):
            user_plan = request.user.usersubscription

            
            if user_plan.end_date:
                remaining = (user_plan.end_date.date() - timezone.now().date()).days
                days_left = remaining if remaining > 0 else 0

    return render(request, 'myplots/subscription_plans.html', {
        'plans': plans,
        'user_plan': user_plan,
        'days_left': days_left
    })


def buy_subscription(request, plan_id):

    if not request.user.is_authenticated:
        return redirect('uptownapp:login_page')

    plan = get_object_or_404(SubscriptionPlan, id=plan_id)
    usr = request.user
    email = usr.email

    otp_value = str(random.randint(100000, 999999))

    try:
        otp_obj = usr.subscription_otps
        otp_obj.otp = otp_value
        otp_obj.created_at = timezone.now()
        otp_obj.expires_at = None 
        otp_obj.is_used = False
        otp_obj.save()

    except SubscriptionOTP.DoesNotExist:
        otp_obj = SubscriptionOTP.objects.create(
            user=usr,
            otp=otp_value
        )

   
    subject = 'Your Subscription Verification Code'
    message = f'Your OTP is {otp_value}. It is valid for 5 minutes.'
    send_mail(subject, message, settings.EMAIL_HOST_USER, [email], fail_silently=False)

    
    request.session['pending_plan_id'] = plan_id

    messages.info(request, "OTP sent to your email. Please verify to activate the subscription.")
    return redirect('plotapp:otp_page')

def otp_page(request):
    return render(request,'myplots/verify_otp.html')


def verify_subscription_otp(request):
    user = request.user
    pending_plan_id = request.session.get('pending_plan_id')

    if not user.is_authenticated or not pending_plan_id:
        messages.error(request, "No subscription in progress.")
        return redirect('plotapp:subscription_plans')

    plan = get_object_or_404(SubscriptionPlan, id=pending_plan_id)

    if request.method == 'POST':
        entered_otp = request.POST.get('otp')

        try:
            otp_obj = user.subscription_otps
        except SubscriptionOTP.DoesNotExist:
            messages.error(request, "No OTP found. Please resend OTP.")
            return redirect('plotapp:verify_subscription_otp')

        if otp_obj.is_used:
            messages.error(request, "This OTP has already been used.")
        elif otp_obj.is_expired():
            messages.error(request, "OTP expired. Please resend OTP.")
        elif otp_obj.otp != entered_otp:
            messages.error(request, "Incorrect OTP. Please try again.")
        else:
        
            otp_obj.is_used = True
            otp_obj.save()


            duration = plan.duration_days or 0
            start_date = timezone.now()
            end_date = start_date + timedelta(days=duration)

            user_sub = getattr(user, 'usersubscription', None)
            if user_sub:
                user_sub.plan = plan
                user_sub.start_date = start_date
                user_sub.end_date = end_date
                user_sub.save()
            else:
                UserSubscription.objects.create(
                    user=user,
                    plan=plan,
                    start_date=start_date,
                    end_date=end_date
                )

           
            del request.session['pending_plan_id']

            messages.success(request, f"You have successfully subscribed to the {plan.plantype.title()} Plan!")
            return redirect('plotapp:subscription_plans')

    return render(request, 'myplots/verify_otp.html')

def resend_subscription_otp(request):
    user = request.user
    pending_plan_id = request.session.get('pending_plan_id')

    if not user.is_authenticated or not pending_plan_id:
        messages.error(request, "No subscription in progress.")
        return redirect('plotapp:subscription_plans')

   
    otp_value = str(random.randint(100000, 999999))

    try:
        otp_obj = user.subscription_otps
        otp_obj.otp = otp_value
        otp_obj.created_at = timezone.now()
        otp_obj.expires_at = None
        otp_obj.is_used = False
        otp_obj.save()
    except SubscriptionOTP.DoesNotExist:
        otp_obj = SubscriptionOTP.objects.create(
            user=user,
            otp=otp_value
        )

    
    subject = "Your Subscription Verification Code"
    message = f"Your new OTP is {otp_value}. It is valid for 5 minutes."
    send_mail(subject, message, settings.EMAIL_HOST_USER, [user.email], fail_silently=False)

    messages.success(request, "A new OTP has been sent to your email.")
    return redirect('plotapp:verify_subscription_otp')
