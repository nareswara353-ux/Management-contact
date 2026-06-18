from django import forms
from .models import Contact, Tag

class ContactForm(forms.ModelForm):
    tags = forms.ModelMultipleChoiceField(
        queryset=Tag.objects.all(),
        widget=forms.SelectMultiple(attrs={'class': 'form-select'}),
        required=False
    )
    class Meta:
        model = Contact
        fields = ['first_name', 'last_name', 'phone', 'email', 'address',
                  'tags', 'is_favorite', 'birth_date', 'notes']
        widgets = {
            'address': forms.Textarea(attrs={'rows': 3}),
            'notes': forms.Textarea(attrs={'rows': 3}),
            'birth_date': forms.DateInput(attrs={'type': 'date'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        phone = cleaned_data.get('phone')
        email = cleaned_data.get('email')
        instance = self.instance
        if phone:
            qs = Contact.objects.filter(phone=phone, is_deleted=False)
            if instance.pk:
                qs = qs.exclude(pk=instance.pk)
            if qs.exists():
                self.add_error('phone', 'Nomor telepon sudah terdaftar!')
        if email:
            qs = Contact.objects.filter(email=email, is_deleted=False)
            if instance.pk:
                qs = qs.exclude(pk=instance.pk)
            if qs.exists():
                self.add_error('email', 'Email sudah terdaftar!')
        return cleaned_data