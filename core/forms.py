from django import forms
from django.core.exceptions import ValidationError
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Submit
from .models import CandidateProfile, RecruiterProfile, Testimonial, JobOffer, Category, Experience, Education
import json
from django.forms import inlineformset_factory


class CustomUserCreationForm(UserCreationForm):
    profile_type = forms.ChoiceField(
        choices=[('candidate', 'Candidat'), ('recruiter', 'Recruteur')],
        widget=forms.RadioSelect(attrs={'class': 'form-radio'}),
        label="Type de profil"
    )
    full_name = forms.CharField(
        max_length=200,
        required=True,
        widget=forms.TextInput(attrs={
            'id': 'fullName',
            'class': 'form-input w-full p-2 border rounded',
            'placeholder': 'Entrez votre nom complet'
        })
    )
    skills = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'id': 'skills',
            'class': 'form-input w-full p-2 border rounded',
            'placeholder': 'Ex: Python, Gestion de projet'
        }),
        label="Compétences (séparées par des virgules)"
    )
    cv_file = forms.FileField(
        required=False,
        widget=forms.FileInput(attrs={
            'id': 'cvFile',
            'class': 'form-input w-full p-2 border rounded',
            'accept': 'application/pdf,application/msword,application/vnd.openxmlformats-officedocument.wordprocessingml.document'
        })
    )
    profile_picture = forms.ImageField(
        required=False,
        widget=forms.FileInput(attrs={
            'id': 'profilePicture',
            'class': 'form-input w-full p-2 border rounded',
            'accept': 'image/jpeg,image/png'
        })
    )
    social_links = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'id': 'socialLinks',
            'class': 'form-input w-full p-2 border rounded',
            'placeholder': 'Ex: {"Facebook": "https://facebook.com/votre-profil"}'
        }),
        label="Liens sociaux (JSON)"
    )
    sectors = forms.ModelMultipleChoiceField(
        queryset=Category.objects.all(),
        widget=forms.CheckboxSelectMultiple(),
        required=False,
        label="Secteurs d'activité"
    )
    company_name = forms.CharField(
        max_length=200,
        required=False,
        widget=forms.TextInput(attrs={
            'id': 'companyName',
            'class': 'form-input w-full p-2 border rounded',
            'placeholder': 'Entrez le nom de l’entreprise'
        })
    )
    company_description = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'id': 'companyDescription',
            'class': 'form-input w-full p-2 border rounded',
            'rows': 4,
            'placeholder': 'Décrivez votre entreprise'
        })
    )

    class Meta:
        model = User
        fields = [
            'username', 'password1', 'password2', 'profile_type', 'full_name', 'skills',
            'cv_file', 'profile_picture', 'social_links', 'sectors',
            'company_name', 'company_description'
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.form_enctype = 'multipart/form-data'
        self.helper.add_input(Submit('submit', 'S’inscrire',
                                     css_class='bg-orange-500 text-white px-4 py-2 rounded hover:bg-orange-600 w-full'))

    def clean_social_links(self):
        social_links = self.cleaned_data.get('social_links')
        if social_links:
            try:
                json.loads(social_links)
            except json.JSONDecodeError:
                raise ValidationError("Le format JSON est invalide.")
        return social_links

    def clean_cv_file(self):
        cv_file = self.cleaned_data.get('cv_file')
        if cv_file and cv_file.size > 5 * 1024 * 1024:
            raise ValidationError("Le fichier CV ne doit pas dépasser 5 Mo.")
        return cv_file

    def clean_profile_picture(self):
        profile_picture = self.cleaned_data.get('profile_picture')
        if profile_picture and profile_picture.size > 2 * 1024 * 1024:
            raise ValidationError("La photo de profil ne doit pas dépasser 2 Mo.")
        return profile_picture

    def clean(self):
        cleaned_data = super().clean()
        if cleaned_data.get('profile_type') == 'recruiter':
            if not cleaned_data.get('company_name'):
                self.add_error('company_name', "Nom de l’entreprise requis.")
            if not cleaned_data.get('company_description'):
                self.add_error('company_description', "Description de l’entreprise requise.")
        return cleaned_data


# Formset for experiences
ExperienceFormSet = inlineformset_factory(
    CandidateProfile, Experience,
    fields=('title', 'company', 'years_experience', 'start_date', 'end_date', 'is_ongoing'),
    extra=1,
    widgets={
        'title': forms.TextInput(attrs={'class': 'form-input w-full p-2 border rounded'}),
        'company': forms.TextInput(attrs={'class': 'form-input w-full p-2 border rounded'}),
        'years_experience': forms.NumberInput(attrs={'class': 'form-input w-full p-2 border rounded', 'min': 0}),
        'start_date': forms.DateInput(attrs={'class': 'form-input w-full p-2 border rounded', 'type': 'date'}),
        'end_date': forms.DateInput(attrs={'class': 'form-input w-full p-2 border rounded', 'type': 'date'}),
        'is_ongoing': forms.CheckboxInput(attrs={'class': 'form-checkbox'})
    }
)


# Formset for educations
EducationFormSet = inlineformset_factory(
    CandidateProfile, Education,
    fields=('school', 'degree', 'description', 'diploma_file', 'start_year', 'end_year', 'is_ongoing'),
    extra=1,
    widgets={
        'school': forms.TextInput(attrs={'class': 'form-input w-full p-2 border rounded'}),
        'degree': forms.TextInput(attrs={'class': 'form-input w-full p-2 border rounded'}),
        'description': forms.Textarea(attrs={'class': 'form-input w-full p-2 border rounded', 'rows': 3}),
        'diploma_file': forms.FileInput(attrs={'class': 'form-input w-full p-2 border rounded'}),
        'start_year': forms.NumberInput(attrs={'class': 'form-input w-full p-2 border rounded', 'min': 1900}),
        'end_year': forms.NumberInput(attrs={'class': 'form-input w-full p-2 border rounded', 'min': 1900}),
        'is_ongoing': forms.CheckboxInput(attrs={'class': 'form-checkbox'})
    }
)


class CandidateProfileForm(forms.ModelForm):
    social_links = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-input w-full p-2 border rounded'}),
        label="Liens sociaux (JSON)"
    )
    sectors = forms.ModelMultipleChoiceField(
        queryset=Category.objects.all(),
        widget=forms.CheckboxSelectMultiple(),
        required=False
    )

    class Meta:
        model = CandidateProfile
        fields = ['full_name', 'skills', 'cv_file', 'profile_picture', 'social_links', 'sectors']
        widgets = {
            'full_name': forms.TextInput(attrs={'class': 'form-input w-full p-2 border rounded'}),
            'skills': forms.TextInput(attrs={'class': 'form-input w-full p-2 border rounded'}),
            'profile_picture': forms.FileInput(attrs={'class': 'form-input w-full p-2 border rounded'}),
            'cv_file': forms.FileInput(attrs={'class': 'form-input w-full p-2 border rounded'})
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.form_enctype = 'multipart/form-data'
        self.helper.add_input(Submit('submit', 'Enregistrer',
                                     css_class='bg-orange-500 text-white px-4 py-2 rounded hover:bg-orange-600 w-full'))

    def clean_social_links(self):
        social_links = self.cleaned_data.get('social_links')
        if social_links:
            try:
                json.loads(social_links)
            except json.JSONDecodeError:
                raise ValidationError("Format JSON invalide.")
        return social_links

    def clean_cv_file(self):
        cv_file = self.cleaned_data.get('cv_file')
        if cv_file and cv_file.size > 5 * 1024 * 1024:
            raise ValidationError("Le fichier CV ne doit pas dépasser 5 Mo.")
        return cv_file

    def clean_profile_picture(self):
        profile_picture = self.cleaned_data.get('profile_picture')
        if profile_picture and profile_picture.size > 2 * 1024 * 1024:
            raise ValidationError("La photo ne doit pas dépasser 2 Mo.")
        return profile_picture

    def save(self, commit=True):
        instance = super().save(commit=False)
        social_links = self.cleaned_data.get('social_links')
        instance.set_social_links(json.loads(social_links) if social_links else {})
        if commit:
            instance.save()
            self.save_m2m()
        return instance


class TestimonialForm(forms.ModelForm):
    class Meta:
        model = Testimonial
        fields = ['content']
        widgets = {
            'content': forms.Textarea(attrs={'class': 'form-input w-full p-2 border rounded', 'rows': 4})
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.add_input(Submit('submit', 'Soumettre',
                                     css_class='bg-orange-500 text-white px-4 py-2 rounded hover:bg-orange-600 w-full'))


class RecruiterProfileForm(forms.ModelForm):
    sectors = forms.ModelMultipleChoiceField(
        queryset=Category.objects.all(),
        widget=forms.CheckboxSelectMultiple(),
        required=False
    )

    class Meta:
        model = RecruiterProfile
        fields = [
            'company_name', 'company_description', 'company_website', 'company_address',
            'recruiter_name', 'recruiter_position', 'recruiter_email', 'recruiter_phone',
            'linkedin_profile', 'company_size', 'recruitment_areas', 'welcome_message', 'sectors'
        ]
        widgets = {
            'company_description': forms.Textarea(attrs={'class': 'form-input w-full p-2 border rounded', 'rows': 4})
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.form_enctype = 'multipart/form-data'
        self.helper.add_input(Submit('submit', 'Enregistrer',
                                     css_class='bg-orange-500 text-white px-4 py-2 rounded hover:bg-orange-600 w-full'))


class JobOfferForm(forms.ModelForm):
    class Meta:
        model = JobOffer
        fields = ['title', 'description', 'category', 'location', 'salary', 'experience_required']
        widgets = {
            'description': forms.Textarea(attrs={'class': 'form-input w-full p-2 border rounded', 'rows': 6})
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.add_input(Submit('submit', 'Enregistrer',
                                     css_class='bg-orange-500 text-white px-4 py-2 rounded hover:bg-orange-600 w-full'))
