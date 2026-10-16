from django.shortcuts import redirect, render
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.views.decorators.http import require_POST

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
