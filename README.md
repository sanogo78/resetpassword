# resetpassword

Application Django de gestion de comptes avec :

- inscription utilisateur
- activation de compte par email
- connexion par email ou surnom
- deconnexion securisee
- reinitialisation de mot de passe par email

## Demarrage local

1. Creez un fichier `.env` a partir de `exemple.env`
2. Installez les dependances : `pip install -r requirements.txt`
3. Lancez les migrations : `python manage.py migrate`
4. Demarrez le serveur : `python manage.py runserver`

## Configuration email Gmail

Si vous utilisez Gmail pour envoyer les emails de reinitialisation, mettez dans `.env` :

```env
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
DEFAULT_FROM_EMAIL=votre-adresse@gmail.com
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_HOST_USER=votre-adresse@gmail.com
EMAIL_HOST_PASSWORD=votre-mot-de-passe-application-gmail
EMAIL_USE_TLS=True
EMAIL_USE_SSL=False
```

Important : `EMAIL_HOST_PASSWORD` doit etre un mot de passe d'application Gmail, pas votre mot de passe normal.

## Activation de compte

Lors de l'inscription :

- le compte est cree avec `is_active=False`
- un email d'activation est envoye a l'adresse Gmail renseignee
- l'utilisateur doit cliquer sur le lien d'activation avant de pouvoir se connecter
