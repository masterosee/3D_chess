from django.contrib.auth.decorators import login_required
from django.shortcuts import render

@login_required
def board(request, room):
    return render(request, "rooms/board.html", {
        "room": room,
        "is_teacher": request.user.is_staff,
    })