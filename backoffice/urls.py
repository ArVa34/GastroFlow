from django.urls import path

from . import views

app_name = "backoffice"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("products/", views.item_list, name="item_list"),
    path("products/add/", views.item_create, name="item_create"),
    path("products/<int:pk>/edit/", views.item_edit, name="item_edit"),
    path("products/<int:pk>/delete/", views.item_delete, name="item_delete"),
    path("categories/", views.category_list, name="category_list"),
    path("categories/add/", views.category_create, name="category_create"),
    path("categories/<int:pk>/edit/", views.category_edit, name="category_edit"),
    path("categories/<int:pk>/delete/", views.category_delete, name="category_delete"),
    path("users/", views.user_list, name="user_list"),
    path("users/add/", views.user_create, name="user_create"),
    path("users/<int:pk>/edit/", views.user_edit, name="user_edit"),
    path("users/<int:pk>/delete/", views.user_delete, name="user_delete"),
    path("messages/", views.message_list, name="message_list"),
    path("messages/<int:pk>/delete/", views.message_delete, name="message_delete"),
]
