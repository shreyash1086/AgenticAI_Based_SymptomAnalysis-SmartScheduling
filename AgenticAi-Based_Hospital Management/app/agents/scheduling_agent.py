from datetime import datetime, timedelta
from app.models.schemas import SpecialtyOutput, SchedulingOutput


# Simulated doctor database
DOCTOR_POOL = {
    "Cardiology": ["Dr. A. Sharma", "Dr. R. Patil"],
    "Neurology": ["Dr. S. Mehta"],
    "General Physician": ["Dr. P. Kulkarni"],
    "Dermatology": ["Dr. N. Joshi"]
}


def run_scheduling_agent(specialty: SpecialtyOutput) -> SchedulingOutput:
    """
    Simulates appointment scheduling based on specialty and priority.
    """

    print("[Scheduling Agent] This agent has been called.")

    doctors = DOCTOR_POOL.get(specialty.specialty, ["Dr. On-Call"])

    selected_doctor = doctors[0]

    # Urgent → same day, Routine → next day
    if specialty.priority == "urgent":
        appointment_time = datetime.now() + timedelta(hours=2)
    else:
        appointment_time = datetime.now() + timedelta(days=1)

    return SchedulingOutput(
        doctor_name=selected_doctor,
        appointment_time=appointment_time.strftime("%Y-%m-%d %H:%M"),
        location="City Hospital – OPD Block",
        status="confirmed"
    )
