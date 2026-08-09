"""Business logic kept out of views, per DRY/service-layer guidance in the plan."""
from django.http import HttpResponse
from openpyxl import Workbook
from openpyxl.utils import get_column_letter

from .models import Enquiry


def export_enquiries_to_excel(status: str = "") -> HttpResponse:
    enquiries = Enquiry.objects.select_related("assigned_to").all()
    if status:
        enquiries = enquiries.filter(status=status)

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Enquiries"

    headers = [
        "Enquiry ID", "Name", "Email", "Phone", "Project Type", "Budget",
        "Location", "Message", "Status", "Created Date", "Updated Date",
    ]
    sheet.append(headers)

    for enquiry in enquiries:
        sheet.append([
            enquiry.pk,
            enquiry.name,
            enquiry.email,
            enquiry.phone,
            enquiry.get_project_type_display() if enquiry.project_type else "",
            enquiry.get_budget_range_display() if enquiry.budget_range else "",
            enquiry.location,
            enquiry.message,
            enquiry.get_status_display(),
            enquiry.created_at.strftime("%Y-%m-%d %H:%M"),
            enquiry.updated_at.strftime("%Y-%m-%d %H:%M"),
        ])

    for idx, _ in enumerate(headers, start=1):
        sheet.column_dimensions[get_column_letter(idx)].width = 20

    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    filename = f"enquiries_{status or 'all'}.xlsx"
    response["Content-Disposition"] = f'attachment; filename="{filename}"'
    workbook.save(response)
    return response
