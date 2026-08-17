from datetime import datetime, timedelta

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render

from .forms import RegistrationForm, AppointmentForm
from .models import (
    Customer,
    Appointment,
    Barber,
    Schedule,
    Service,
)


# =========================================================
# HELPERS
# =========================================================

def is_admin(user):
    """
    Only staff/admin users can access management pages.
    """
    return user.is_authenticated and user.is_staff


# =========================================================
# HOME
# =========================================================

def home(request):

    services = Service.objects.filter(
        status="Active"
    )

    barbers = Barber.objects.filter(
        status="Active"
    )

    context = {
        "services": services,
        "barbers": barbers,
    }

    return render(
        request,
        "scheduling/home.html",
        context
    )


# =========================================================
# REGISTER
# =========================================================

def register(request):

    if request.user.is_authenticated:
        return redirect("home")

    if request.method == "POST":

        form = RegistrationForm(request.POST)

        if form.is_valid():

            first_name = form.cleaned_data["first_name"]
            last_name = form.cleaned_data["last_name"]
            username = form.cleaned_data["username"]
            phone = form.cleaned_data["phone"]
            address = form.cleaned_data["address"]
            password = form.cleaned_data["password"]

            user = User.objects.create_user(
                username=username,
                password=password,
                first_name=first_name,
                last_name=last_name,
            )

            Customer.objects.create(
                user=user,
                phone=phone,
                address=address,
            )

            messages.success(
                request,
                "Account created successfully. You can now login."
            )

            return redirect("login")

    else:

        form = RegistrationForm()

    context = {
        "form": form,
    }

    return render(
        request,
        "scheduling/register.html",
        context
    )


# =========================================================
# LOGIN
# =========================================================

def login_view(request):

    if request.user.is_authenticated:

        if request.user.is_staff:
            return redirect("admin_dashboard")

        return redirect("home")


    if request.method == "POST":

        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:

            login(request, user)

            messages.success(
                request,
                "Login successful."
            )

            # =============================================
            # ADMIN / STAFF USER
            # =============================================

            if user.is_staff:

                return redirect(
                    "admin_dashboard"
                )


            # =============================================
            # NORMAL CUSTOMER
            # =============================================

            return redirect(
                "home"
            )


        messages.error(
            request,
            "Invalid username or password."
        )


    return render(
        request,
        "scheduling/login.html"
    )

    if request.user.is_authenticated:
        return redirect("home")

    if request.method == "POST":

        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:

            login(request, user)

            messages.success(
                request,
                "Login successful."
            )

            return redirect("home")

        messages.error(
            request,
            "Invalid username or password."
        )

    return render(
        request,
        "scheduling/login.html"
    )


# =========================================================
# LOGOUT
# =========================================================

@login_required
def logout_view(request):

    logout(request)

    messages.success(
        request,
        "You have been logged out."
    )

    return redirect("home")


# =========================================================
# BOOK APPOINTMENT
# =========================================================

@login_required
def book_appointment(request):

    try:

        customer = Customer.objects.get(
            user=request.user
        )

    except Customer.DoesNotExist:

        messages.error(
            request,
            "Customer profile not found."
        )

        return redirect("home")

    if request.method == "POST":

        form = AppointmentForm(
            request.POST
        )

        if form.is_valid():

            appointment = form.save(
                commit=False
            )

            appointment.customer = customer
            appointment.status = "Pending"

            appointment.save()

            messages.success(
                request,
                "Your appointment has been booked successfully."
            )

            return redirect(
                "booking_success"
            )

    else:

        form = AppointmentForm()

    context = {
        "form": form,
    }

    return render(
        request,
        "scheduling/book_appointment.html",
        context
    )


# =========================================================
# BOOKING SUCCESS
# =========================================================

@login_required
def booking_success(request):

    return render(
        request,
        "scheduling/booking_success.html"
    )


# =========================================================
# MY APPOINTMENTS
# =========================================================

@login_required
def my_appointments(request):

    try:

        customer = Customer.objects.get(
            user=request.user
        )

        appointments = (
            Appointment.objects
            .filter(customer=customer)
            .select_related(
                "service",
                "barber",
                "schedule"
            )
            .order_by(
                "-appointment_date",
                "-appointment_time"
            )
        )

    except Customer.DoesNotExist:

        appointments = []

    context = {
        "appointments": appointments,
    }

    return render(
        request,
        "scheduling/my_appointments.html",
        context
    )


# =========================================================
# GET BARBER SCHEDULES
# =========================================================

@login_required
def get_barber_schedules(request):

    barber_id = request.GET.get(
        "barber_id"
    )

    if not barber_id:

        return JsonResponse(
            {
                "schedules": []
            }
        )

    schedules = (
        Schedule.objects
        .filter(
            barber_id=barber_id,
            is_available=True
        )
        .order_by(
            "date",
            "start_time"
        )
    )

    data = []

    for schedule in schedules:

        data.append(
            {
                "id": schedule.id,

                "date": schedule.date.strftime(
                    "%Y-%m-%d"
                ),

                "start_time": schedule.start_time.strftime(
                    "%H:%M"
                ),

                "end_time": schedule.end_time.strftime(
                    "%H:%M"
                ),

                "label": (
                    f"{schedule.date.strftime('%d %b %Y')} — "
                    f"{schedule.start_time.strftime('%I:%M %p')} - "
                    f"{schedule.end_time.strftime('%I:%M %p')}"
                ),
            }
        )

    return JsonResponse(
        {
            "schedules": data
        }
    )


# =========================================================
# GET AVAILABLE TIMES
# =========================================================

@login_required
def get_available_times(request):

    barber_id = request.GET.get(
        "barber_id"
    )

    date_string = request.GET.get(
        "date"
    )

    schedule_id = request.GET.get(
        "schedule_id"
    )

    if not barber_id or not date_string:

        return JsonResponse(
            {
                "times": []
            }
        )

    try:

        selected_date = datetime.strptime(
            date_string,
            "%Y-%m-%d"
        ).date()

    except ValueError:

        return JsonResponse(
            {
                "times": []
            }
        )

    schedules = Schedule.objects.filter(
        barber_id=barber_id,
        date=selected_date,
        is_available=True
    )

    if schedule_id:

        schedules = schedules.filter(
            id=schedule_id
        )

    booked_times = (
        Appointment.objects
        .filter(
            barber_id=barber_id,
            appointment_date=selected_date,
            status__in=[
                "Pending",
                "Confirmed",
            ]
        )
        .values_list(
            "appointment_time",
            flat=True
        )
    )

    booked_times = set(
        booked_times
    )

    times = []

    for schedule in schedules:

        current_time = datetime.combine(
            selected_date,
            schedule.start_time
        )

        end_time = datetime.combine(
            selected_date,
            schedule.end_time
        )

        while current_time < end_time:

            current_time_only = current_time.time()

            if current_time_only not in booked_times:

                times.append(
                    {
                        "value": current_time.strftime(
                            "%H:%M"
                        ),

                        "label": current_time.strftime(
                            "%I:%M %p"
                        ),
                    }
                )

            current_time += timedelta(
                minutes=30
            )

    return JsonResponse(
        {
            "times": times
        }
    )


# =========================================================
# ADMIN DASHBOARD
# =========================================================

@login_required
@user_passes_test(
    is_admin,
    login_url="home"
)
def dashboard(request):

    customers_count = Customer.objects.count()

    barbers_count = Barber.objects.filter(
        status="Active"
    ).count()

    services_count = Service.objects.filter(
        status="Active"
    ).count()

    appointments_count = Appointment.objects.count()

    pending_count = Appointment.objects.filter(
        status="Pending"
    ).count()

    confirmed_count = Appointment.objects.filter(
        status="Confirmed"
    ).count()

    completed_count = Appointment.objects.filter(
        status="Completed"
    ).count()

    cancelled_count = Appointment.objects.filter(
        status="Cancelled"
    ).count()

    recent_appointments = (
        Appointment.objects
        .select_related(
            "customer",
            "service",
            "barber",
            "schedule"
        )
        .order_by(
            "-created_at"
        )[:5]
    )

    context = {
        "customers_count": customers_count,
        "barbers_count": barbers_count,
        "services_count": services_count,
        "appointments_count": appointments_count,
        "pending_count": pending_count,
        "confirmed_count": confirmed_count,
        "completed_count": completed_count,
        "cancelled_count": cancelled_count,
        "recent_appointments": recent_appointments,
    }

    return render(
        request,
        "scheduling/admin_dashboard.html",
        context
    )


# =========================================================
# APPOINTMENT MANAGEMENT
# =========================================================

@login_required
@user_passes_test(
    is_admin,
    login_url="home"
)
def appointment_management(request):

    appointments = (
        Appointment.objects
        .select_related(
            "customer",
            "service",
            "barber",
            "schedule"
        )
        .order_by(
            "-appointment_date",
            "-appointment_time"
        )
    )

    status_filter = request.GET.get(
        "status"
    )

    if status_filter:

        appointments = appointments.filter(
            status=status_filter
        )

    search = request.GET.get(
        "search"
    )

    if search:

        appointments = (
            appointments.filter(
                customer__user__username__icontains=search
            )
            | appointments.filter(
                customer__user__first_name__icontains=search
            )
            | appointments.filter(
                customer__user__last_name__icontains=search
            )
            | appointments.filter(
                service__name__icontains=search
            )
            | appointments.filter(
                barber__name__icontains=search
            )
        )

    total_count = Appointment.objects.count()

    pending_count = Appointment.objects.filter(
        status="Pending"
    ).count()

    confirmed_count = Appointment.objects.filter(
        status="Confirmed"
    ).count()

    completed_count = Appointment.objects.filter(
        status="Completed"
    ).count()

    cancelled_count = Appointment.objects.filter(
        status="Cancelled"
    ).count()

    context = {
        "appointments": appointments,
        "total_count": total_count,
        "pending_count": pending_count,
        "confirmed_count": confirmed_count,
        "completed_count": completed_count,
        "cancelled_count": cancelled_count,
        "status_filter": status_filter,
        "search": search,
    }

    return render(
        request,
        "scheduling/appointment_management.html",
        context
    )


# =========================================================
# UPDATE APPOINTMENT STATUS
# =========================================================

@login_required
@user_passes_test(
    is_admin,
    login_url="home"
)
def update_appointment_status(
    request,
    appointment_id
):

    appointment = get_object_or_404(
        Appointment,
        id=appointment_id
    )

    if request.method == "POST":

        new_status = request.POST.get(
            "status"
        )

        allowed_statuses = [
            "Pending",
            "Confirmed",
            "Cancelled",
            "Completed",
        ]

        if new_status in allowed_statuses:

            appointment.status = new_status

            appointment.save(
                update_fields=[
                    "status"
                ]
            )

            messages.success(
                request,
                f"Appointment status updated to {new_status}."
            )

        else:

            messages.error(
                request,
                "Invalid appointment status."
            )

    return redirect(
        "appointment_management"
    )


# =========================================================
# CONFIRM APPOINTMENT
# =========================================================

@login_required
@user_passes_test(
    is_admin,
    login_url="home"
)
def confirm_appointment(
    request,
    appointment_id
):

    appointment = get_object_or_404(
        Appointment,
        id=appointment_id
    )

    appointment.status = "Confirmed"

    appointment.save(
        update_fields=[
            "status"
        ]
    )

    messages.success(
        request,
        "Appointment confirmed successfully."
    )

    return redirect(
        "appointment_management"
    )


# =========================================================
# CANCEL APPOINTMENT
# =========================================================

@login_required
@user_passes_test(
    is_admin,
    login_url="home"
)
def cancel_appointment(
    request,
    appointment_id
):

    appointment = get_object_or_404(
        Appointment,
        id=appointment_id
    )

    appointment.status = "Cancelled"

    appointment.save(
        update_fields=[
            "status"
        ]
    )

    messages.success(
        request,
        "Appointment cancelled successfully."
    )

    return redirect(
        "appointment_management"
    )


# =========================================================
# COMPLETE APPOINTMENT
# =========================================================

@login_required
@user_passes_test(
    is_admin,
    login_url="home"
)
def complete_appointment(
    request,
    appointment_id
):

    appointment = get_object_or_404(
        Appointment,
        id=appointment_id
    )

    appointment.status = "Completed"

    appointment.save(
        update_fields=[
            "status"
        ]
    )

    messages.success(
        request,
        "Appointment marked as completed."
    )

    return redirect(
        "appointment_management"
    )


# =========================================================
# BARBER MANAGEMENT
# =========================================================

@login_required
@user_passes_test(
    is_admin,
    login_url="home"
)
def barber_management(request):

    barbers = Barber.objects.all().order_by(
        "name"
    )

    context = {
        "barbers": barbers,
    }

    return render(
        request,
        "scheduling/barber_management.html",
        context
    )


# =========================================================
# ADD BARBER
# =========================================================

@login_required
@user_passes_test(
    is_admin,
    login_url="home"
)
def add_barber(request):

    if request.method == "POST":

        name = request.POST.get(
            "name",
            ""
        ).strip()

        specialization = request.POST.get(
            "specialization",
            ""
        ).strip()

        status = request.POST.get(
            "status",
            "Active"
        )

        if not name:

            messages.error(
                request,
                "Barber name is required."
            )

            return redirect(
                "barber_management"
            )

        if status not in [
            "Active",
            "Inactive",
        ]:

            status = "Active"

        Barber.objects.create(
            name=name,
            specialization=specialization,
            status=status,
        )

        messages.success(
            request,
            f"{name} has been added successfully."
        )

        return redirect(
            "barber_management"
        )

    return redirect(
        "barber_management"
    )


# =========================================================
# EDIT BARBER
# =========================================================

@login_required
@user_passes_test(
    is_admin,
    login_url="home"
)
def edit_barber(request, barber_id):

    barber = get_object_or_404(
        Barber,
        id=barber_id
    )

    if request.method == "POST":

        name = request.POST.get(
            "name",
            ""
        ).strip()

        phone = request.POST.get(
            "phone",
            ""
        ).strip()

        specialization = request.POST.get(
            "specialization",
            ""
        ).strip()

        status = request.POST.get(
            "status",
            "Active"
        )

        if not name:

            messages.error(
                request,
                "Barber name is required."
            )

            return redirect(
                "edit_barber",
                barber_id=barber.id
            )

        if not phone:

            messages.error(
                request,
                "Phone number is required."
            )

            return redirect(
                "edit_barber",
                barber_id=barber.id
            )

        if status not in [
            "Active",
            "Inactive",
        ]:

            status = "Active"

        barber.name = name
        barber.phone = phone
        barber.specialization = specialization
        barber.status = status

        barber.save()

        messages.success(
            request,
            f"{barber.name} has been updated successfully."
        )

        return redirect(
            "barber_management"
        )

    context = {
        "barber": barber,
    }

    return render(
        request,
        "scheduling/edit_barber.html",
        context
    )


# =========================================================
# TOGGLE BARBER STATUS
# =========================================================

@login_required
@user_passes_test(
    is_admin,
    login_url="home"
)
def toggle_barber_status(
    request,
    barber_id
):

    barber = get_object_or_404(
        Barber,
        id=barber_id
    )

    if barber.status == "Active":

        barber.status = "Inactive"

        message = (
            f"{barber.name} has been deactivated."
        )

    else:

        barber.status = "Active"

        message = (
            f"{barber.name} has been activated."
        )

    barber.save(
        update_fields=[
            "status"
        ]
    )

    messages.success(
        request,
        message
    )

    return redirect(
        "barber_management"
    )


# =========================================================
# DELETE BARBER
# =========================================================

@login_required
@user_passes_test(
    is_admin,
    login_url="home"
)
def delete_barber(
    request,
    barber_id
):

    barber = get_object_or_404(
        Barber,
        id=barber_id
    )

    if request.method == "POST":

        barber_name = barber.name

        barber.delete()

        messages.success(
            request,
            f"{barber_name} has been deleted."
        )

    return redirect(
        "barber_management"
    )


# =========================================================
# SERVICE MANAGEMENT
# =========================================================

@login_required
@user_passes_test(
    is_admin,
    login_url="home"
)
def service_management(request):

    services = Service.objects.all().order_by(
        "name"
    )

    context = {
        "services": services,
    }

    return render(
        request,
        "scheduling/service_management.html",
        context
    )


# =========================================================
# ADD SERVICE
# =========================================================

@login_required
@user_passes_test(
    is_admin,
    login_url="home"
)
def add_service(request):

    if request.method == "POST":

        name = request.POST.get(
            "name",
            ""
        ).strip()

        description = request.POST.get(
            "description",
            ""
        ).strip()

        price = request.POST.get(
            "price",
            ""
        ).strip()

        duration = request.POST.get(
            "duration",
            ""
        ).strip()

        status = request.POST.get(
            "status",
            "Active"
        )

        if not name:

            messages.error(
                request,
                "Service name is required."
            )

            return redirect(
                "service_management"
            )

        if not price:

            messages.error(
                request,
                "Service price is required."
            )

            return redirect(
                "service_management"
            )

        if status not in [
            "Active",
            "Inactive",
        ]:

            status = "Active"

        try:

            Service.objects.create(
                name=name,
                description=description,
                price=price,
                duration=duration,
                status=status,
            )

            messages.success(
                request,
                f"{name} has been added successfully."
            )

        except Exception as e:

            messages.error(
                request,
                f"Unable to add service: {e}"
            )

    return redirect(
        "service_management"
    )


# =========================================================
# EDIT SERVICE
# =========================================================

@login_required
@user_passes_test(
    is_admin,
    login_url="home"
)
def edit_service(request, service_id):

    service = get_object_or_404(
        Service,
        id=service_id
    )

    if request.method == "POST":

        name = request.POST.get(
            "name",
            ""
        ).strip()

        description = request.POST.get(
            "description",
            ""
        ).strip()

        price = request.POST.get(
            "price",
            ""
        ).strip()

        duration = request.POST.get(
            "duration",
            ""
        ).strip()

        status = request.POST.get(
            "status",
            "Active"
        )

        if not name:

            messages.error(
                request,
                "Service name is required."
            )

            return redirect(
                "edit_service",
                service_id=service.id
            )

        if not description:

            messages.error(
                request,
                "Service description is required."
            )

            return redirect(
                "edit_service",
                service_id=service.id
            )

        try:

            price = float(price)

        except (TypeError, ValueError):

            messages.error(
                request,
                "Please enter a valid price."
            )

            return redirect(
                "edit_service",
                service_id=service.id
            )

        try:

            duration = int(duration)

        except (TypeError, ValueError):

            messages.error(
                request,
                "Please enter a valid duration."
            )

            return redirect(
                "edit_service",
                service_id=service.id
            )

        if price < 0:

            messages.error(
                request,
                "Price cannot be negative."
            )

            return redirect(
                "edit_service",
                service_id=service.id
            )

        if duration <= 0:

            messages.error(
                request,
                "Duration must be greater than zero."
            )

            return redirect(
                "edit_service",
                service_id=service.id
            )

        if status not in [
            "Active",
            "Inactive",
        ]:

            status = "Active"

        service.name = name
        service.description = description
        service.price = price
        service.duration = duration
        service.status = status

        service.save()

        messages.success(
            request,
            f"{service.name} has been updated successfully."
        )

        return redirect(
            "service_management"
        )

    context = {
        "service": service,
    }

    return render(
        request,
        "scheduling/edit_service.html",
        context
    )


# =========================================================
# TOGGLE SERVICE STATUS
# =========================================================

@login_required
@user_passes_test(
    is_admin,
    login_url="home"
)
def toggle_service_status(
    request,
    service_id
):

    service = get_object_or_404(
        Service,
        id=service_id
    )

    if service.status == "Active":

        service.status = "Inactive"

        message = (
            f"{service.name} has been deactivated."
        )

    else:

        service.status = "Active"

        message = (
            f"{service.name} has been activated."
        )

    service.save(
        update_fields=[
            "status"
        ]
    )

    messages.success(
        request,
        message
    )

    return redirect(
        "service_management"
    )


# =========================================================
# DELETE SERVICE
# =========================================================

@login_required
@user_passes_test(
    is_admin,
    login_url="home"
)
def delete_service(
    request,
    service_id
):

    service = get_object_or_404(
        Service,
        id=service_id
    )

    if request.method == "POST":

        service_name = service.name

        service.delete()

        messages.success(
            request,
            f"{service_name} has been deleted."
        )

    return redirect(
        "service_management"
    )


# =========================================================
# SCHEDULE MANAGEMENT
# =========================================================

@login_required
@user_passes_test(
    is_admin,
    login_url="home"
)
def schedule_management(request):

    schedules = (
        Schedule.objects
        .select_related("barber")
        .order_by(
            "date",
            "start_time"
        )
    )

    context = {
        "schedules": schedules,
    }

    return render(
        request,
        "scheduling/schedule_management.html",
        context
    )


# =========================================================
# ADD SCHEDULE
# =========================================================

@login_required
@user_passes_test(
    is_admin,
    login_url="home"
)
def add_schedule(request):

    if request.method == "POST":

        barber_id = request.POST.get(
            "barber"
        )

        date = request.POST.get(
            "date"
        )

        start_time = request.POST.get(
            "start_time"
        )

        end_time = request.POST.get(
            "end_time"
        )

        is_available = (
            request.POST.get(
                "is_available"
            ) == "on"
        )

        if (
            not barber_id
            or not date
            or not start_time
            or not end_time
        ):

            messages.error(
                request,
                "Please fill in all required fields."
            )

            return redirect(
                "schedule_management"
            )

        barber = get_object_or_404(
            Barber,
            id=barber_id
        )

        Schedule.objects.create(
            barber=barber,
            date=date,
            start_time=start_time,
            end_time=end_time,
            is_available=is_available,
        )

        messages.success(
            request,
            f"Schedule for {barber.name} has been added successfully."
        )

        return redirect(
            "schedule_management"
        )

    barbers = Barber.objects.filter(
        status="Active"
    ).order_by(
        "name"
    )

    context = {
        "barbers": barbers,
    }

    return render(
        request,
        "scheduling/add_schedule.html",
        context
    )


# =========================================================
# EDIT SCHEDULE
# =========================================================

@login_required
@user_passes_test(
    is_admin,
    login_url="home"
)
def edit_schedule(
    request,
    schedule_id
):

    schedule = get_object_or_404(
        Schedule,
        id=schedule_id
    )

    if request.method == "POST":

        barber_id = request.POST.get(
            "barber"
        )

        date = request.POST.get(
            "date"
        )

        start_time = request.POST.get(
            "start_time"
        )

        end_time = request.POST.get(
            "end_time"
        )

        is_available = (
            request.POST.get(
                "is_available"
            ) == "on"
        )

        if (
            not barber_id
            or not date
            or not start_time
            or not end_time
        ):

            messages.error(
                request,
                "Please fill in all required fields."
            )

            return redirect(
                "edit_schedule",
                schedule_id=schedule.id
            )

        barber = get_object_or_404(
            Barber,
            id=barber_id
        )

        schedule.barber = barber
        schedule.date = date
        schedule.start_time = start_time
        schedule.end_time = end_time
        schedule.is_available = is_available

        schedule.save()

        messages.success(
            request,
            "Schedule updated successfully."
        )

        return redirect(
            "schedule_management"
        )

    barbers = Barber.objects.filter(
        status="Active"
    ).order_by(
        "name"
    )

    context = {
        "schedule": schedule,
        "barbers": barbers,
    }

    return render(
        request,
        "scheduling/edit_schedule.html",
        context
    )


# =========================================================
# TOGGLE SCHEDULE AVAILABILITY
# =========================================================

@login_required
@user_passes_test(
    is_admin,
    login_url="home"
)
def toggle_schedule_availability(
    request,
    schedule_id
):

    schedule = get_object_or_404(
        Schedule,
        id=schedule_id
    )

    if schedule.is_available:

        schedule.is_available = False

        message = (
            f"Schedule for {schedule.barber.name} "
            f"on {schedule.date} has been made unavailable."
        )

    else:

        schedule.is_available = True

        message = (
            f"Schedule for {schedule.barber.name} "
            f"on {schedule.date} has been made available."
        )

    schedule.save(
        update_fields=[
            "is_available"
        ]
    )

    messages.success(
        request,
        message
    )

    return redirect(
        "schedule_management"
    )


# =========================================================
# DELETE SCHEDULE
# =========================================================

@login_required
@user_passes_test(
    is_admin,
    login_url="home"
)
def delete_schedule(
    request,
    schedule_id
):

    schedule = get_object_or_404(
        Schedule,
        id=schedule_id
    )

    if request.method == "POST":

        schedule_date = schedule.date
        barber_name = schedule.barber.name

        schedule.delete()

        messages.success(
            request,
            f"Schedule for {barber_name} on {schedule_date} has been deleted."
        )

    return redirect(
        "schedule_management"
    )