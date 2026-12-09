"""Vues de l'application de gestion des utilisateurs."""

from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import ConnexionForm, InscriptionForm, MembreForm
from .models import Membre


TRIS = {
    "nom": ("nom", "prenom"),
    "prenom": ("prenom", "nom"),
    "recent": ("-date_inscription", "nom"),
    "role": ("role", "nom"),
}


def index(request):
    """Affiche la liste des membres avec recherche, tri et pagination."""
    recherche = request.GET.get("q", "").strip()
    tri = request.GET.get("tri", "nom")
    if tri not in TRIS:
        tri = "nom"

    membres = Membre.objects.all()
    if recherche:
        membres = membres.filter(
            Q(prenom__icontains=recherche)
            | Q(nom__icontains=recherche)
            | Q(email__icontains=recherche)
        )

    membres = membres.order_by(*TRIS[tri])
    paginateur = Paginator(membres, 8)
    page = paginateur.get_page(request.GET.get("page"))

    return render(
        request,
        "membres/index.html",
        {
            "membres": page,
            "page_obj": page,
            "q": recherche,
            "tri": tri,
            "total": paginateur.count,
        },
    )


def detail(request, membre_id):
    """Affiche la fiche complète d'un membre."""
    membre = get_object_or_404(Membre, pk=membre_id)
    return render(request, "membres/details.html", {"membre": membre})


def ajouter(request):
    """Crée un membre à partir du formulaire."""
    if request.method == "POST":
        form = MembreForm(request.POST)
        if form.is_valid():
            membre = form.save()
            messages.success(request, f"{membre} a été ajouté.")
            return redirect("membres:detail", membre_id=membre.pk)
    else:
        form = MembreForm()

    return render(
        request,
        "membres/formulaire.html",
        {"form": form, "titre": "Ajouter un membre", "bouton": "Ajouter"},
    )


def modifier(request, membre_id):
    """Modifie un membre existant."""
    membre = get_object_or_404(Membre, pk=membre_id)

    if request.method == "POST":
        form = MembreForm(request.POST, instance=membre)
        if form.is_valid():
            membre = form.save()
            messages.success(request, f"{membre} a été modifié.")
            return redirect("membres:detail", membre_id=membre.pk)
    else:
        form = MembreForm(instance=membre)

    return render(
        request,
        "membres/formulaire.html",
        {
            "form": form,
            "membre": membre,
            "titre": f"Modifier {membre}",
            "bouton": "Enregistrer",
        },
    )


def supprimer(request, membre_id):
    """Demande confirmation puis supprime un membre."""
    membre = get_object_or_404(Membre, pk=membre_id)

    if request.method == "POST":
        nom = str(membre)
        membre.delete()
        messages.success(request, f"{nom} a été supprimé.")
        return redirect("membres:index")

    return render(
        request,
        "membres/confirmer_suppression.html",
        {"membre": membre},
    )


def test(request):
    """Vue minimale utilisée pour vérifier le routage et le template."""
    return render(
        request,
        "membres/test.html",
        {
            "nombre": Membre.objects.count(),
            "date": timezone.now(),
        },
    )


def inscription(request):
    """Crée un compte utilisateur et connecte immédiatement la personne."""
    if request.user.is_authenticated:
        return redirect("membres:mon_compte")

    if request.method == "POST":
        form = InscriptionForm(request.POST)
        if form.is_valid():
            membre = form.save()
            login(request, membre.utilisateur)
            messages.success(
                request,
                f"Bienvenue {membre.prenom}, votre compte a été créé.",
            )
            return redirect("membres:mon_compte")
    else:
        form = InscriptionForm()

    return render(
        request,
        "membres/inscription.html",
        {"form": form},
    )


class ConnexionView(LoginView):
    """Connexion par adresse e-mail et mot de passe."""

    template_name = "membres/connexion.html"
    authentication_form = ConnexionForm
    redirect_authenticated_user = True


def deconnexion(request):
    """Déconnecte l'utilisateur après un formulaire POST."""
    if request.method == "POST":
        logout(request)
        messages.success(request, "Vous êtes déconnecté.")
    return redirect("membres:index")


@login_required
def mon_compte(request):
    """Affiche le compte de l'utilisateur connecté."""
    membre = getattr(request.user, "membre", None)
    return render(
        request,
        "membres/mon_compte.html",
        {"membre": membre},
    )


@login_required
def supprimer_compte(request):
    """Supprime le compte de l'utilisateur connecté et son membre associé."""
    if request.user.is_superuser:
        messages.error(
            request,
            "Un compte administrateur ne peut pas être supprimé depuis cette page.",
        )
        return redirect("membres:mon_compte")

    if request.method == "POST":
        utilisateur = request.user
        logout(request)
        utilisateur.delete()
        messages.success(request, "Votre compte a été supprimé.")
        return redirect("membres:index")

    return render(request, "membres/supprimer_compte.html")


def erreur_404(request, exception=None):
    """Affiche la page 404 personnalisée."""
    return render(request, "404.html", status=404)
