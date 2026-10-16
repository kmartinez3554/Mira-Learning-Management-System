from django.shortcuts import redirect, render
from django.contrib.auth import authenticate, get_user_model, login as auth_login, logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.urls import reverse
from django.views.decorators.http import require_POST

from .forms import AccountForm

# Create your views here.
def login(request):
    if request.user.is_authenticated:
        return redirect("course_list")

    if request.method == 'POST':
        email = request.POST.get("email", "").strip()
        password = request.POST.get("password", "")
    
        user = authenticate(request, username=email.casefold(), password=password)

        if user is not None:
            auth_login(request,user)
            return redirect("course_list")
        
        return render(
             request,"accounts/login.html",
             {"error": "Invalid email or password", "email": email},)
        
    return render(request, "accounts/login.html")


@require_POST
def logout(request):
    auth_logout(request)
    return redirect('landing')


@login_required
def account(request):
    if request.method == "POST":
        editable = get_user_model().objects.get(pk=request.user.pk)
        form = AccountForm(request.POST, request.FILES, instance=editable)
        if form.is_valid():
            form.save()
            return redirect(f"{reverse('account')}?saved=1")
    else:
        form = AccountForm(instance=request.user)
    return render(
        request,
        "accounts/account.html",
        {"form": form, "saved": request.GET.get("saved") == "1"},
    )