import json
from django.shortcuts import render ,redirect
from django.contrib import messages
from django.contrib.auth.models import User
from django.contrib import auth
from .models import UserProfile
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from products.models import Product
# Create your views here.

def signin(request):
    path_redirect= request.get_full_path().split('?next=',1) # redirect path path_redirect[0]  normal Login  -- path_redirect[1]  Redirecting After Login 
    if request.method == 'POST' and 'BtnLogin' in request.POST:

        username = request.POST['user']
        password = request.POST['pass']
        user = auth.authenticate(username=username, password=password)

        if user is not None:
            if 'rememberMe' not in request.POST:
                request.session.set_expiry(0) 
            auth.login(request, user)
            if '?next=' in request.get_full_path():# Redirecting After Login 
                return redirect(path_redirect[1])
            else:
                return redirect('index')
        else:
            messages.error(request,'Username or password invalid')
        return redirect('/accounts/signin')
    else:
        return render(request,'accounts/signin.html')

def signout(request):

    auth.logout(request)
    return redirect('signin')

def signup(request):
    if request.method == 'POST' and 'BtnSignUp' in request.POST:
       
        # variable for filder
        fname      = None
        lname      = None
        address    = None
        address2   = None
        city       = None
        state      = None
        zip_number = None
        email      = None
        username   = None
        password   = None
        terms      = None
        is_added   = None

        # Get values from the from
        if 'fname'    in request.POST: fname      = request.POST['fname']
        else: messages.error(request, 'Error in First Name')
        if 'lname'    in request.POST: lname      = request.POST['lname']
        else: messages.error(request, 'Error in Last Name')
        if 'address'  in request.POST: address    = request.POST['address']
        else: messages.error(request, 'Error in address')
        if 'address2' in request.POST: address2   = request.POST['address2']
        else: messages.error(request, 'Error in address 1')
        if 'city'     in request.POST: city       = request.POST['city']
        else: messages.error(request, 'Error in city')
        if 'state'    in request.POST: state      = request.POST['state']
        else: messages.error(request, 'Error in state')
        if 'zip'      in request.POST: zip_number = request.POST['zip']
        else: messages.error(request, 'Error in zip')
        if 'email'    in request.POST: email      = request.POST['email']
        else: messages.error(request, 'Error in email')
        if 'user'     in request.POST: username   = request.POST['user']
        else: messages.error(request, 'Error in username')
        if 'pass'     in request.POST: password   = request.POST['pass']
        else: messages.error(request, 'Error in password')
        if 'terms'    in request.POST: terms      = request.POST['terms']
        
        # Check the values
        if len(zip_number)<6:
            if fname and lname and address and address2 and city and state and email and username and password and terms:
                if terms == 'on':
                    # Check if username is taken
                    if User.objects.filter(username=username).exists():
                        messages.error(request, 'This Username is taken')
                    else:
                        # Check if Email is taken
                        if User.objects.filter(email=email).exists():
                            messages.error(request, 'This Email is taken')
                        else:
                            try:
                                validate_email(email)
                                # add user
                                user = User.objects.create_user(
                                    first_name=fname,
                                    last_name=lname,
                                    email=email,
                                    username=username,
                                    password=password)
                                user.save()

                                #add userProfile
                                userprofile = UserProfile(
                                    user=user,
                                    address=address,
                                    address2=address2,
                                    city=city,
                                    state=state,
                                    zip_number=zip_number)
                                userprofile.save()

                                # clear fields
                                fname      = ''
                                lname      = ''
                                address    = ''
                                address2   = ''
                                city       = ''
                                state      = ''
                                zip_number = ''
                                email      = ''
                                username   = ''
                                password   = ''
                                terms      = None
                                is_added   = True

                                messages.success(request, 'Your Account is Create')
                                

                            except ValidationError:
                                messages.error(request, 'Invalid Email')
                else:
                    messages.error(request, 'You must agree to the terms')
            else:
                messages.error(request,' Check empty fildes')
        else:
            messages.error(request,' length zip >6')
            

        return render(request,'accounts/signup.html',{
            'fname':fname,
            'lname':lname,
            'address': address,
            'address': address2,
            'city': city,
            'state': state,
            'zip': zip_number,
            'email': email,
            'user':username,
            'pass':password,
            'is_added':is_added
        })
    else:
        return render(request,'accounts/signup.html')
        
@login_required(login_url='signin')
def profile(request):
    
    if request.method == 'POST' and 'BtnSave' in request.POST:
        userprofile = UserProfile.objects.get(user=request.user) # get user in session open

        fname      = request.POST['fname']
        lname      = request.POST['lname']
        address    = request.POST['address']
        address2   = request.POST['address2']
        city       = request.POST['city']
        state      = request.POST['state']
        zip_number = request.POST['zip']            
        password   = request.POST['pass']
        if fname and lname and address and address2 and city and state and zip_number and password :             
            request.user.first_name = fname
            request.user.last_name  = lname
            userprofile.address     = address
            userprofile.address2    = address2
            userprofile.city        = city
            userprofile.state       = state
            userprofile.zip_number  = zip_number
            request.user.set_password(password) #change password crypty
            request.user.save()
            userprofile.save()
            auth.login(request, request.user) # Automatic login after change
            messages.success(request,'You data has been changed')
        else:
            messages.error(request,'Check your values and elements')

        return redirect('profile')

    else:
        userprofile = UserProfile.objects.get(user=request.user) # get user in session open

        context = {
            'fname'  : request.user.first_name,
            'lname'  : request.user.last_name,
            'address': userprofile.address,
            'address2': userprofile.address2,
            'city'   : userprofile.city,
            'state'  : userprofile.state,
            'zip'    : userprofile.zip_number,
            'email'  : request.user.email,
            'user'   : request.user.username,

        }
        return render(request, 'accounts/profile.html',context)

def product_favorite(request, prod_fav_id):
    if request.user.is_authenticated and not request.user.is_anonymous: # Verfier user is auth and login == @login_required(login_url='signin')
        prod_fav = Product.objects.get(pk=prod_fav_id)
        if UserProfile.objects.filter(user=request.user, products_favorites=prod_fav).exists():
            userProfile = UserProfile.objects.get(user=request.user, products_favorites=prod_fav)
            userProfile.products_favorites.remove(prod_fav)
            messages.success(request, 'delete product in the favorite list')
        else:
            userProfile = UserProfile.objects.get(user=request.user)
            userProfile.products_favorites.add(prod_fav)
            messages.success(request, 'Products has been favorited')
    
    else:
        messages.error(request, 'You must be logged in')

    return redirect('/products/' + str(prod_fav_id))

def show_product_favorite (request):
    context = None

    if request.user.is_authenticated and not request.user.is_anonymous: # Verfier user is auth and login == @login_required(login_url='signin')
        userInfo = UserProfile.objects.get(user = request.user)
        prod_fav_user= userInfo.products_favorites.all()
        count_pro = prod_fav_user.count()
        context= {
            'count_pro' : count_pro,
            'products': prod_fav_user 
             }
    return render(request, ['products/products.html','partials/_navbar.html'], context)


def _accounts_api_body(request):
    content_type = (request.content_type or '').lower()
    if 'application/json' in content_type:
        try:
            return json.loads(request.body or '{}')
        except json.JSONDecodeError:
            return {}
    return request.POST


def _api_user_payload(user):
    data = {
        'id': user.id,
        'username': user.username,
        'email': user.email,
        'first_name': user.first_name,
        'last_name': user.last_name,
    }
    profile = UserProfile.objects.filter(user=user).first()
    if profile:
        data['profile'] = {
            'address': profile.address,
            'address2': profile.address2,
            'city': profile.city,
            'state': profile.state,
            'zip_number': profile.zip_number,
        }
    else:
        data['profile'] = None
    return data


@csrf_exempt
@require_http_methods(['POST'])
def api_login(request):
    data = _accounts_api_body(request)
    username = data.get('username') or data.get('user')
    password = data.get('password') or data.get('pass')

    if not username or not password:
        return JsonResponse(
            {'success': False, 'message': 'username and password are required (or user/pass)', 'data': None},
            status=400,
        )

    remember = data.get('remember_me', data.get('rememberMe'))
    if remember in (True, 'true', 'on', '1', 1, 'yes'):
        request.session.set_expiry(None)
    else:
        request.session.set_expiry(0)

    user = auth.authenticate(username=username, password=password)
    if user is None:
        return JsonResponse(
            {'success': False, 'message': 'Username or password invalid', 'data': None},
            status=401,
        )

    auth.login(request, user)
    return JsonResponse({
        'success': True,
        'message': 'Logged in',
        'data': _api_user_payload(user),
    })


@require_http_methods(['GET'])
def api_me(request):
    if not request.user.is_authenticated:
        return JsonResponse(
            {'success': False, 'message': 'Authentication required', 'data': None},
            status=401,
        )
    return JsonResponse({
        'success': True,
        'message': 'OK',
        'data': _api_user_payload(request.user),
    })


@csrf_exempt
@require_http_methods(['POST'])
def api_logout(request):
    if not request.user.is_authenticated:
        return JsonResponse(
            {'success': False, 'message': 'Authentication required', 'data': None},
            status=401,
        )

    auth.logout(request)
    return JsonResponse({
        'success': True,
        'message': 'Logged out',
        'data': None,
    })