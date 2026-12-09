"""Routes de l'application membres."""

from django.urls import path

from . import views

app_name = "membres"

urlpatterns = [
    path("", views.index, name="index"),
    path("ajouter/", views.ajouter, name="ajouter"),
    path("inscription/", views.inscription, name="inscription"),
    path("connexion/", views.ConnexionView.as_view(), name="connexion"),
    path("deconnexion/", views.deconnexion, name="deconnexion"),
    path("mon-compte/", views.mon_compte, name="mon_compte"),
    path("mon-compte/supprimer/", views.supprimer_compte, name="supprimer_compte"),
    path("test/", views.test, name="test"),
    path("<int:membre_id>/", views.detail, name="detail"),
    path("<int:membre_id>/modifier/", views.modifier, name="modifier"),
    path("<int:membre_id>/supprimer/", views.supprimer, name="supprimer"),
]
