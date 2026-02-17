from django.contrib import admin
from django.urls import path,include
from . import views
app_name='adminapp'
urlpatterns = [
    path('', views.admin_login, name='admin_login'),
    path('admindashboard', views.admindashboard, name='admindashboard'),
    path('users/', views.user_list, name='user_list'),
    path('subscriptions/', views.subscription_list, name='subscription_list'),
    path("plots/", views.admin_plots, name="admin_plots"),
    path("plots/approve/<int:plot_id>/", views.approve_plot, name="approve_plot"),
    path("plots/reject/<int:plot_id>/", views.reject_plot, name="reject_plot"),
    path('plot/<int:plot_id>/', views.plot_detail_admin, name='plot_detail_admin'),
    path("user/<int:user_id>/", views.view_user, name="view_user"),
    path('users/<int:user_id>/update/', views.update_user, name='update_user'),
    path("user/<int:user_id>/delete/", views.delete_user, name="delete_user"),
    path("user/<int:user_id>/suspend/", views.suspend_user, name="suspend_user"),
    path("user/<int:user_id>/activate/", views.activate_user, name="activate_user"),
    path('logout/', views.admin_logout, name='admin_logout'),






]