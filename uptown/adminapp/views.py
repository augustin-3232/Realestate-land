from django.shortcuts import render,get_object_or_404,redirect,HttpResponse
from django.contrib import messages
from uptownapp.models import CustomUser
from plotapp.models import *
from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings
from django.db.models.functions import TruncMonth
from django.db.models import Count
from django.utils import timezone
import json
from django.db.models import Sum
from django.contrib.auth import authenticate, login,logout
from django.contrib.auth.decorators import login_required, user_passes_test



# Create your views here.


def admin_login(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)

        if user is not None and user.is_superuser:
            login(request, user)
            return redirect('adminapp:admindashboard')
        else:
            messages.error(request, "Invalid admin credentials")

    return render(request, "dashboard/admin_login.html")

def admin_logout(request):
    logout(request)
    return redirect('adminapp:admin_login')

def is_admin(user):
    return user.is_authenticated and user.is_superuser

@user_passes_test(is_admin)
def admindashboard(request):
    users = CustomUser.objects.filter(is_superuser=False)
    total_users = users.count()
    total_plots = Plot.objects.filter(status='approved').count()
    total_subscriptions = UserSubscription.objects.count()
    revenue =(UserSubscription.objects.select_related('plan').aggregate(total=Sum('plan__price'))['total'] or 0)

    plots_qs = (
        Plot.objects
        .annotate(month=TruncMonth('date'))
        .values('month')
        .annotate(count=Count('id'))
        .order_by('month')
    )

    months = []
    plot_counts = []

    for item in plots_qs:
        months.append(item['month'].strftime('%b %Y'))
        plot_counts.append(item['count'])

    context = {
        'users': users,
        'months': json.dumps(months),
        'plot_counts': json.dumps(plot_counts),
        'total_users': total_users,
        'total_plots': total_plots,
        'total_subscriptions': total_subscriptions,
        'revenue': revenue,
    }

    return render(request, 'dashboard/admindashboard.html', context)

def user_list(request):
    users =CustomUser.objects.filter(is_superuser=False)
    return render(request, "dashboard/user_list.html", {'users': users})
def subscription_list(request):
    subscriptions = UserSubscription.objects.select_related('user', 'plan').all()
    now = timezone.now()
    return render(request, 'dashboard/subscription_list.html', {'subscriptions': subscriptions,'now': now})

def admin_plots(request):
    plots = Plot.objects.all().order_by('-date')
    return render(request, "dashboard/plot_approval.html", {"plots": plots})

def approve_plot(request, plot_id):
    plot = get_object_or_404(Plot, id=plot_id)
    plot.status = 'approved'
    plot.save()
    subject = "Your Plot Listing Has Been Approved"
    message = f"""
Hello {plot.user.username},

Good news! Your plot titled **"{plot.title}"** has been approved by the admin.

Your plot is now visible to buyers on the platform.

Thank you,
PlotZone Team
"""
    send_mail(subject, message, settings.EMAIL_HOST_USER, [plot.user.email], fail_silently=True)

    messages.success(request, "Plot approved successfully and notification sent.")
    return redirect("adminapp:admin_plots")

def reject_plot(request, plot_id):
    plot = get_object_or_404(Plot, id=plot_id)
    plot.status = 'rejected'
    plot.save()
    subject = "Your Plot Listing Has Been Rejected"
    message = f"""
Hello {plot.user.username},

We’re sorry, but your plot titled **"{plot.title}"** has been rejected after review.

You may edit and re-upload the plot with correct details and documents.

Thank you,
PlotZone Team
"""
    send_mail(subject, message, settings.EMAIL_HOST_USER, [plot.user.email], fail_silently=True)

    messages.error(request, "Plot rejected and notification sent.")
    return redirect("adminapp:admin_plots")

def plot_detail_admin(request,plot_id):
    plot=get_object_or_404(Plot,id=plot_id)
    images = plot.images.all()
    documents= plot.documents.all()

    return render(request, 'dashboard/plot_detail_admin.html', {
        'plot': plot,
        'images': images,
        'documents':documents
    })

def view_user(request, user_id):
    user = get_object_or_404(CustomUser, id=user_id)
    plots = Plot.objects.filter(user=user)

    return render(request, "dashboard/user_details.html", {
        "user_details": user,
        "plots": plots
    })

def suspend_user(request, user_id):
    user = get_object_or_404(CustomUser, id=user_id)
    user.is_active = False
    user.save()
    return redirect("adminapp:view_user", user_id=user.id)

def activate_user(request, user_id):
    user = get_object_or_404(CustomUser, id=user_id)
    user.is_active = True
    user.save()
    return redirect("adminapp:view_user", user_id=user.id)

def delete_user(request, user_id):
    user = get_object_or_404(CustomUser, id=user_id)
    user.delete()
    return redirect("adminapp:user_list")


def update_user(request, user_id):
    user = get_object_or_404(CustomUser, id=user_id)

    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        phone = request.POST.get('phone_number')
        status = request.POST.get('status')

        user.username = username
        user.email = email
        user.phone_number = phone
        user.is_active = True if status == "active" else False

        user.save()
        messages.success(request, "User updated successfully!")

        
        return redirect('adminapp:view_user', user_id=user.id)

    return render(request, 'dashboard/update_user.html', {"user": user})


