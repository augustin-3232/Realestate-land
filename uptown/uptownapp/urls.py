from django.urls import path,include
from .import views
from django.conf import settings 
from  django.conf.urls.static import static 
app_name='uptownapp'

urlpatterns = [
    path('',views.index,name='index_page'),
    path('about/',views.about,name='about_page'),
    path('services/',views.services,name='services_page'),
    path('contact/',views.contact,name='contact_page'),
    path('plot/',views.plot,name='plots_page'),
    path('register/',views.register,name='register'),
    path('loginpage/',views.loginpage,name='login_page'),
    path('registeruser/',views.registeruser,name='registeruser'),
    path('loginuser/',views.loginuser,name='loginuser'),
    path('logout/',views.user_logout,name='logoutuser'),
    path('profile/',views.profile,name='profile_page'),
    path('updateprofile/',views.update_profile,name='update_profile'),
    path('plot/<int:id>/', views.plot_detail, name='plot_detail'),
   
    




]+ static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)