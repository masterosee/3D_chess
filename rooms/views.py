from django.contrib.auth.decorators import login_required
from django.shortcuts import render

@login_required
def board(request, room):
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,40}", room):
        raise Http404("salle inconnue")
    canon = Classroom.objects.filter(code__iexact=room).values_list("code", flat=True).first()
    if canon and canon != room:
        return redirect("/board/%s/" % canon)
    if not _room_ok(request.user, room):
        if request.user.is_staff:
            return redirect("/cours/?unpaid=1")
        return redirect("/join/?closed=1")
    return render(request, "rooms/board.html", {
        "room": room,
        "registered": Classroom.objects.filter(code=room).exists(),
        "is_teacher": request.user.is_staff,
    })

@login_required
def livekit_token(request, room):
    """Donne a la page un jeton pour entrer dans la visio LiveKit de la salle."""
    import os
    import re
    from django.http import Http404, JsonResponse

    if not re.fullmatch(r"[A-Za-z0-9_-]{1,40}", room):
        raise Http404("salle inconnue")
    if not _room_ok(request.user, room):
        raise Http404("salle inconnue")
    url = os.environ.get("LIVEKIT_URL", "")
    key = os.environ.get("LIVEKIT_API_KEY", "")
    secret = os.environ.get("LIVEKIT_API_SECRET", "")
    if not (url and key and secret):
        return JsonResponse({"error": "visio non configuree"}, status=503)
    try:
        from livekit import api
    except ImportError:
        return JsonResponse({"error": "livekit-api manquant"}, status=503)
    user = request.user
    teacher = user.is_staff
    grants = api.VideoGrants(
        room_join=True,
        room="classroom-" + room,
        can_subscribe=True,
        can_publish=True,
        can_publish_data=True,
        room_admin=teacher,
    )
    token = (
        api.AccessToken(key, secret)
        .with_identity(user.get_username())
        .with_name(user.get_full_name() or user.get_username())
        .with_metadata("teacher" if teacher else "student")
        .with_grants(grants)
        .to_jwt()
    )
    return JsonResponse({"url": url, "token": token})

# ===== Code d'acces des eleves =====
import re
from django.http import Http404
from django.shortcuts import redirect
from .models import Classroom


def _room_ok(user, room):
    """Le superuser entre partout ; sinon voir access.classroom_ok (cours actif et, si exige, paye)."""
    from .access import classroom_ok
    return classroom_ok(user, room)


@login_required
def home(request):
    if request.user.is_staff:
        return redirect("/cours/")
    code = request.session.get("room_code")
    if code and _room_ok(request.user, code):
        return redirect("/board/%s/" % code)
    return redirect("/join/")


@login_required
def join(request):
    error = ""
    if request.method == "POST":
        code = (request.POST.get("code") or "").strip()
        found = Classroom.objects.filter(code__iexact=code, active=True).first() if code else None
        if found and not _room_ok(request.user, found.code):
            found = None
        if found:
            request.session["room_code"] = found.code
            return redirect("/board/%s/" % found.code)
        error = "1"
    return render(request, "rooms/join.html", {
        "error": error,
        "closed": request.GET.get("closed") == "1",
        "is_teacher": request.user.is_staff,
    })


@login_required
def teacher_home(request):
    if not request.user.is_staff:
        return redirect("/join/")
    from django.contrib.auth import get_user_model
    from django.core.exceptions import ValidationError
    from django.db.models import Q
    User = get_user_model()
    me = request.user
    mine = Classroom.objects.all() if me.is_superuser else Classroom.objects.filter(Q(teacher=me) | Q(teacher__isnull=True))
    error = ""
    if request.GET.get("unpaid"):
        error = "Ce cours n'est pas encore activ\u00e9 : paiement en attente."

    def problem(e):
        return " ".join(m for msgs in e.message_dict.values() for m in msgs)

    if request.method == "POST":
        action = request.POST.get("action")
        code = (request.POST.get("code") or "").strip().upper()
        name = (request.POST.get("name") or "").strip()[:100]
        if action == "add":
            c = Classroom(code=code, name=name, teacher=me)
            try:
                c.full_clean()
                c.save()
                return redirect("/cours/")
            except ValidationError as e:
                error = problem(e)
        elif action in ("toggle", "delete", "rename"):
            c = mine.filter(pk=request.POST.get("id")).first()
            if c and action == "toggle":
                c.active = not c.active
                c.save()
            elif c and action == "delete":
                c.delete()
            elif c and action == "rename":
                c.code, c.name = code, name
                try:
                    c.full_clean()
                    c.save()
                except ValidationError as e:
                    error = problem(e)
            if not error:
                return redirect("/cours/")
        elif action == "promote" and me.is_superuser:
            u = User.objects.filter(username__iexact=(request.POST.get("username") or "").strip()).first()
            if not u:
                error = "Aucun compte avec ce nom. Ton collègue doit d'abord créer son compte sur la page « Créer un compte »."
            else:
                u.is_staff = True
                u.save()
                return redirect("/cours/")
        elif action == "demote" and me.is_superuser:
            u = User.objects.filter(pk=request.POST.get("id")).first()
            if u and u != me and not u.is_superuser:
                u.is_staff = False
                u.save()
            return redirect("/cours/")
    return render(request, "rooms/teacher_home.html", {
        "classrooms": mine,
        "error": error,
        "teachers": User.objects.filter(is_staff=True).order_by("username"),
        "me": me,
    })


# ===== Suivi des profs (reserve au superuser) =====
@login_required
def teacher_stats(request):
    if not request.user.is_superuser:
        return redirect("/")
    from datetime import timedelta
    from django.contrib.auth import get_user_model
    from django.db.models import Max
    from django.utils import timezone
    from .access import payment_required
    from .models import ClassSession

    User = get_user_model()
    now = timezone.now()
    today = timezone.localdate()
    try:
        alert_days = max(1, int(request.GET.get("alerte", 14)))
    except ValueError:
        alert_days = 14

    def pay_label(c):
        if c.paid_until is None:
            return "jamais pay\u00e9", "bad"
        if c.paid_until < today:
            return "expir\u00e9 le " + c.paid_until.strftime("%d/%m/%Y"), "bad"
        return "pay\u00e9 jusqu'au " + c.paid_until.strftime("%d/%m/%Y"), "ok"

    rows = []
    for u in User.objects.filter(is_staff=True, is_superuser=False).order_by("username"):
        classes = []
        for c in Classroom.objects.filter(teacher=u).order_by("code"):
            label, css = pay_label(c)
            classes.append({"c": c, "label": label, "css": css})
        taught = ClassSession.objects.filter(teacher=u, max_students__gte=1)
        last = taught.order_by("-started_at").first()
        recent = list(taught.filter(started_at__gte=now - timedelta(days=30)))
        n7 = sum(1 for s in recent if s.started_at >= now - timedelta(days=7))
        seconds = sum(((s.ended_at or s.last_seen) - s.started_at).total_seconds() for s in recent)
        days = (now - last.started_at).days if last else None
        rows.append({
            "user": u,
            "classes": classes,
            "last": last,
            "days": days,
            "n7": n7,
            "n30": len(recent),
            "hours30": round(seconds / 3600, 1),
            "max_students": taught.aggregate(m=Max("max_students"))["m"] or 0,
            "inactive": days is None or days >= alert_days,
        })
    rows.sort(key=lambda r: (not r["inactive"], r["user"].username.lower()))
    return render(request, "rooms/teacher_stats.html", {
        "rows": rows,
        "alert_days": alert_days,
        "require_payment": payment_required(),
    })
