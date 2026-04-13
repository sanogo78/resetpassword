from django.apps import AppConfig


class ResetwordConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'resetword'

    def ready(self):
        import resetword.signals  # noqa: F401
