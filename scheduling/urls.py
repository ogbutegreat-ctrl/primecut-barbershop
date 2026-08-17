from django.urls import path

from scheduling import views


urlpatterns = [

    # =====================================================
    # HOME
    # =====================================================

    path(
        "",
        views.home,
        name="home"
    ),


    # =====================================================
    # AUTHENTICATION
    # =====================================================

    path(
        "login/",
        views.login_view,
        name="login"
    ),

    path(
        "register/",
        views.register,
        name="register"
    ),

    path(
        "logout/",
        views.logout_view,
        name="logout"
    ),


    # =====================================================
    # CUSTOMER APPOINTMENTS
    # =====================================================

    path(
        "book/",
        views.book_appointment,
        name="book_appointment"
    ),

    path(
        "booking-success/",
        views.booking_success,
        name="booking_success"
    ),

    path(
        "my-appointments/",
        views.my_appointments,
        name="my_appointments"
    ),


    # =====================================================
    # APPOINTMENT AJAX
    # =====================================================

    path(
        "get-barber-schedules/",
        views.get_barber_schedules,
        name="get_barber_schedules"
    ),

    path(
        "get-available-times/",
        views.get_available_times,
        name="get_available_times"
    ),


    # =====================================================
    # ADMIN DASHBOARD
    # =====================================================

    path(
        "dashboard/",
        views.dashboard,
        name="dashboard"
    ),

    path(
        "admin-dashboard/",
        views.dashboard,
        name="admin_dashboard"
    ),


    # =====================================================
    # APPOINTMENT MANAGEMENT
    # =====================================================

    path(
        "appointment-management/",
        views.appointment_management,
        name="appointment_management"
    ),

    path(
        "appointment-management/<int:appointment_id>/status/",
        views.update_appointment_status,
        name="update_appointment_status"
    ),

    path(
        "appointment-management/<int:appointment_id>/confirm/",
        views.confirm_appointment,
        name="confirm_appointment"
    ),

    path(
        "appointment-management/<int:appointment_id>/cancel/",
        views.cancel_appointment,
        name="cancel_appointment"
    ),

    path(
        "appointment-management/<int:appointment_id>/complete/",
        views.complete_appointment,
        name="complete_appointment"
    ),


    # =====================================================
    # BARBER MANAGEMENT
    # =====================================================

    path(
        "barbers/",
        views.barber_management,
        name="barber_management"
    ),

    path(
        "barbers/add/",
        views.add_barber,
        name="add_barber"
    ),

    path(
        "barbers/<int:barber_id>/edit/",
        views.edit_barber,
        name="edit_barber"
    ),

    path(
        "barbers/<int:barber_id>/toggle-status/",
        views.toggle_barber_status,
        name="toggle_barber_status"
    ),

    path(
        "barbers/<int:barber_id>/delete/",
        views.delete_barber,
        name="delete_barber"
    ),


    # =====================================================
    # SERVICE MANAGEMENT
    # =====================================================

    path(
        "services/",
        views.service_management,
        name="service_management"
    ),

    path(
        "services/add/",
        views.add_service,
        name="add_service"
    ),

    path(
        "services/<int:service_id>/edit/",
        views.edit_service,
        name="edit_service"
    ),

    path(
        "services/<int:service_id>/toggle/",
        views.toggle_service_status,
        name="toggle_service_status"
    ),

    path(
        "services/<int:service_id>/delete/",
        views.delete_service,
        name="delete_service"
    ),


    # =====================================================
    # SCHEDULE MANAGEMENT
    # =====================================================

    path(
        "schedules/",
        views.schedule_management,
        name="schedule_management"
    ),

    path(
        "schedules/add/",
        views.add_schedule,
        name="add_schedule"
    ),

    path(
        "schedules/<int:schedule_id>/edit/",
        views.edit_schedule,
        name="edit_schedule"
    ),

    path(
        "schedules/<int:schedule_id>/toggle/",
        views.toggle_schedule_availability,
        name="toggle_schedule_availability"
    ),

    path(
        "schedules/<int:schedule_id>/delete/",
        views.delete_schedule,
        name="delete_schedule"
    ),

]