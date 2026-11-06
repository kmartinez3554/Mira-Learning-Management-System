from django.shortcuts import redirect, render
from django.contrib.auth import authenticate, get_user_model, login as auth_login, logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.tokens import default_token_generator
from django.urls import reverse
from django.utils.encoding import force_str
from django.utils.http import urlsafe_base64_decode
from django.views.decorators.http import require_POST

from .forms import AccountForm, ForgotPasswordForm, ResetPasswordForm, RegistrationForm

# Create your views here.
def register(request):
    if request.user.is_authenticated:
        return redirect("course_list")

    if request.method == "POST":
        form = RegistrationForm(request.POST)

        if form.is_valid():
            user = form.save()
            auth_login(request, user)
            return redirect("course_list")
    else:
        form = RegistrationForm()

    return render(
        request,
        "accounts/register.html",
        {"form": form},
    )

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


def forgot_password(request):
    if request.user.is_authenticated:
        return redirect("course_list")

    if request.method == "POST":
        form = ForgotPasswordForm(request.POST)
        if form.is_valid():
            User = get_user_model()
            is_student = User.objects.filter(
                email__iexact=form.cleaned_data["email"],
                is_active=True,
                role=User.Role.STUDENT,
            ).exists()
            if is_student:
                return redirect(f"{reverse('forgot_password')}?student=1")

            form.save(
                request=request,
                use_https=request.is_secure(),
                subject_template_name="accounts/password_reset_subject.txt",
                email_template_name="accounts/password_reset_email.txt",
            )
            return redirect(f"{reverse('forgot_password')}?sent=1")
    else:
        form = ForgotPasswordForm()

    return render(
        request,
        "accounts/forgot_password.html",
        {
            "form": form,
            "sent": request.GET.get("sent") == "1",
            "student": request.GET.get("student") == "1",
        },
    )


def user_from_uid(uidb64):
    User = get_user_model()
    try:
        return User.objects.get(pk=force_str(urlsafe_base64_decode(uidb64)))
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        return None


def reset_password(request, uidb64, token):
    user = user_from_uid(uidb64)

    if user is None or not default_token_generator.check_token(user, token):
        return render(request, "accounts/reset_password.html", {"valid_link": False})

    if request.method == "POST":
        form = ResetPasswordForm(user, request.POST)
        if form.is_valid():
            form.save()
            auth_login(request, user)
            return redirect("course_list")
    else:
        form = ResetPasswordForm(user)

    return render(
        request,
        "accounts/reset_password.html",
        {"valid_link": True, "form": form, "reset_user": user},
    )