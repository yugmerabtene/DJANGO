"""Routes de l'application membres."""

from django.urls import path

from . import views

app_name = "membres"

urlpatterns = [
    path("", views.index, name="index"),
    path("ajouter/", views.ajouter, name="ajouter"),
    path("test/", views.test, name="test"),
    path("<int:membre_id>/", views.detail, name="detail"),
    path("<int:membre_id>/modifier/", views.modifier, name="modifier"),
    path("<int:membre_id>/supprimer/", views.supprimer, name="supprimer"),
]
