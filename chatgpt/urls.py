from django.urls import path
from . import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('', views.index, name='index'),
    path('ask/', views.ask_openai, name='ask_openai'),
    path('ask_image/', views.analyze_image, name='analyze_image'),
    path('ask_internet/', views.internet_completion, name='ask_internet'),
	path("products/", views.product_list, name="product_list"),
	path("products/<slug:slug>/", views.product_detail, name="product_detail"),
	path("cart/add/<int:pk>/", views.cart_add, name="cart_add"),
	path("cart/", views.cart_view, name="cart_view"),
	path("checkout/", views.checkout, name="checkout"),
] + static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)