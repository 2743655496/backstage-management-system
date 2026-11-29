from django.apps import AppConfig


class UserPermissionConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'user_management'

    def ready(self):
        import user_management.signals.permission_handlers
