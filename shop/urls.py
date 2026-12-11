from .views import index, product, store, add_cart, remove_cart, cart, checkout
from django.urls import path

urlpatterns = [
    path('', index, name='index'),
    path('produto/<int:id>', product, name='product'),
    path('loja/<int:id>', store, name='store'),
    path('carrinho/', cart, name='cart'),
    path('carrinho/adicionar/<int:id>', add_cart, name='add_cart'),
    path('carrinho/remover/<int:id>', remove_cart, name='remove_cart'),
    path('carrinho/finalizar/', checkout, name='checkout'),
]
