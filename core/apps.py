from django.apps import AppConfig


class CoreConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'core'
    verbose_name = 'Sports Core'

    def ready(self):
        """Import signals or other startup code"""
        pass
