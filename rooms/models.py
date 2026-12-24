from django.db import models

# Create your models here.

# ===== Cours avec code d'acces (les eleves entrent avec ce code) =====
from django.conf import settings as _dj_settings
from django.core.exceptions import ValidationError as _ValidationError
from django.core.validators import RegexValidator as _RegexValidator
from django.utils import timezone as _tz


class Classroom(models.Model):
    code = models.CharField(
        "Code du cours", max_length=40, unique=True,
        validators=[_RegexValidator(r"^[A-Za-z0-9_-]+$", "Lettres, chiffres, - et _ seulement (sans espace).")],
        help_text="Le code que tes eleves tapent pour entrer, par exemple MATH6.")
    name = models.CharField("Nom du cours", max_length=100, blank=True)
    active = models.BooleanField("Actif", default=True,
                                 help_text="Decoche pour fermer le cours : les eleves ne peuvent plus entrer.")
    teacher = models.ForeignKey(_dj_settings.AUTH_USER_MODEL, null=True, blank=True,
                                on_delete=models.SET_NULL, verbose_name="Prof")
    paid_until = models.DateField("Paye jusqu'au", null=True, blank=True,
                                  help_text="Le cours fonctionne jusqu'a cette date (incluse). Vide = jamais paye.")
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def is_paid(self):
        return bool(self.paid_until and self.paid_until >= _tz.localdate())

    class Meta:
        ordering = ["-active", "code"]
        verbose_name = "cours"
        verbose_name_plural = "cours (codes d'acces)"

    def clean(self):
        if self.code and Classroom.objects.exclude(pk=self.pk).filter(code__iexact=self.code).exists():
            raise _ValidationError({"code": "Ce code existe deja (majuscules ou minuscules, c'est le meme)."})

    def __str__(self):
        return self.code + (" - " + self.name if self.name else "")


class ClassSession(models.Model):
    """Journal : une seance = le prof est connecte dans sa salle (suivi des profs)."""
    classroom = models.ForeignKey(Classroom, null=True, blank=True, on_delete=models.SET_NULL,
                                  related_name="sessions", verbose_name="Cours")
    code = models.CharField("Code du cours", max_length=40)
    teacher = models.ForeignKey(_dj_settings.AUTH_USER_MODEL, null=True, blank=True,
                                on_delete=models.SET_NULL, related_name="class_sessions", verbose_name="Prof")
    started_at = models.DateTimeField("Debut", default=_tz.now)
    last_seen = models.DateTimeField("Derniere activite", default=_tz.now)
    ended_at = models.DateTimeField("Fin", null=True, blank=True)
    max_students = models.PositiveIntegerField("Eleves presents (maximum)", default=0)

    class Meta:
        ordering = ["-started_at"]
        verbose_name = "seance de cours"
        verbose_name_plural = "seances de cours (suivi des profs)"

    def __str__(self):
        return "%s - %s" % (self.code, self.started_at.strftime("%d/%m/%Y %H:%M"))
