
from django.contrib import admin
from .models import CompetitionRoom


@admin.register(CompetitionRoom)
class CompetitionRoomAdmin(admin.ModelAdmin):

    list_display = (
        'room_code',
        'room_name',
        'host_name',
        'duration',
        'start_mode',
        'status',
        'created_at',
    )

    list_filter = (
        'status',
        'start_mode',
        'created_at',
    )

    search_fields = (
        'room_code',
        'room_name',
        'host_name',
    )

    readonly_fields = (
        'room_code',
        'created_at',
    )
