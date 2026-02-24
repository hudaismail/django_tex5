from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.models import User, auth

from .models import Profile
from .helpers import send_forgot_password_mail
import uuid


# Create your views here.

def login(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = auth.authenticate(username=username, password=password)

        if user is not None:
            auth.login(request, user)
            return redirect("/")
        else:
            messages.info(request, 'invalid credentials')
            return redirect('login')
    else:
        return render(request, 'login.html')

def register(request):
    if request.method == 'POST':
        first_name = request.POST['first_name']
        last_name = request.POST['last_name']
        username = request.POST['username']
        password1 = request.POST['password1']
        password2 = request.POST['password2']
        email = request.POST['email']

        if password1 == password2:
            if User.objects.filter(username=username).exists():
                messages.info(request, 'Username taken')
                return redirect('login')
            elif User.objects.filter(email=email).exists():
                messages.info(request, 'Email taken')
                return redirect('login')
            else:
                user = User.objects.create_user(username=username, password=password1, email=email, first_name=first_name, last_name=last_name )
                user.save()
                print('user created')
                return redirect('login')

        else:
            messages.info(request,'password not matching....')
            return redirect('register')
        return redirect('/')
    else:
        return render(request,'register.html')


def logout(request):
    auth.logout(request)
    return redirect('/')

def forgot_password(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        if not User.objects.filter(username=username):
            messages.success(request,'No user found with this username')
            return redirect('/forgot_password')

        username = User.objects.get(username=username)
        token = str(uuid.uuid4())
        send_forgot_password_mail(username,token)
        messages.success(request,'An email is sent')
        return redirect('/login')
    return render(request,'password_reset_confirm.html')

def reset_password(request):
    context = {}
    try:
        token = str(uuid.uuid4())
        profile = Profile.objects.filter(forgot_password_token=token)
        print(profile)
    except Exception as e:
        print(e)
        return render(request,'password_change.html')

def password_reset_confirm(request):
    return render(request,'password_reset_confirm.html')

def password_reset_complete(request):
    return render(request,'password_reset_complete.html')

#def password_reset_sent(request):
    #return render(request,'password_reset_sent.html')

def password_reset_email(request):
    return render(request,'password_reset_email.html')

def password_reset_form(request):
    return render(request, 'password_reset_form.html')




"""

// Render the PayPal button into #paypal-button-container
    paypal.Buttons({

        style:{
            color:'blue',
            shape:'rect',
        },
        // Call your server to set up the transaction
        createOrder: function(data, actions) {
            return fetch('/demo/checkout/api/paypal/order/create/', {
                method: 'post'
            }).then(function(res) {
                return res.json();
            }).then(function(orderData) {
                return orderData.id;
            });
        },

        // Call your server to finalize the transaction
        onApprove: function(data, actions) {
            return fetch('/demo/checkout/api/paypal/order/' + data.orderID + '/capture/', {
                method: 'post'
            }).then(function(res) {
                return res.json();
            }).then(function(orderData) {
                var errorDetail = Array.isArray(orderData.details) && orderData.details[0];

                if (errorDetail && errorDetail.issue === 'INSTRUMENT_DECLINED') {
                    return actions.restart(); // Recoverable state, per:
                    // https://developer.paypal.com/docs/checkout/integration-features/funding-failure/
                }

                if (errorDetail) {
                    var msg = 'Sorry, your transaction could not be processed.';
                    if (errorDetail.description) msg += '\n\n' + errorDetail.description;
                    if (orderData.debug_id) msg += ' (' + orderData.debug_id + ')';
                    return alert(msg); // Show a failure message (try to avoid alerts in production environments)
                }

                // Successful capture! For demo purposes:
                console.log('Capture result', orderData, JSON.stringify(orderData, null, 2));
                var transaction = orderData.purchase_units[0].payments.captures[0];
                alert('Transaction '+ transaction.status + ': ' + transaction.id + '\n\nSee console for all available details');

            });
        }
    }).render('#paypal-button-container');

"""