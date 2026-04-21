"""
URL configuration for delivery project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.conf import settings 
from django.urls import path
from django.conf.urls.static import static
from django.urls import path, include
import deliveryapp.views

urlpatterns = [
    path('admin/', admin.site.urls),
    # path('login/', deliveryapp.views.LoginPage.as_view(), name='login'),
    path('accounts/login/',           deliveryapp.views.login_view,      name='login'),
    path('logout/',          deliveryapp.views.logout_view,     name='logout'),
    path('register/', deliveryapp.views.RegisterView.as_view(), name='register'),
    path('client-register/', deliveryapp.views.ClientRegister.as_view(), name='client_register'), 
    path('livreur-register/', deliveryapp.views.LivreurRegister.as_view(), name='livreur_register'), 
    path('livreurs/',           deliveryapp.views.livreur_list_view,  name='livreur_list'),
    path('users/',           deliveryapp.views.user_list_view,  name='user_list'),
    path('users/<int:pk>/',  deliveryapp.views.user_detail_view, name='user_detail'),
    path('commande/',  deliveryapp.views.CommandeView.as_view(), name='commande'),
    path('assigner/<uuid:commande_id>/', deliveryapp.views.assigner_commande_par_tel, name='assigner_commande'),
    path('commande/<uuid:commande_id>/status/', deliveryapp.views.update_commande_status, name='change_status'),
    # path('commandes',  deliveryapp.views.commande_list, name='commande_list'),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
