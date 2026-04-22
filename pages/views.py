from django.shortcuts import render
from products.models import Product

def about(request):
    return render(request, 'pages/about.html')

def index (request):
    context = {
        'products':Product.objects.all()
    } 
    return render(request, 'pages/index.html',context)

def coffee(request):
    return render(request,'pages/coffee.html')
# Create your views here.
