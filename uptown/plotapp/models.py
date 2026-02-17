from django.db import models
from uptownapp.models import CustomUser
from django.utils import timezone
from datetime import timedelta


# Create your models here.
class Plot(models.Model):
    seller_name = models.CharField(blank=True,null=True,max_length=200)
    seller_phone = models.CharField(blank=True,null=True,max_length=20)
    title = models.CharField(blank=True,null=True,max_length=200)
    location = models.CharField(blank=True,null=True,max_length=200)
    cent = models.DecimalField(blank=True,null=True,max_digits=10, decimal_places=2)
    price = models.DecimalField(blank=True,null=True,max_digits=12, decimal_places=2)
    description = models.TextField(blank=True,null=True)
    user=models.ForeignKey(CustomUser,on_delete=models.CASCADE,blank=True,null=True)
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    date=models.DateTimeField(auto_now_add=True,blank=True,null=True)

class PropertyImage(models.Model):
    property=models.ForeignKey(Plot,on_delete=models.CASCADE,blank=True,null=True,related_name='images')
    image=models.ImageField(upload_to='plot_images/',blank=True,null=True)
    date=models.DateTimeField(auto_now_add=True,blank=True,null=True)


class PlotDocument(models.Model):
    property = models.ForeignKey( Plot,on_delete=models.CASCADE,related_name='documents')
    document = models.FileField(upload_to='plot_documents/',blank=True,null=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    
class SubscriptionPlan(models.Model):

    PLAN_CHOICES = [
        ('free', 'Free'),
        ('basic', 'Basic'),
        ('premium', 'Premium'),
    ]

    plantype = models.CharField(max_length=20, choices=PLAN_CHOICES, unique=True)
    price = models.DecimalField(max_digits=6, decimal_places=2)
    duration_days = models.IntegerField(blank=True, null=True) 
    description = models.TextField(blank=True, null=True)

class UserSubscription(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name='usersubscription')
    plan = models.ForeignKey(SubscriptionPlan, on_delete=models.SET_NULL, null=True)
    start_date = models.DateTimeField(default=timezone.now)
    end_date = models.DateTimeField(blank=True, null=True)

class PlotView(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    plot = models.ForeignKey(Plot, on_delete=models.CASCADE)
    view_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} viewed {self.plot.title}"

class SubscriptionOTP(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name="subscription_otps")
    otp = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(blank=True, null=True)
    is_used = models.BooleanField(default=False)
    
    def save(self, *args, **kwargs):
        if not self.expires_at:
            self.expires_at = timezone.now() + timedelta(minutes=5)
        super().save(*args, **kwargs)

    def is_expired(self):
        return timezone.now() > self.expires_at
