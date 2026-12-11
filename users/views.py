from django.shortcuts import render, redirect
from django.views.decorators.http import require_POST
from .forms import UserForm, LoginForm
from .models import User
from rolepermissions.roles import assign_role
from django.contrib.auth import authenticate, login, logout
from core.utils import redirect_if_logged_in

ALLOWED_SIGNUP_ROLES = ('client', 'seller')


@redirect_if_logged_in
def register(request):
    if request.method != 'POST':
        form = UserForm()
    else:
        form = UserForm(request.POST)
        if form.is_valid():
            role = form.cleaned_data.get('role')
            if role not in ALLOWED_SIGNUP_ROLES:
                role = 'client'

            user = form.save(commit=False)
            user.role = role
            user.save()
            assign_role(user, role)

            authenticated_user = authenticate(
                username=user.username,
                password=form.cleaned_data.get('password1'),
            )
            if authenticated_user is not None:
                login(request, authenticated_user)
            if user.role == 'seller':
                return redirect('create_store')
            return redirect('index')

    context = {'form': form}
    return render(request, 'users/create_user.html', context)


@redirect_if_logged_in
def login_view(request):
    if request.method != 'POST':
        form = LoginForm()
    else:
        form = LoginForm(data=request.POST)
        if form.is_valid():
            email = form.cleaned_data.get('email')
            password = form.cleaned_data.get('password')
            user_obj = User.objects.filter(email=email).first()
            user = (
                authenticate(username=user_obj.username, password=password)
                if user_obj is not None
                else None
            )
            if user is not None:
                login(request, user)
                return redirect('index')
            form.add_error(None, "Email ou senha incorretos.")

    return render(request, 'users/login.html', {'form': form})


@require_POST
def logout_view(request):
    logout(request)
    return redirect('index')
