from django.urls import path

from . import views

app_name = "catalog"

urlpatterns = [
    path("shop/", views.item_list, name="item_list"),
    path("shop/category/<int:category_id>/", views.item_list, name="category"),
    path("shop/item/<int:pk>/", views.item_detail, name="item_detail"),
    path("shop/item/<int:pk>/rate/", views.rate_item, name="rate_item"),
]