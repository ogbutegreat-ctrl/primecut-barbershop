from datetime import datetime

from django import forms
from django.contrib.auth.models import User

from .models import (
    Appointment,
    Barber,
    Customer,
    Schedule,
    Service,
)


# ==========================================
# CUSTOMER REGISTRATION FORM
# ==========================================

class RegistrationForm(forms.Form):

    first_name = forms.CharField(
        max_length=50,
        label="First Name",
    )

    last_name = forms.CharField(
        max_length=50,
        label="Last Name",
    )

    username = forms.CharField(
        max_length=150,
        label="Username",
    )

    phone = forms.CharField(
        max_length=15,
        label="Phone Number",
    )

    address = forms.CharField(
        required=False,
        widget=forms.Textarea(
            attrs={"rows": 3}
        ),
        label="Address",
    )

    password = forms.CharField(
        widget=forms.PasswordInput,
        label="Password",
    )

    confirm_password = forms.CharField(
        widget=forms.PasswordInput,
        label="Confirm Password",
    )

    def clean_username(self):

        username = self.cleaned_data["username"]

        if User.objects.filter(
            username=username
        ).exists():

            raise forms.ValidationError(
                "This username is already taken."
            )

        return username

    def clean(self):

        cleaned_data = super().clean()

        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get(
            "confirm_password"
        )

        if password and confirm_password:

            if password != confirm_password:

                raise forms.ValidationError(
                    "Passwords do not match."
                )

        return cleaned_data


# ==========================================
# APPOINTMENT FORM
# ==========================================

class AppointmentForm(forms.ModelForm):

    appointment_time = forms.CharField(
        required=True,
        label="Appointment Time",
        widget=forms.Select(
            choices=[
                (
                    "",
                    "Select an available time"
                )
            ]
        ),
    )

    class Meta:

        model = Appointment

        fields = [
            "service",
            "barber",
            "schedule",
            "appointment_date",
            "appointment_time",
        ]

        widgets = {

            "appointment_date": forms.DateInput(
                attrs={
                    "type": "date"
                }
            ),

            "service": forms.Select(),

            "barber": forms.Select(),

            "schedule": forms.Select(),

        }

    def __init__(
        self,
        *args,
        **kwargs
    ):

        super().__init__(
            *args,
            **kwargs
        )

        # ==================================
        # ACTIVE SERVICES
        # ==================================

        self.fields[
            "service"
        ].queryset = Service.objects.filter(
            status="Active"
        )

        # ==================================
        # ACTIVE BARBERS
        # ==================================

        self.fields[
            "barber"
        ].queryset = Barber.objects.filter(
            status="Active"
        )

        # ==================================
        # AVAILABLE SCHEDULES
        # ==================================

        self.fields[
            "schedule"
        ].queryset = Schedule.objects.filter(
            is_available=True
        )

        # ==================================
        # TIME DROPDOWN
        # ==================================
        #
        # The JavaScript in book_appointment.html
        # dynamically fills this dropdown.
        #
        # We deliberately use CharField instead
        # of ChoiceField so Django does not reject
        # dynamically generated times.
        #

        self.fields[
            "appointment_time"
        ].widget = forms.Select(
            choices=[
                (
                    "",
                    "Select an available time"
                )
            ]
        )

    def clean(self):

        cleaned_data = super().clean()

        barber = cleaned_data.get(
            "barber"
        )

        schedule = cleaned_data.get(
            "schedule"
        )

        appointment_date = cleaned_data.get(
            "appointment_date"
        )

        appointment_time = cleaned_data.get(
            "appointment_time"
        )

        # ==================================
        # REQUIRED FIELDS
        # ==================================

        if not all([
            barber,
            schedule,
            appointment_date,
            appointment_time,
        ]):

            return cleaned_data

        # ==================================
        # SCHEDULE ↔ BARBER
        # ==================================

        if schedule.barber != barber:

            raise forms.ValidationError(
                "The selected schedule does not "
                "belong to the selected barber."
            )

        # ==================================
        # SCHEDULE ↔ DATE
        # ==================================

        if schedule.date != appointment_date:

            raise forms.ValidationError(
                "The selected date does not match "
                "the selected schedule."
            )

        # ==================================
        # CONVERT TIME
        # ==================================

        try:

            appointment_time = datetime.strptime(
                appointment_time,
                "%H:%M"
            ).time()

        except (
            ValueError,
            TypeError
        ):

            raise forms.ValidationError(
                "Please select a valid appointment time."
            )

        # ==================================
        # CHECK WORKING HOURS
        # ==================================

        if not (
            schedule.start_time
            <= appointment_time
            < schedule.end_time
        ):

            raise forms.ValidationError(
                "The selected time is outside "
                "the barber's working hours."
            )

        # ==================================
        # PREVENT DOUBLE BOOKING
        # ==================================

        already_booked = Appointment.objects.filter(
            barber=barber,
            appointment_date=appointment_date,
            appointment_time=appointment_time,
            status__in=[
                "Pending",
                "Confirmed",
            ],
        ).exists()

        if already_booked:

            raise forms.ValidationError(
                "This time slot has already been "
                "booked. Please choose another time."
            )

        # ==================================
        # SAVE CLEAN TIME
        # ==================================

        cleaned_data[
            "appointment_time"
        ] = appointment_time

        return cleaned_data