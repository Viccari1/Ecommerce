from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.http import HttpResponseForbidden
from rolepermissions.checkers import has_role
from payments.models import OrderItem
from .forms import ProductForm, StoreForm
from .models import Product, Store


def _is_seller(user):
    return has_role(user, 'seller') and not user.is_superuser


@login_required
def my_store(request):
    if not _is_seller(request.user):
        return HttpResponseForbidden()

    store = Store.objects.filter(owner=request.user).first()
    if store is None:
        return redirect('create_store')

    products = Product.objects.filter(store=store)
    context = {'store': store, 'products': products}
    return render(request, 'store_admin/my_store.html', context)


@login_required
def create_store(request):
    if not _is_seller(request.user):
        return HttpResponseForbidden()

    if Store.objects.filter(owner=request.user).exists():
        return HttpResponseForbidden(
            'Erro 403: Você só pode ter uma loja e já possui uma cadastrada.'
        )

    if request.method != 'POST':
        form = StoreForm()
    else:
        form = StoreForm(request.POST, request.FILES)
        if form.is_valid():
            store = form.save(commit=False)
            store.owner = request.user
            store.email = request.user.email
            store.save()
            return redirect('my_store')

    context = {'form': form}
    return render(request, 'store_admin/create_store.html', context)


@login_required
def add_product(request):
    if not _is_seller(request.user):
        return HttpResponseForbidden()

    store = Store.objects.filter(owner=request.user).first()
    if store is None:
        return redirect('create_store')

    if request.method != 'POST':
        form = ProductForm()
    else:
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save(commit=False)
            product.store = store
            product.save()
            return redirect('my_store')

    context = {'form': form}
    return render(request, 'store_admin/add_product.html', context)


@login_required
def edit_product(request, id):
    if not _is_seller(request.user):
        return HttpResponseForbidden()

    product = get_object_or_404(Product, id=id, store__owner=request.user)

    if request.method != 'POST':
        form = ProductForm(instance=product)
    else:
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            return redirect('my_store')

    context = {'form': form, 'product': product}
    return render(request, 'store_admin/edit_product.html', context)


@login_required
@require_POST
def delete_product(request, id):
    if not _is_seller(request.user):
        return HttpResponseForbidden()

    product = get_object_or_404(Product, id=id, store__owner=request.user)
    product.delete()
    return redirect('my_store')


@login_required
def received_orders(request):
    if not _is_seller(request.user):
        return HttpResponseForbidden()

    store = Store.objects.filter(owner=request.user).first()
    if store is None:
        return redirect('create_store')

    order_items = (
        OrderItem.objects.filter(store=store)
        .select_related('order', 'order__buyer', 'product')
        .order_by('-order__created_at')
    )
    context = {'store': store, 'order_items': order_items}
    return render(request, 'store_admin/received_orders.html', context)
