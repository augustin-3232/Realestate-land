from django.apps import AppConfig


class PlotappConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'plotapp'


class PlotappConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'plotapp'

    def ready(self):
        from plotapp.models import SubscriptionPlan
        try:
            # Create Free Plan
            SubscriptionPlan.objects.get_or_create(
                plantype='free',
                defaults={
                    'price': 0,
                    'duration_days': None,
                    'description': 'Default free plan for all users'
                }
            )

            # Create Basic Plan
            SubscriptionPlan.objects.get_or_create(
                plantype='basic',
                defaults={
                    'price': 199,
                    'duration_days': 30,
                    'description': 'Upload 5 plots & view 10 plots per month'
                }
            )

            # Create Premium Plan
            SubscriptionPlan.objects.get_or_create(
                plantype='premium',
                defaults={
                    'price': 499,
                    'duration_days': 30,
                    'description': 'Unlimited uploads & views per month'
                }
            )

        except:
            # This prevents errors during migration
            pass

