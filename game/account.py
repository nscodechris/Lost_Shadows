"""Self-service account deletion and portable save export.

No account identifier from the client is trusted: the authenticated user is
the only deletion target. Database backups are managed separately by the host.
"""
from django import forms
from django.contrib import messages
from django.contrib.auth import get_user_model, logout
from django.contrib.auth.decorators import login_required
from django.contrib.sessions.models import Session
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods, require_safe
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.debug import sensitive_post_parameters

class AccountDeletionForm(forms.Form):
    password = forms.CharField(label="Current password", strip=False,
                               widget=forms.PasswordInput(attrs={"autocomplete": "current-password"}))
    confirm = forms.BooleanField(label="I understand that my account and all saved adventures will be deleted.")

@login_required
@never_cache
@require_http_methods(["GET", "HEAD", "POST"])
@csrf_protect
@sensitive_post_parameters("password")
def delete_account(request):
    form = AccountDeletionForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            account = get_user_model().objects.select_for_update().filter(pk=request.user.pk).first()
            if account is None:
                logout(request)
                return redirect("home")
            if account.is_staff or account.is_superuser:
                form.add_error(None, "Server administrator accounts must be managed separately.")
            elif not account.check_password(form.cleaned_data["password"]):
                form.add_error("password", "Incorrect password. Your account has not been deleted.")
            else:
                # The database-backed auth sessions can contain action feedback.
                # Remove sessions for this account only, including other devices.
                uid = str(account.pk)
                session_keys = [session.session_key for session in Session.objects.iterator()
                                if str(session.get_decoded().get("_auth_user_id", "")) == uid]
                Session.objects.filter(session_key__in=session_keys).delete()
                account.delete()  # Adventure.owner has CASCADE; other users are unaffected.
                logout(request)
                messages.success(request, "Your account and saved adventures have been deleted.")
                return redirect("home")
    return render(request, "game/account_delete.html", {
        "form": form, "save_count": request.user.adventures.count(),
        "administrator": request.user.is_staff or request.user.is_superuser,
    })

@login_required
@never_cache
@require_safe
def export_adventures(request):
    data = {"format": "lost-shadows-adventure-export", "version": 1,
            "adventures": [
                {"name": a.name, "revision": a.revision, "created": a.created.isoformat(),
                 "updated": a.updated.isoformat(), "state": a.state}
                for a in request.user.adventures.all()
            ]}
    response = JsonResponse(data, json_dumps_params={"ensure_ascii": False, "indent": 2})
    response["Content-Disposition"] = 'attachment; filename="lost-shadows-adventures.json"'
    return response

@require_safe
def privacy(request):
    return render(request, "game/privacy.html")
