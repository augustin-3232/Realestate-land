from django.contrib import admin
from .models import *


# Register your models here.
admin.site.register(Plot)
admin.site.register(PropertyImage)
admin.site.register(SubscriptionPlan)
admin.site.register(UserSubscription)
admin.site.register(PlotView)
admin.site.register(SubscriptionOTP)
admin.site.register(PlotDocument)


