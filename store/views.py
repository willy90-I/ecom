from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.db.models import Q
import json
import datetime
from .models import * 
from .utils import cookieCart, cartData, guestOrder
from django.core.paginator import Paginator


def store(request):
    category_id = request.GET.get('category')
    query = request.GET.get('q')

    products = Product.objects.all()

    if query:
        products = products.filter(
            Q(name__icontains=query) | 
            Q(category__name__icontains=query)
        )

    if category_id:
        products = products.filter(category_id=category_id)

    paginator = Paginator(products, 8)  
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    data = cartData(request)
    cartItems = data['cartItems']

    categories = Category.objects.all()

    context = {
        'page_obj': page_obj,
        'cartItems': cartItems,
        'categories': categories,
        'selected_category': int(category_id) if category_id else None,
        'query': query if query else ''
    }
    return render(request, 'store/store.html', context)



def detail(request, myid):
    product = get_object_or_404(Product, id=myid)
    data = cartData(request)
    cartItems = data['cartItems']

    context = {
        'product': product,
        'cartItems': cartItems,
    }

    return render(request, 'store/product_detail.html', context)
 

def cart(request):

    data = cartData(request)
    cartItems = data['cartItems']
    order = data['order']
    items = data['items']

    context = {'items':items, 'order':order, 'cartItems':cartItems}
    return render(request, 'store/cart.html', context)

def checkout(request):
    data = cartData(request)

    cartItems = data['cartItems']
    order = data['order']
    items = data['items']


    context = {'items': items, 'order': order, 'cartItems': cartItems}
    return render(request, 'store/checkout.html', context)


def updateItem(request):
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'not authenticated'}, status=403)

    data = json.loads(request.body)
    productId = data['productId']
    action = data['action']
    print('Action:', action)
    print('Product:', productId)

    customer = request.user.customer
    product = Product.objects.get(id=productId)
    order, created = Order.objects.get_or_create(customer=customer, complete=False)

    orderItem, created = OrderItem.objects.get_or_create(order=order, product=product)

    if action == 'add':
        orderItem.quantity = (orderItem.quantity + 1)
    elif action == 'remove':
        orderItem.quantity = (orderItem.quantity - 1)

    orderItem.save()

    if orderItem.quantity <= 0:
        orderItem.delete()

    return JsonResponse('Item was added', safe=False)

def processOrder(request):
    transaction_id = datetime.datetime.now().timestamp()
    data = json.loads(request.body)

    if request.user.is_authenticated:
        customer = request.user.customer
        order, created = Order.objects.get_or_create(customer=customer, complete=False)
    else:
        customer, order = guestOrder(request, data)


    total = float(data['form']['total'])
    order.transaction_id = transaction_id
    if total == order.get_cart_total:
        order.complete = True
    order.save()

    if hasattr(order, 'shipping') and order.shipping:
        ShippingAddress.objects.create(
            customer=customer,
            order=order,
            address=data['shipping']['address'],
            ville=data['shipping']['ville'],
            secteur=data['shipping']['secteur'],
            arrondissement=data['shipping']['arrondissement'], 
            pays=data['shipping']['pays'],
        )

    if request.user.is_authenticated:
        order.items.all().delete()
        Order.objects.filter(customer=customer, complete=False).exclude(id=order.id).delete()

    return JsonResponse({'message':'Payment submitted and cart reset'}, safe=False)
