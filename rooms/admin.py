from datetime import timedelta

from django.contrib import admin
from django.utils import timezone

# Register your models here.

# ===== Cours avec code d'acces =====
from .models import Classroom, ClassSession


@admin.register(Classroom)
class ClassroomAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "teacher", "active", "paid_until", "paid_status", "created_at")
    list_filter = ("active", "teacher")
    search_fields = ("code", "name")
    actions = ["activer_30_jours", "activer_365_jours"]

    def paid_status(self, obj):
        if obj.paid_until is None:
            return "jamais paye"
        if obj.paid_until < timezone.localdate():
            return "expire"
        return "paye"
    paid_status.short_description = "Paiement"

    def _prolonger(self, request, queryset, jours):
        today = timezone.localdate()
        for c in queryset:
            debut = c.paid_until if (c.paid_until and c.paid_until > today) else today
            c.paid_until = debut + timedelta(days=jours)
            c.save(update_fields=["paid_until"])
        self.message_user(request, "%d cours active(s) ou prolonge(s) de %d jours." % (queryset.count(), jours))

    def activer_30_jours(self, request, queryset):
        self._prolonger(request, queryset, 30)
    activer_30_jours.short_description = "Activer / prolonger de 30 jours (paiement recu)"

    def activer_365_jours(self, request, queryset):
        self._prolonger(request, queryset, 365)
    activer_365_jours.short_description = "Activer / prolonger de 365 jours (paiement recu)"

    def save_model(self, request, obj, form, change):
        if not obj.teacher_id:
            obj.teacher = request.user
        super().save_model(request, obj, form, change)


@admin.register(ClassSession)
class ClassSessionAdmin(admin.ModelAdmin):
    list_display = ("code", "teacher", "started_at", "ended_at", "max_students")
    list_filter = ("teacher",)
    readonly_fields = ("classroom", "code", "teacher", "started_at", "last_seen", "ended_at", "max_students")

    def has_add_permission(self, request):
        return False