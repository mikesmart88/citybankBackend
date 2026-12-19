from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed

from .models import AuthToken


class CustomTokenAuthentication(BaseAuthentication):

    def authenticate(self, request):

        auth = request.headers.get("Authorization")

        if not auth:
            return None

        if not auth.startswith("Token "):
            return None

        token = auth.split(" ")[1]

        try:
            auth_token = AuthToken.objects.get(token=token)
        except AuthToken.DoesNotExist:
            raise AuthenticationFailed("Invalid token")

        if auth_token.expired:
            auth_token.delete()
            raise AuthenticationFailed("Token expired")

        return (auth_token.user, auth_token)