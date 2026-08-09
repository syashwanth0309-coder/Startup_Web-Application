from django import forms

from .models import Testimonial


class TestimonialForm(forms.ModelForm):
    website = forms.CharField(required=False, widget=forms.HiddenInput)  # honeypot

    class Meta:
        model = Testimonial
        fields = ["name", "rating", "comment", "project", "image"]
        widgets = {"comment": forms.Textarea(attrs={"rows": 4})}

    def clean_website(self):
        value = self.cleaned_data.get("website")
        if value:
            raise forms.ValidationError("Spam detected.")
        return value
