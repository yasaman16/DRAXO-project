
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from Dorder.models import Order
from .forms import LoginForm, SignUpForm

def signup_view(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "حساب با موفقیت ساخته شد!")
            return redirect('Dpages:home') # بعد از ثبت نام میره صفحه اصلی
    else:
        form = SignUpForm()
    return render(request, 'Daccount/signup.html', {'form': form})

login_view = LoginView.as_view(
    template_name='Daccount/login.html',
    authentication_form=LoginForm,
    next_page='Dpages:home',
)

@require_POST
def logout_view(request):
    logout(request)
    return redirect('Dpages:home')

@login_required
def profile_view(request):
    orders = Order.objects.filter(user=request.user).exclude(status='cart').order_by('-created_at')
    context = {
        'orders': orders
    }
    return render(request, 'Daccount/profile.html', context)
