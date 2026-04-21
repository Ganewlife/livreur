from django.shortcuts import render
from django.http import JsonResponse
from django.views.generic import View, ListView, TemplateView
from django.contrib.auth import login, authenticate, logout 
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.shortcuts import render, redirect, redirect, get_object_or_404
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import Group
from django.contrib.auth.decorators import permission_required
from . import models
from . import forms
import json

User = get_user_model()
# Create your views here.

class RegisterView(View):
    template_name = 'deliveryapp/register.html'
    form_class = forms.SignupForm
    def get(self, request):
        form = self.form_class()
        message = ''
        return render(request, self.template_name, context={'form': form, 'message': message})

    def post(self, request):
        form = self.form_class(request.POST)

        if form.is_valid():
            # new_user = form.save(commit=False)
            if form.cleaned_data:
                """ User.objects.create(
                    nom=request.POST.get("nom"),
                    prenoms=request.POST.get("prenoms"),
                    telephone=request.POST.get("telephone"),
                    adresse=request.POST.get("adresse"),
                    moyen_livraison=request.POST.get("moyen_livraison"),
                    carte_id=request.FILES.get("carte_id"),
                    is_delivery=bool(request.POST.get("is_delivery"))
                ) """
                user = form.save() 
                # user.save() 

                # login(request, user)# on connect l'utilisateur
                return redirect('login')
            else:
                message = 'erreur de données'
                return render(request,self.template_name, context={'form': form,'message': message})
        else:
            message = 'Formulaire invalide'
            # print(form.errors)
            return render(request, 'deliveryapp/register.html', context={'form': form,'message': message})
        
# @permission_required('app.view_commande', raise_exception=True)
class ClientRegister(View):
    # permission_required = 'app.view_client'
    template_name = 'deliveryapp/client_register.html'
    form_class = forms.ClientForm
    def get(self, request):
        form = self.form_class()
        message = ''
        return render(request, self.template_name, context={'form': form, 'message': message})

    def post(self, request):
        form_user = forms.SignupForm(request.POST)
        form = forms.ClientForm(request.POST)
        if form_user.is_valid() and form.is_valid():
            if form_user.cleaned_data and form.cleaned_data:
                user = form_user.save()
                group = Group.objects.get(name="Client")
                user.groups.add(group)
                
                client = form.save(commit=False)
                client.user = user
                client.save()
                messages.success(request, f"Compte créé pour {client.nom} {client.prenoms} !")
                return redirect('login')
            else:
                message = 'erreur de données'
                return render(request,self.template_name, context={'form': form, 'form_user': form_user,'message': message})
        else:
            message = 'Formulaire invalide'
            # print(form.errors)
            return render(request, 'deliveryapp/client_register.html', context={'form': form, 'form_user': form_user,'message': message})
        

class LivreurRegister(View):
    template_name = 'deliveryapp/livreur_register.html'
    form_class = forms.LivreurForm
    def get(self, request):
        form = self.form_class()
        message = ''
        return render(request, self.template_name, context={'form': form, 'message': message})

    def post(self, request):
        form_user = forms.SignupForm(request.POST)
        form = forms.LivreurForm(request.POST)
        if form_user.is_valid() and form.is_valid():
            if form_user.cleaned_data and form.cleaned_data:
                user = form_user.save()
                group = Group.objects.get(name="Livreur")
                user.groups.add(group)
                # if request.user.has_perm('app_label.view_commande'):
                
                livreur = form.save(commit=False)
                livreur.user = user
                livreur.save()
                messages.success(request, f"Compte créé pour {livreur.nom} {livreur.prenoms} !")
                return redirect('login')
            else:
                message = 'erreur de données'
                return render(request,self.template_name, context={'form': form, 'form_user': form_user, 'message': message})
        else:
            message = 'Formulaire invalide'
            # print(form.errors)
            return render(request, 'deliveryapp/livreur_register.html', context={'form': form, 'form_user': form_user, 'message': message})
        
        
""" class LoginPage(View):
    template_name = 'deliveryapp/login.html'
    form_class = forms.LoginForm

    def get(self, request):
        form = self.form_class()
        message = ''
        return render(request, self.template_name, context={'form': form, 'message': message})
        
    def post(self, request):
        form = self.form_class(request.POST)
        if form.is_valid():
            user = authenticate(
                telephone=form.cleaned_data['telephone'],
                password=form.cleaned_data['password'],
            )
            if user is not None:
                login(request, user)
                print("find user")
                

                self.request.session.save()

                return redirect('user_detail')
        print(form.errors)
        message = 'Identifiants invalides.'
        return render(request, self.template_name, context={'form': form, 'message': message}) """

def login_view(request):
    form = forms.LoginForm(data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.get_user()
        login(request, user)
        # messages.success(request, f"Bienvenue {user.nom} !")
        messages.info(request, "Vous êtes déconnecté.")
        
        if request.user.is_superuser:
            return redirect('user_list')
        else:
            return redirect('commande')
    return render(request, 'deliveryapp/login.html', {'form': form})

        
@login_required
def logout_view(request):
    logout(request)
    messages.info(request, "Vous êtes déconnecté.")
    return redirect('login')

        
@login_required
def user_list_view(request):
    # users = User.objects.filter(is_active=True).order_by('-creat_at')
    users = User.objects.filter(is_active=True).select_related('client', 'livreur').order_by('-date_joined')
    return render(request, 'deliveryapp/list.html', {'users': users})


@login_required
def livreur_list_view(request):
    livreurs = models.Livreur.objects.filter(is_active=True).order_by('-creat_at')
    return render(request, 'deliveryapp/livreurs.html', {'livreurs': livreurs})


@login_required
def user_detail_view(request, pk):
    profile_user = get_object_or_404(User, pk=pk)
    form = None
    profil = None
    if request.user.has_perm('deliveryapp.change_client'):
        form_class = forms.ClientForm
        profil = models.Client.objects.get(is_active=True, user=request.user)
    elif request.user.has_perm('deliveryapp.change_livreur'):
        form_class = forms.ProfileUpdateForm
        profil = models.Livreur.objects.get(is_active=True, user=request.user)
    else:
        form_class = forms.SignupForm
    # form_class = forms.ClientForm
        

    # Seul le propriétaire peut modifier son profil
    if request.user == profile_user:
        form = form_class(
            request.POST or None,
            request.FILES or None,
            instance=profil
        )
        if request.method == 'POST' and form.is_valid():
            form.save()
            messages.success(request, "Profil mis à jour avec succès !")
            return redirect('user_detail', pk=pk)
    """ if request.user.has_perm('deliveryapp.change_client'):
        profil = models.Client.objects.get(is_active=True, user=request.user)
    elif request.user.has_perm('deliveryapp.change_livreur'):
        profil = models.Livreur.objects.get(is_active=True, user=request.user) """

    return render(request, 'deliveryapp/profil.html', {
        'profile_user': profile_user,
        'form': form,
        'profil': profil,
    })
    
class CommandeView(LoginRequiredMixin, View):
    template_name = 'deliveryapp/commande.html'
    form_class = forms.CommandeForm
    def get(self, request):
        form = self.form_class()
        message = ''
        if request.user.is_superuser:
            commandes = models.Commande.objects.filter(is_active=True).order_by('-creat_at')
        elif request.user.has_perm('deliveryapp.change_client'):
            client = models.Client.objects.get(is_active=True, user=self.request.user)
            # client = models.Client.objects.filter(is_active=True,user=self.request.user).first()
            commandes = models.Commande.objects.filter(is_active=True, id_client=client).order_by('-creat_at')
        elif request.user.has_perm('deliveryapp.change_livreur'):
            livreur = models.Livreur.objects.get(is_active=True, user=self.request.user)
            # client = models.Client.objects.filter(is_active=True,user=self.request.user).first()
            commandes = models.Commande.objects.filter(is_active=True, id_livreur=livreur).order_by('-creat_at')
            
        # commandes = models.Client.objects.filter(is_active=True, id_client=self.request.user).prefetch_related('livreur_set', 'client_set').order_by('-creat_at')
        # livreur = models.Livreur.objects.filter(user=request.user).first()
        # commandes = models.Commande.objects.filter(id_livreur=livreur, is_active=True).select_related('id_client').order_by('-creat_at')
        return render(request, self.template_name, context={'form': form, 'message': message, 'commandes':commandes})
    
    def post(self, request):
        form = forms.CommandeForm(request.POST)
        if form.is_valid():
            if form.cleaned_data:
                commande = form.save(commit=False)
                auth = self.request.user
                # client = models.Client.objects.filter(is_active=True,user=auth).first()
                client = models.Client.objects.get(is_active=True, user=auth)
                commande.id_client = client
                commande.save()
                return redirect('commande')
            else:
                message = "Données invalide"
                return render(request, self.template_name, contex={'form':form, 'message':message})
        else:
            message = "Formulaire invalide"
            return render(request, self.template_name, context={'form':form, 'message':message})
            

@login_required
def assigner_commande_par_tel(request, commande_id):
    if request.method == "POST":
        telephone = request.POST.get("telephone")
    
        # 1. trouver user
        user = User.objects.filter(telephone=telephone).first()
        if not user:
            messages.error(request, "Aucun livreur avec ce numéro")
            return redirect('commande')

        # 2. trouver livreur
        livreur = models.Livreur.objects.filter(user=user, is_active=True).first()
        if not livreur:
            messages.error(request, "Ce numéro n'appartient pas à un livreur")
            return redirect('commande')

        # 3. assigner commande
        commande = get_object_or_404(models.Commande, id=commande_id)
        """ if commande.id_livreur:
            messages.error(request, "Commande déjà assignée")
            return redirect('commande') """
        commande.id_livreur = livreur
        commande.status = "ASSIGNEE"
        commande.save()

        messages.success(request, "Commande assignée avec succès à "+str(livreur.full_name))

    return redirect('commande')


@login_required
def marquer_livree(request, commande_id):
    if request.method == "POST":
        client = models.Client.objects.filter(is_active=True, user=request.user).first()
        commande = get_object_or_404(models.Commande,id=commande_id,id_client=client)

        commande.status = "LIVREE"
        commande.is_delivery = True
        commande.save()

        # return commande
        return JsonResponse({"success": True})

    return JsonResponse({"success": False, "error": "Méthode non autorisée"}, status=405)

@login_required
def update_commande_status(request, commande_id):
    VALID_TRANSITIONS = {
    "ASSIGNEE": "EN_COURS",
    "EN_COURS": "CONFIRMEE",
    "CONFIRMEE": "LIVREE",
}
    if request.method != "POST":
        return JsonResponse({"success": False, "error": "Méthode non autorisée"}, status=405)

    data = json.loads(request.body)
    new_status = data.get("status")
    # new_status = VALID_TRANSITIONS[new_status]

    commande = get_object_or_404(models.Commande, id=commande_id)

    user = request.user

    # Vérifier les profils
    if request.user.has_perm('deliveryapp.change_client'):
        client = models.Client.objects.filter(user=user).first()
    elif request.user.has_perm('deliveryapp.change_livreur'):
        livreur = models.Livreur.objects.filter(user=user).first()

    # RÈGLES MÉTIER

    # 1. LIVREUR démarre la livraison
    print(commande.status)
    print(new_status)
    if new_status == "EN_COURS":
        if not livreur or commande.id_livreur != livreur:
            return JsonResponse({"success": False, "error": "Non autorisé"}, status=403)

        if commande.status != "ASSIGNEE":
            return JsonResponse({"success": False, "error": "Statut invalide hope"}, status=400)

        commande.status = "EN_COURS"

    # 2. LIVREUR confirme livraison
    elif new_status == "CONFIRMEE":
        if not livreur or commande.id_livreur != livreur:
            return JsonResponse({"success": False, "error": "Non autorisé"}, status=403)

        if commande.status != "EN_COURS":
            return JsonResponse({"success": False, "error": "Statut invalide"}, status=400)

        commande.status = "CONFIRMEE"

    # 3. CLIENT valide livraison finale
    elif new_status == "LIVREE":
        if not client or commande.id_client != client:
            return JsonResponse({"success": False, "error": "Non autorisé"}, status=403)

        if commande.status != "CONFIRMEE":
            return JsonResponse({"success": False, "error": "Statut invalide"}, status=400)

        commande.status = "LIVREE"
        commande.is_delivery = True

    else:
        return JsonResponse({"success": False, "error": "Statut inconnu"}, status=400)

    commande.save()
    return JsonResponse({"success": True, "status": commande.status})