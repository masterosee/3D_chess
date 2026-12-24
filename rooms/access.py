import os


def payment_required():
    """Interrupteur : la variable d'environnement REQUIRE_PAYMENT=1 active le blocage des cours non payes."""
    return os.environ.get("REQUIRE_PAYMENT", "").strip() == "1"


def classroom_ok(user, room):
    """Peut-on entrer dans la salle `room` ?

    - Le superuser entre partout.
    - Paiement non exige : comme avant (le prof entre partout, l'eleve dans un cours actif).
    - Paiement exige : il faut un cours existant, actif et paye (paid_until >= aujourd'hui),
      pour le prof comme pour l'eleve.
    """
    from .models import Classroom

    if user.is_superuser:
        return True
    c = Classroom.objects.filter(code=room).first()
    if not payment_required():
        return bool(user.is_staff or (c is not None and c.active))
    return bool(c is not None and c.active and c.is_paid)