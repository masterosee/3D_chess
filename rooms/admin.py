from django.contrib import admin

# Register your models here.

# ===== Cours avec code d'acces =====
from .models import Classroom


@admin.register(Classroom)
class ClassroomAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "teacher", "active", "created_at")
    list_filter = ("active",)
    search_fields = ("code", "name")

    def save_model(self, request, obj, form, change):
        if not obj.teacher_id:
            obj.teacher = request.user
        super().save_model(request, obj, form, change)
