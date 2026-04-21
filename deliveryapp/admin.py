from django.contrib import admin

# Register your models here.
from django.contrib import admin 
from django.contrib.auth import get_user_model
from .models import Client, Livreur, Commande
User = get_user_model()

@admin.register(User) 
class UserAdmin(admin.ModelAdmin):
    list_display = ['telephone','is_active']
    
@admin.register(Client) 
class ClientAdmin(admin.ModelAdmin):
    list_display = ['nom','prenoms', 'adresse','user']
    
@admin.register(Livreur) 
class LivreurAdmin(admin.ModelAdmin):
    list_display = ['nom','prenoms', 'moyen_livraison','description', 'adresse','user']
    
@admin.register(Commande) 
class CommandeAdmin(admin.ModelAdmin):
    list_display = ['description','is_delivery', 'id_client', 'id_livreur', 'creat_at','update_at', 'is_active']