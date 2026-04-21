from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings
import uuid


# Create your models here.

from django.contrib.auth.models import BaseUserManager

class UserManager(BaseUserManager):

    def create_user(self, telephone, password=None, **extra_fields):
        if not telephone:
            raise ValueError("Le téléphone est obligatoire")

        user = self.model(telephone=telephone, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, telephone, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)

        return self.create_user(telephone, password, **extra_fields)

class User(AbstractUser):
    username = None
    telephone = models.CharField(max_length=15, null=False, blank=False, unique=True)
    is_delivery = models.BooleanField(default=False)
    
    creat_at = models.DateTimeField(auto_now_add=True, editable=False)
    update_at = models.DateTimeField(auto_now=True)
    is_staff = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True, auto_created=True)
    is_superuser = models.BooleanField(default=False)

    USERNAME_FIELD = 'telephone' 
    REQUIRED_FIELDS = [] 
    
    objects = UserManager()
    
    
class Livreur(models.Model):
    MOYEN_MOBILE = (
        ("BICYCLETE", 'Bicyclete'),
        ("TRICYCLE", 'Tricycle'),
        ("VOITURE", 'Voiture'),
        ("CAMION", 'Camion'),
        ("BUS", 'Bus'),
    )
    nom = models.CharField(max_length=50, blank=False, null=False)
    prenoms = models.CharField(max_length=65, blank=False, null=False)
    adresse = models.CharField(max_length=60, blank=True,null=True)
    moyen_livraison = models.CharField(choices=MOYEN_MOBILE, max_length=11, blank=True, null=True)
    description = models.CharField(max_length=40, blank=True, null=True)
    carte_id = models.ImageField(upload_to='idcard/')
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=False, blank=False, related_name='client')
    
    is_active = models.BooleanField(default=True, auto_created=True)
    creat_at = models.DateTimeField(auto_now_add=True)
    update_at = models.DateTimeField(auto_now=True)
    
    @property
    def full_name(self):
        return f"{self.nom} {self.prenoms}"
    
    def __str__(self) -> str:
        return self.nom+" "+self.prenoms
    
    
class Client(models.Model):
    nom = models.CharField(max_length=50, blank=False, null=False)
    prenoms = models.CharField(max_length=65, blank=False, null=False)
    adresse = models.CharField(max_length=60, blank=True,null=True)
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=False, blank=False, related_name='livreur')
    
    is_active = models.BooleanField(default=True, auto_created=True)
    creat_at = models.DateTimeField(auto_now_add=True)
    update_at = models.DateTimeField(auto_now=True)
    
    @property
    def full_name(self):
        return f"{self.nom} {self.prenoms}"
    
    def __str__(self) -> str:
        return self.nom+" "+self.prenoms
    
    
class Commande(models.Model):
    STATUS_CHOICES = (
    ("EN_ATTENTE", "En attente"),
    ("ASSIGNEE", "Assignée"),
    ("EN_COURS", "En cours"),
    ("CONFIRMEE", "Confirmée"),
    ("LIVREE", "Livrée"),
    )
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    id_client = models.ForeignKey(Client, on_delete=models.PROTECT, null=False, blank=False)
    id_livreur = models.ForeignKey(Livreur, on_delete=models.PROTECT, null=True, blank=True)
    description = models.CharField(max_length=255, blank=False, null=False)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="EN_ATTENTE")
    is_delivery = models.BooleanField(default=False)
    
    is_active = models.BooleanField(default=True, auto_created=True)
    creat_at = models.DateTimeField(auto_now_add=True)
    update_at = models.DateTimeField(auto_now=True)