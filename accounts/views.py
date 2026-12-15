
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, get_user_model
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required

from .forms import RegisterForm, ProfileForm
from .models import Profile


User = get_user_model()


def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)

        if form.is_valid():
            user = form.save()
            Profile.objects.create(user=user)
            login(request, user)
            return redirect('home')
    else:
        form = RegisterForm()

    return render(request, 'register.html', {'form': form})


def user_login(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)

        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('home')
    else:
        form = AuthenticationForm()

    return render(request, 'login.html', {'form': form})


@login_required
def user_logout(request):
    if request.method == 'POST':
        logout(request)

    return redirect('home')


@login_required
def profile(request):
    user_profile, created = Profile.objects.get_or_create(
        user=request.user
    )

    return render(request, 'accounts/profile.html', {
        'profile': user_profile,
        'is_own_profile': True,
    })


def public_profile(request, username):
    viewed_user = get_object_or_404(
        User,
        username=username
    )

    user_profile, created = Profile.objects.get_or_create(
        user=viewed_user
    )

    return render(request, 'accounts/profile.html', {
        'profile': user_profile,
        'is_own_profile': request.user.is_authenticated and request.user == viewed_user,
    })


@login_required
def edit_profile(request):
    user_profile, created = Profile.objects.get_or_create(
        user=request.user
    )

    if request.method == 'POST':
        form = ProfileForm(
            request.POST,
            request.FILES,
            instance=user_profile
        )

        if form.is_valid():
            form.save()
            return redirect('profile')
    else:
        form = ProfileForm(instance=user_profile)

    return render(request, 'accounts/edit_profile.html', {
        'form': form
    })
