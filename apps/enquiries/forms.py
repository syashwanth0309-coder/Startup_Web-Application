from django import forms

from .models import Enquiry


class EnquiryForm(forms.ModelForm):
    # Honeypot field: real visitors never fill this in (it's hidden via CSS).
    # Simple, dependency-free spam mitigation per spec §20 ("basic anti-spam
    # protection to public enquiry/testimonial forms").
    website = forms.CharField(required=False, widget=forms.HiddenInput)

    class Meta:
        model = Enquiry
        fields = ["name", "email", "phone", "project_type", "budget_range", "location", "message"]
        widgets = {
            "message": forms.Textarea(attrs={"rows": 5}),
        }

    def clean_website(self):
        value = self.cleaned_data.get("website")
        if value:
            raise forms.ValidationError("Spam detected.")
        return value

    def clean_phone(self):
        phone = self.cleaned_data["phone"].strip()
        digits = "".join(ch for ch in phone if ch.isdigit())
        if len(digits) < 7:
            raise forms.ValidationError("Enter a valid phone number.")
        return phone

    def clean_message(self):
        message = self.cleaned_data["message"].strip()
        if len(message) < 10:
            raise forms.ValidationError("Please provide a little more detail (at least 10 characters).")
        return message


class EnquiryStatusForm(forms.ModelForm):
    class Meta:
        model = Enquiry
        fields = ["status", "assigned_to"]


class EnquiryNoteForm(forms.ModelForm):
    class Meta:
        from .models import EnquiryNote

        model = EnquiryNote
        fields = ["note"]
        widgets = {"note": forms.Textarea(attrs={"rows": 3, "placeholder": "Add an internal note..."})}
