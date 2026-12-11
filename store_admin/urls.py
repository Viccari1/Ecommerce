from .views import (
    add_product,
    create_store,
    delete_product,
    edit_product,
    my_store,
    received_orders,
)
from django.urls import path
from django.conf.urls.static import static
from django.conf import settings

urlpatterns = [
    path('minha_loja', my_store, name='my_store'),
    path('criar_loja', create_store, name='create_store'),
    path('add_produto', add_product, name='add_product'),
    path('edit_produto/<int:id>', edit_product, name='edit_product'),
    path('deletar_produto/<int:id>', delete_product, name='delete_product'),
    path('pedidos_recebidos', received_orders, name='received_orders'),
]
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
