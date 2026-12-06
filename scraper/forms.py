
from django import forms


class ScrapeURLForm(forms.Form):

    url = forms.URLField(
        label="WordPress Blog Post URL",
        max_length=1000,
        widget=forms.URLInput(attrs={
            "class": "form-control",
            "placeholder": "Blog Post URL",
        })
    )
