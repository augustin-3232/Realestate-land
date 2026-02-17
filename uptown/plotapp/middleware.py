from django.utils import timezone
from .models import SubscriptionPlan, UserSubscription

class SubscriptionExpiryMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.user.is_authenticated:
            if hasattr(request.user, 'usersubscription'):
                sub = request.user.usersubscription

                if sub.end_date and timezone.now() > sub.end_date:
                    # Expired → reset to FREE
                    free_plan = SubscriptionPlan.objects.filter(plantype='free').first()
                    if free_plan:
                        sub.plan = free_plan
                        sub.start_date = timezone.now()
                        sub.end_date = None
                        sub.save()

        return self.get_response(request)
