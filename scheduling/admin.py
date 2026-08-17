from django.contrib import admin
from .models import Customer, Barber, Service, Schedule, Appointment


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ("user", "phone", "address")
    search_fields = ("user__username", "user__first_name", "user__last_name", "phone")


@admin.register(Barber)
class BarberAdmin(admin.ModelAdmin):
    list_display = ("name", "phone", "specialization", "status")
    list_filter = ("status",)
    search_fields = ("name", "phone", "specialization")


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("name", "price", "duration", "status")
    list_filter = ("status",)
    search_fields = ("name",)


@admin.register(Schedule)
class ScheduleAdmin(admin.ModelAdmin):
    list_display = ("barber", "date", "start_time", "end_time", "is_available")
    list_filter = ("date", "is_available", "barber")
    search_fields = ("barber__name",)


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = (
        "customer",
        "barber",
        "service",
        "appointment_date",
        "appointment_time",
        "status",
    )
    list_filter = ("status", "appointment_date", "barber", "service")
    search_fields = (
        "customer__user__username",
        "barber__name",
        "service__name",
    )