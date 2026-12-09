"""Vues de l'application de gestion des utilisateurs."""

from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import MembreForm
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


def erreur_404(request, exception=None):
    """Affiche la page 404 personnalisée."""
    return render(request, "404.html", status=404)
