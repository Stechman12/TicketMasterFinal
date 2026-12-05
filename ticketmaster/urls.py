from django.urls import path

from . import views

app_name = "events"

urlpatterns = [
    path("", views.search, name="search"),
    path("venue/<str:venue_id>/", views.venue_details, name="venue_details"),
    path("saved/", views.saved_list, name="saved_list"),
    path("saved/new/", views.saved_create, name="saved_create"),
    path("saved/<int:pk>/edit/", views.saved_update, name="saved_update"),
    path("saved/<int:pk>/delete/", views.saved_delete, name="saved_delete"),
]
