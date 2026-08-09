from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.generic import CreateView

from apps.accounts.permissions import enquiry_manager_required
from .forms import EnquiryForm, EnquiryNoteForm, EnquiryStatusForm
from .models import Enquiry
from .services import export_enquiries_to_excel


class EnquiryCreateView(CreateView):
    model = Enquiry
    form_class = EnquiryForm
    template_name = "public/contact.html"
    success_url = reverse_lazy("enquiries:thank_you")

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, "Thanks — we'll get back to you shortly.")
        return response


def thank_you(request):
    return render(request, "public/enquiry_thank_you.html")


@enquiry_manager_required
def enquiry_list(request):
    status = request.GET.get("status", "")
    query = request.GET.get("q", "")
    enquiries = Enquiry.objects.select_related("assigned_to").all()
    if status:
        enquiries = enquiries.filter(status=status)
    if query:
        enquiries = enquiries.filter(name__icontains=query) | enquiries.filter(email__icontains=query)
    return render(
        request,
        "admin_panel/enquiries_list.html",
        {"enquiries": enquiries, "status_choices": Enquiry.STATUS_CHOICES, "current_status": status, "query": query},
    )


@enquiry_manager_required
def enquiry_detail(request, pk):
    enquiry = get_object_or_404(Enquiry.objects.prefetch_related("notes__author"), pk=pk)
    status_form = EnquiryStatusForm(instance=enquiry)
    note_form = EnquiryNoteForm()

    if request.method == "POST":
        if "update_status" in request.POST:
            status_form = EnquiryStatusForm(request.POST, instance=enquiry)
            if status_form.is_valid():
                status_form.save()
                messages.success(request, "Enquiry updated.")
                return redirect("enquiries:detail", pk=pk)
        elif "add_note" in request.POST:
            note_form = EnquiryNoteForm(request.POST)
            if note_form.is_valid():
                note = note_form.save(commit=False)
                note.enquiry = enquiry
                note.author = request.user
                note.save()
                messages.success(request, "Note added.")
                return redirect("enquiries:detail", pk=pk)

    return render(
        request,
        "admin_panel/enquiry_detail.html",
        {"enquiry": enquiry, "status_form": status_form, "note_form": note_form},
    )


@enquiry_manager_required
def enquiry_export(request):
    status = request.GET.get("status", "")
    return export_enquiries_to_excel(status)
