from django.shortcuts import redirect, render
from django.contrib.auth import authenticate, login as auth_login

# Create your views here.
def login(request):
    if request.user.is_authenticated:
        return redirect("/courses")

    if request.method == 'POST':
        email = request.POST.get("email", "").strip()
        password = request.POST.get("password", "")
    
        user = authenticate(request, username=email, password=password)

        if user is not None:
            auth_login(request,user)
            return redirect("/courses")
        
        return render(
             request,"login.html",
             {"error": "Invalid email or password", "email": email},)
        
    return render(request, "login.html")