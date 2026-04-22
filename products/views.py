from django.shortcuts import get_object_or_404,render
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Product
from .serializers import ProductSerializer
#from datetime import datetime


@api_view(['GET'])
def products_api(request):
    products = Product.objects.all()
    serializer = ProductSerializer(products, many=True)
    return Response({
        'count': len(serializer.data),
        'results': serializer.data,
    })


@api_view(['GET'])
def product_api(request, prod_id):
    product = get_object_or_404(Product, pk=prod_id)
    serializer = ProductSerializer(product)
    return Response(serializer.data)

def products(request):
    # --------------------------------------{{my}}- يتم استقبال المتغير في صفحة عن طريق   views.py   طريقة تمرير المتغبرات  الى صفحة الويب من --------------------------------------------------------
    # 1er syntaxe return render(request, 'products/products.html',{'my':'test'}) passer la valeur test vers products.html voir page html recevoir par {{my}}
    # 2eme syntaxe                
    # contexe={ 
    #       'name':'nadir',
    #       'date':'datetime',
    # } 
    # or
    # contexe={ 
    #       'my':{
    #               'name':'nadir',
    #               'date':'datetime'
    #           }
    # }  
    # return render(request, 'products/products.html',contexe)
    #---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
    prod=Product.objects.all()
    count_pro =prod.count()

    cs = None

    if 'CaseSens' in request.GET:
        cs = request.GET['CaseSens']
        if not cs:
            cs ='off'

    name = None

    if 'SearchName' in request.GET:
        name = request.GET['SearchName']                # وجلبها name="SearchName" عن search.html بحث في 
        if name:  
            try:                                      # من أجل تأكد من الخانة ليست فارغة في حقل البحث
                if cs=='on':
                    prod = prod.filter(name__contains=name)   #  هنا عملية  عرض المنتجات حسب الاسم المدخل مع حساسية الحروفfilter 
                    count_pro =prod.count()
                else:
                    prod = prod.filter(name__icontains=name)
                    count_pro =prod.count()
            except IndexError as error:
                print('\nSection: Function to Create Instances of WebDriver\nCulprit: random.choice(ua_strings)\nIndexError: {}\n'.format(error))
                return webdriver.Firefox() # firefox_options=options

    desc = None

    if 'SearchDesc' in request.GET:
        desc = request.GET['SearchDesc']
        if desc :
            if cs=='on':
                prod = prod.filter(description__contains=desc)
                count_pro =prod.count()
            else:
                prod = prod.filter(description__icontains=desc)
                count_pro =prod.count()
   
    priceTo = None
    priceFrom = None
 
    if 'SearchPriceFrom' in request.GET and 'SearchPriceTo' in request.GET:
        priceFrom = request.GET['SearchPriceFrom']
        priceTo = request.GET['SearchPriceTo']
        if priceFrom and priceTo:
            if priceFrom.isdigit() and priceTo.isdigit():
                prod = prod.filter(price__gte = priceFrom, price__lte=priceTo)
                count_pro =prod.count()

    context = {
        'products':prod,
        'count_pros' : count_pro

    }


    return render(request, 'products/products.html', context)

def product (request,prod_id):
    context = {'prod': get_object_or_404(Product,pk=prod_id)} # ارسال رقم آيدي الى صفحة 
    return render (request, 'products/product.html', context)

def search (request):
    return render (request, 'products/search.html')