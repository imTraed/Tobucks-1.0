from django.contrib.auth.backends import ModelBackend
from django.contrib.auth import get_user_model
from werkzeug.security import check_password_hash
class LegacyPasswordBackend(ModelBackend):
    def authenticate(self, request, username=None, password=None, **kwargs):
        if username is None or password is None: return None
        User = get_user_model()
        try: user = User.objects.get(username=username)
        except User.DoesNotExist:
            User().set_password(password)
            return None
        if user.password.startswith(('scrypt:', 'pbkdf2:')):
            try: valid = check_password_hash(user.password, password)
            except (ValueError, TypeError): valid = False
            if valid and self.user_can_authenticate(user):
                user.set_password(password)
                user.save(update_fields=['password'])
                return user
            return None
        return super().authenticate(request, username, password, **kwargs)
