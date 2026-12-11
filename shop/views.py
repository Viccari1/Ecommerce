from django.db import transaction
from django.db.models import F, Q
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from payments.models import Order, OrderItem
from store_admin.models import Product, Store
from core.utils import redirect_to_login


def index(request):
    query = request.GET.get('q', '').strip()
    products = Product.objects.select_related('store').all()
    if query:
        products = products.filter(
            Q(name__icontains=query) | Q(description__icontains=query) | Q(store__name__icontains=query)
        )
    context = {'products': products, 'query': query}
    return render(request, 'shop/index.html', context)


def product(request, id):
    product_obj = get_object_or_404(Product.objects.select_related('store'), id=id)
    context = {'product': product_obj}
    return render(request, 'shop/product.html', context)


def store(request, id):
    store_obj = get_object_or_404(Store, id=id)
    context = {
        'store': store_obj,
        'products': Product.objects.filter(store=store_obj),
    }
    if not request.user.is_authenticated or store_obj.owner != request.user:
        return render(request, 'shop/store.html', context)
    return redirect('my_store')


@redirect_to_login
def cart(request):
    raw_cart = request.session.get('cart', {})
    # Suporte retrocompatível caso a sessão antiga tenha salvo uma lista de IDs
    if isinstance(raw_cart, list):
        counts = {}
        for item_id in raw_cart:
            key = str(item_id)
            counts[key] = counts.get(key, 0) + 1
        raw_cart = counts
        request.session['cart'] = raw_cart

    products_qs = Product.objects.filter(id__in=[int(k) for k in raw_cart.keys()]) if raw_cart else Product.objects.none()
    items = []
    total = 0
    for prod in products_qs:
        qty = int(raw_cart.get(str(prod.id), 0))
        if qty > 0:
            prod.quantity = qty
            prod.subtotal = prod.price * qty
            total += prod.subtotal
            items.append(prod)

    context = {'products': items, 'total': total}
    return render(request, 'shop/cart.html', context)


@redirect_to_login
def add_cart(request, id):
    product_obj = get_object_or_404(Product, id=id)
    raw_cart = request.session.get('cart', {})
    if isinstance(raw_cart, list):
        counts = {}
        for item_id in raw_cart:
            key = str(item_id)
            counts[key] = counts.get(key, 0) + 1
        raw_cart = counts

    key = str(product_obj.id)
    current_qty = int(raw_cart.get(key, 0))
    if product_obj.stock == 0 or current_qty < product_obj.stock:
        raw_cart[key] = current_qty + 1
        request.session['cart'] = raw_cart
        request.session.modified = True

    return redirect('cart')


@redirect_to_login
def remove_cart(request, id):
    raw_cart = request.session.get('cart', {})
    if isinstance(raw_cart, dict):
        key = str(id)
        if key in raw_cart:
            del raw_cart[key]
            request.session['cart'] = raw_cart
            request.session.modified = True
    return redirect('cart')


@redirect_to_login
@require_POST
def checkout(request):
    raw_cart = request.session.get('cart', {})
    if not isinstance(raw_cart, dict) or not raw_cart:
        return redirect('cart')

    with transaction.atomic():
        products_qs = Product.objects.select_for_update().select_related('store').filter(
            id__in=[int(k) for k in raw_cart.keys()]
        )
        items_to_create = []
        total = 0

        for prod in products_qs:
            qty = int(raw_cart.get(str(prod.id), 0))
            if qty > 0 and prod.stock >= qty:
                total += prod.price * qty
                items_to_create.append((prod, qty))

        if not items_to_create:
            return redirect('cart')

        order = Order.objects.create(buyer=request.user, total=total, status='confirmado')
        for prod, qty in items_to_create:
            OrderItem.objects.create(
                order=order,
                product=prod,
                store=prod.store,
                quantity=qty,
                unit_price=prod.price,
            )
            Product.objects.filter(id=prod.id).update(
                stock=F('stock') - qty,
                sold=F('sold') + qty,
            )

        request.session['cart'] = {}
        request.session.modified = True

    return render(request, 'shop/order_success.html', {'order': order})
