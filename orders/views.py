from products.views import product
import json
from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.contrib import messages
from products.models import Product
from orders.models import Order, OrderDetails
from django.utils import timezone
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt


def add_to_cart(request):

    if 'prod_id' in request.GET and 'qty' in request.GET and 'price' in request.GET and request.user.is_authenticated and not request.user.is_anonymous :

        prod_id = request.GET['prod_id']
        qty_raw = request.GET['qty']

        try:
            qty = int(qty_raw)
        except (TypeError, ValueError):
            messages.error(request, 'Quantity must be a valid number')
            return redirect('/products/' + str(prod_id))

        if qty < 1:
            messages.error(request, 'Quantity must be at least 1')
            return redirect('/products/' + str(prod_id))

        order = Order.objects.all().filter(user=request.user, is_finished=False)

        if not Product.objects.all().filter(id=prod_id).exists():
            return redirect('products')
        prod = Product.objects.get(id=prod_id)
        
        if order:
            old_order=Order.objects.get(user=request.user, is_finished=False)
             
            if OrderDetails.objects.all().filter(product=prod,order=old_order).exists():
                orderdetails=OrderDetails.objects.all().get(product=prod,order=old_order)
                new_qty=orderdetails.quantity + qty
                orderdetails = OrderDetails.objects.all().filter(product=prod,order=old_order).update(quantity=new_qty)
                messages.success(request,"Was added to cart for new qty")
            else:
                orderdetails = OrderDetails.objects.create(product=prod, order=old_order, price= prod.price, quantity=qty)
                messages.success(request,"Was added to cart for old qty")
            messages.success(request,"Was added to cart for old order")
        else:
            new_order = Order()
            new_order.user = request.user
            new_order.order_date = timezone.now()
            new_order.is_finished=False
            new_order.save()
            orderdetails = OrderDetails.objects.create(product =prod, order= new_order, price= prod.price, quantity=qty )
            messages.success(request,"Was added to cart for NEW order ")
        return redirect('/products/'+ request.GET['prod_id'])
    else:    
        return redirect('signin')


def _api_unauthorized():
    return JsonResponse(
        {'success': False, 'message': 'Authentication required', 'data': None},
        status=401
    )


def _get_active_order(user):
    order = Order.objects.filter(user=user, is_finished=False).first()
    if not order:
        order = Order.objects.create(user=user, order_date=timezone.now(), is_finished=False)
    return order


def _serialize_cart(order):
    details = OrderDetails.objects.filter(order=order).select_related('product')
    items = []
    total = 0
    total_items = 0

    for detail in details:
        sub_total = detail.price * detail.quantity
        total += sub_total
        total_items += detail.quantity
        items.append({
            'order_detail_id': detail.id,
            'product_id': detail.product.id,
            'name': detail.product.name,
            'price': float(detail.price),
            'quantity': detail.quantity,
            'sub_total': float(sub_total),
        })

    return {
        'order_id': order.id,
        'total_items': total_items,
        'total_price': float(total),
        'items': items,
    }


def _get_request_data(request):
    if request.content_type == 'application/json':
        try:
            return json.loads(request.body or '{}')
        except json.JSONDecodeError:
            return {}
    return request.POST


def api_cart(request):
    if not request.user.is_authenticated:
        return _api_unauthorized()

    order = _get_active_order(request.user)
    return JsonResponse({
        'success': True,
        'message': 'Cart loaded',
        'data': _serialize_cart(order),
    })


@csrf_exempt
def api_cart_add(request):
    if not request.user.is_authenticated:
        return _api_unauthorized()
    if request.method != 'POST':
        return JsonResponse({'success': False, 'message': 'Method not allowed', 'data': None}, status=405)

    data = _get_request_data(request)
    prod_id = data.get('prod_id')
    qty = data.get('qty', 1)

    if not prod_id:
        return JsonResponse({'success': False, 'message': 'prod_id is required', 'data': None}, status=400)

    try:
        qty = int(qty)
    except (TypeError, ValueError):
        return JsonResponse({'success': False, 'message': 'qty must be a number', 'data': None}, status=400)

    if qty < 1:
        return JsonResponse({'success': False, 'message': 'qty must be at least 1', 'data': None}, status=400)

    product_item = Product.objects.filter(id=prod_id).first()
    if not product_item:
        return JsonResponse({'success': False, 'message': 'Product not found', 'data': None}, status=404)

    order = _get_active_order(request.user)
    order_detail = OrderDetails.objects.filter(order=order, product=product_item).first()
    if order_detail:
        order_detail.quantity += qty
        order_detail.save()
    else:
        OrderDetails.objects.create(order=order, product=product_item, price=product_item.price, quantity=qty)

    return JsonResponse({
        'success': True,
        'message': 'Product added to cart',
        'data': _serialize_cart(order),
    })


@csrf_exempt
def api_cart_remove(request):
    if not request.user.is_authenticated:
        return _api_unauthorized()
    if request.method != 'POST':
        return JsonResponse({'success': False, 'message': 'Method not allowed', 'data': None}, status=405)

    data = _get_request_data(request)
    order_detail_id = data.get('order_detail_id')
    if not order_detail_id:
        return JsonResponse({'success': False, 'message': 'order_detail_id is required', 'data': None}, status=400)

    order_detail = OrderDetails.objects.filter(id=order_detail_id, order__user=request.user, order__is_finished=False).first()
    if not order_detail:
        return JsonResponse({'success': False, 'message': 'Cart item not found', 'data': None}, status=404)

    order = order_detail.order
    order_detail.delete()
    return JsonResponse({
        'success': True,
        'message': 'Product removed from cart',
        'data': _serialize_cart(order),
    })


@csrf_exempt
def api_cart_update_qty(request):
    if not request.user.is_authenticated:
        return _api_unauthorized()
    if request.method != 'POST':
        return JsonResponse({'success': False, 'message': 'Method not allowed', 'data': None}, status=405)

    data = _get_request_data(request)
    order_detail_id = data.get('order_detail_id')
    qty = data.get('qty')

    if not order_detail_id or qty is None:
        return JsonResponse({'success': False, 'message': 'order_detail_id and qty are required', 'data': None}, status=400)

    try:
        qty = int(qty)
    except (TypeError, ValueError):
        return JsonResponse({'success': False, 'message': 'qty must be a number', 'data': None}, status=400)

    order_detail = OrderDetails.objects.filter(id=order_detail_id, order__user=request.user, order__is_finished=False).first()
    if not order_detail:
        return JsonResponse({'success': False, 'message': 'Cart item not found', 'data': None}, status=404)

    order = order_detail.order
    if qty <= 0:
        order_detail.delete()
        message = 'Cart item deleted because qty is 0'
    else:
        order_detail.quantity = qty
        order_detail.save()
        message = 'Quantity updated'

    return JsonResponse({
        'success': True,
        'message': message,
        'data': _serialize_cart(order),
    })


def _serialize_order_history(order):
    details = OrderDetails.objects.filter(order=order).select_related('product')
    items = []
    total_price = 0
    total_items = 0

    for detail in details:
        sub_total = detail.price * detail.quantity
        total_price += sub_total
        total_items += detail.quantity
        items.append({
            'order_detail_id': detail.id,
            'product_id': detail.product.id,
            'name': detail.product.name,
            'price': float(detail.price),
            'quantity': detail.quantity,
            'sub_total': float(sub_total),
        })

    return {
        'order_id': order.id,
        'order_date': order.order_date.isoformat() if order.order_date else None,
        'is_finished': order.is_finished,
        'total_items': total_items,
        'total_price': float(total_price),
        'items': items,
    }


@csrf_exempt
def api_checkout(request):
    if not request.user.is_authenticated:
        return _api_unauthorized()
    if request.method != 'POST':
        return JsonResponse({'success': False, 'message': 'Method not allowed', 'data': None}, status=405)

    order = Order.objects.filter(user=request.user, is_finished=False).first()
    if not order:
        return JsonResponse({'success': False, 'message': 'No active order found', 'data': None}, status=404)

    if not OrderDetails.objects.filter(order=order).exists():
        return JsonResponse({'success': False, 'message': 'Cart is empty', 'data': None}, status=400)

    order.is_finished = True
    order.save(update_fields=['is_finished'])

    return JsonResponse({
        'success': True,
        'message': 'Checkout completed',
        'data': _serialize_order_history(order),
    })


def api_order_history(request):
    if not request.user.is_authenticated:
        return _api_unauthorized()
    if request.method != 'GET':
        return JsonResponse({'success': False, 'message': 'Method not allowed', 'data': None}, status=405)

    orders = Order.objects.filter(user=request.user, is_finished=True).order_by('-id')
    data = [_serialize_order_history(order) for order in orders]

    return JsonResponse({
        'success': True,
        'message': 'Order history loaded',
        'data': {
            'count': len(data),
            'results': data,
        },
    })

@login_required(login_url='signin')
def cart (request):
    context=None
    if Order.objects.all().filter(user=request.user, is_finished=False):
        order= Order.objects.get(user=request.user, is_finished=False)
        orderdetails = OrderDetails.objects.all().filter(order=order)
        total =0
        item=0
        for sub_total in orderdetails:
            total += sub_total.price*sub_total.quantity
            item+=sub_total.quantity
        context = {
            'order':order,
            'orderdetails':orderdetails,
            'total':total,
            'item':item
        
        }
    return render(request,'orders/cart.html',context=context)

@login_required(login_url='signin')
def remove_from_cart(request,orderdetail_id):
    if orderdetail_id:
        orderdetail=OrderDetails.objects.get(id=orderdetail_id)
        if orderdetail.order.user.id==request.user.id:
            orderdetail.delete()
    return redirect('cart')


@login_required(login_url='signin')
def add_qty (request,orderdetail_id ):
    if orderdetail_id:
        orderdetail=OrderDetails.objects.get(id=orderdetail_id)
        orderdetail.quantity +=1
        orderdetail.save()
    
    return redirect('cart')


@login_required(login_url='signin')
def sub_qty (request,orderdetail_id ):
    if orderdetail_id:
        orderdetail=OrderDetails.objects.get(id=orderdetail_id)
        if orderdetail.quantity>1:
            orderdetail.quantity -=1
            orderdetail.save()
        else:
            remove_from_cart(request,orderdetail_id)
    
    return redirect('cart')


@login_required(login_url='signin')
def payment(request):
    context =None
    if Order.objects.all().filter(user=request.user, is_finished=False):
        order= Order.objects.get(user=request.user, is_finished=False)
        orderdetails = OrderDetails.objects.all().filter(order=order)
        total =0
        item=0
        for sub_total in orderdetails:
            total += sub_total.price*sub_total.quantity
            item+=sub_total.quantity
        context = {
            'order':order,
            'orderdetails':orderdetails,
            'total':total,
            'item':item
        
        }
    return render(request, 'orders/payment.html',context)