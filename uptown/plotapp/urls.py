from django.urls import path,include
from .import views
app_name='plotapp'
urlpatterns = [
    path('upload_plot/',views.upload_plot,name='upload_plot'),
    path('plotsale/',views.plotsale,name='plotsale'),
    path('my-plots/', views.my_plots, name='my_plots'),
    path('update_plot/<int:plot_id>/',views.update_plot,name='update_plot'),
    path('delete_plot/<int:plot_id>/',views.delete_plot,name='delete_plot'),
    path('subscriptions/', views.subscription_plans, name='subscription_plans'),
    path('buy-subscription/<int:plan_id>/', views.buy_subscription, name='buy_subscription'),
    path("subscription/verify-otp/", views.verify_subscription_otp, name="verify_subscription_otp"),
    path('resend-otp/', views.resend_subscription_otp, name='resend_subscription_otp'),
    path('otp-page/',views.otp_page,name='otp_page'),

]