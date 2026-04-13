from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm


User = get_user_model()


class SignUpForm(UserCreationForm):
    first_name = forms.CharField(
        label='Nom',
        max_length=150,
        widget=forms.TextInput(attrs={'placeholder': 'Entrez votre nom'}),
    )
    last_name = forms.CharField(
        label='Prenom',
        max_length=150,
        widget=forms.TextInput(attrs={'placeholder': 'Entrez votre prenom'}),
    )
    username = forms.CharField(
        label='Surnom',
        max_length=150,
        widget=forms.TextInput(attrs={'placeholder': 'Choisissez un surnom'}),
    )
    email = forms.EmailField(
        label='Email',
        widget=forms.EmailInput(attrs={'placeholder': 'Entrez votre email'}),
    )
    password1 = forms.CharField(
        label='Mot de passe',
        strip=False,
        widget=forms.PasswordInput(attrs={'placeholder': 'Entrez votre mot de passe'}),
    )
    password2 = forms.CharField(
        label='Confirmation du mot de passe',
        strip=False,
        widget=forms.PasswordInput(attrs={'placeholder': 'Confirmez votre mot de passe'}),
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('first_name', 'last_name', 'username', 'email')

    def clean_email(self):
        email = self.cleaned_data['email'].lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('Cette adresse email est deja utilisee.')
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email'].lower()
        user.first_name = self.cleaned_data['first_name'].strip()
        user.last_name = self.cleaned_data['last_name'].strip()
        user.is_active = False
        if commit:
            user.save()
        return user


class EmailAuthenticationForm(forms.Form):
    identifier = forms.CharField(
        label='Email ou surnom',
        max_length=254,
        widget=forms.TextInput(
            attrs={'placeholder': 'Entrez votre email ou votre surnom'}
        ),
    )
    password = forms.CharField(
        label='Mot de passe',
        strip=False,
        widget=forms.PasswordInput(attrs={'placeholder': 'Entrez votre mot de passe'}),
    )

    def clean(self):
        cleaned_data = super().clean()
        identifier = cleaned_data.get('identifier', '').strip()
        password = cleaned_data.get('password')

        if not identifier or not password:
            return cleaned_data

        user = self.get_user_from_identifier(identifier)
        if user is None or not user.check_password(password):
            raise forms.ValidationError('Identifiants invalides.')
        if not user.is_active:
            raise forms.ValidationError(
                "Votre compte n'est pas encore active. Consultez votre email Gmail."
            )

        cleaned_data['identifier'] = identifier
        return cleaned_data

    @staticmethod
    def get_user_from_identifier(identifier):
        identifier = identifier.strip()
        if not identifier:
            return None
        return User.objects.filter(email__iexact=identifier).first() or User.objects.filter(
            username__iexact=identifier
        ).first()
