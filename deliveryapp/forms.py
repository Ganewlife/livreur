from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from django.core.files.uploadedfile import InMemoryUploadedFile
from PIL import Image
import io
from django.contrib.auth.forms import AuthenticationForm
from .models import Livreur, Client, Commande

User = get_user_model()

BS = 'form-control'  # raccourci Bootstrap class


class SignupForm(UserCreationForm):
    
    telephone = forms.CharField(
        widget=forms.TextInput(attrs={"class": "form-control"})
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = (
            "telephone",
            "password1",
            "password2",
        )
        
        
class LivreurForm(forms.ModelForm):

    nom = forms.CharField(
        widget=forms.TextInput(attrs={"class": "form-control"})
    )

    prenoms = forms.CharField(
        widget=forms.TextInput(attrs={"class": "form-control"})
    )

    telephone = forms.CharField(
        widget=forms.TextInput(attrs={"class": "form-control"})
    )

    adresse = forms.CharField(
        widget=forms.TextInput(attrs={"class": "form-control"})
    )

    moyen_livraison = forms.CharField(
        widget=forms.TextInput(attrs={"class": "form-control"})
    )

    class Meta:
        model = Livreur
        fields = (
            "telephone",
            "nom",
            "prenoms",
            "adresse",
            "moyen_livraison",
        )
        

    def clean(self):
        cleaned_data = super().clean()

        nom = cleaned_data.get('nom')
        prenoms = cleaned_data.get('prenoms')
        moyen = cleaned_data.get('moyen_livraison')

        allowed_moyen = ['BICYCLETE', 'TRICYCLE', 'VOITURE', 'CAMION', 'BUS']

        if not nom or not str(nom).strip():
            raise forms.ValidationError("Le nom est requis")

        if not prenoms or not str(prenoms).strip():
            raise forms.ValidationError("Le prénom est requis")

        if moyen not in allowed_moyen:
            raise forms.ValidationError("Le moyen de livraison spécifié n'est pas valide")

        return cleaned_data        
        
        
        
class ClientForm(forms.ModelForm):

    # nom = forms.CharField(
    #     widget=forms.TextInput(attrs={"class": "form-control"})
    # )

    # prenoms = forms.CharField(
    #     widget=forms.TextInput(attrs={"class": "form-control"})
    # )

    # telephone = forms.CharField(
    #     widget=forms.TextInput(attrs={"class": "form-control"})
    # )

    # adresse = forms.CharField(
    #     widget=forms.TextInput(attrs={"class": "form-control"})
    # )

    class Meta:
        model = Client
        fields = (
            "nom",
            "prenoms",
            "adresse",
        )
        widgets = {
            'nom':             forms.TextInput(attrs={'class': BS}),
            'prenoms':         forms.TextInput(attrs={'class': BS}),
            'adresse':         forms.TextInput(attrs={'class': BS}),
        }
        
    def clean(self):
        cleaned_data = super().clean()
        
        nom = self.cleaned_data.get('nom')
        prenoms = self.cleaned_data.get('prenoms')
        
        if not nom or not str(nom).strip():
            raise forms.ValidationError("Le nom est requis")
        
        if not prenoms or not str(prenoms).strip():
            raise forms.ValidationError("Le prenoms est requis")
        
        return cleaned_data



""" class LoginForm(forms.Form):
    telephone = forms.CharField(
        widget=forms.TextInput(
            attrs={
                "placeholder": "+22901XXXXXXXX",
                "class": "form-control rounded-pill"
            }
        )
    )
    password = forms.CharField(
        widget=forms.PasswordInput(
            attrs={
                "placeholder": "Mot de passe",
                "class": "form-control rounded-pill"
            }
        )
    ) """
    

class LoginForm(AuthenticationForm):
    username = forms.CharField(
        label="Téléphone",
        widget=forms.TextInput(attrs={'class': BS, 'placeholder': '+229 XXXXXXXX'})
    )
    password = forms.CharField(
        label="Mot de passe",
        widget=forms.PasswordInput(attrs={'class': BS, 'placeholder': 'Mot de passe'})
    )
    
class ProfileUpdateForm(forms.ModelForm):
    """MAJ profil + upload carte ID avec redimensionnement"""

    class Meta:
        model = Livreur
        fields = ['nom', 'prenoms', 'adresse', 'moyen_livraison', 'carte_id']
        widgets = {
            'nom':             forms.TextInput(attrs={'class': BS}),
            'prenoms':         forms.TextInput(attrs={'class': BS}),
            'adresse':         forms.TextInput(attrs={'class': BS}),
            'moyen_livraison': forms.Select(attrs={'class': BS}),
            'carte_id':        forms.FileInput(attrs={'class': BS, 'accept': 'image/*'}),
        }

    def clean_carte_id(self):
        image = self.cleaned_data.get('carte_id')

        if not image:
            return image

        # Vérification format
        allowed = ['image/jpeg', 'image/png', 'image/webp']
        if hasattr(image, 'content_type') and image.content_type not in allowed:
            raise forms.ValidationError("Format accepté : JPG, PNG, WEBP uniquement.")

        # Redimensionnement avec Pillow
        img = Image.open(image)
        img = img.convert('RGB')  # Forcer RGB (évite les PNG RGBA)

        # Resize : max 800x600, conserve le ratio
        img.thumbnail((800, 600), Image.LANCZOS)

        output = io.BytesIO()
        img.save(output, format='JPEG', quality=85)
        output.seek(0)

        return InMemoryUploadedFile(
            output,
            'ImageField',
            f"{image.name.split('.')[0]}.jpg",
            'image/jpeg',
            output.getbuffer().nbytes,
            None
        )

        
class CommandeForm(forms.ModelForm):
    description = forms.CharField(
        widget=forms.TextInput(attrs={"class": "form-control"})
    )
    class Meta:
        model = Commande
        fields = (
            'description',
        )