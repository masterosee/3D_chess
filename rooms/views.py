from django.contrib.auth.decorators import login_required
from django.shortcuts import render

@login_required
def board(request, room):
    return render(request, "rooms/board.html", {
        "room": room,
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