from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework.response import Response
from django.contrib.auth import authenticate
from django.contrib.auth import get_user_model
from rest_framework_simplejwt.tokens import RefreshToken
from .serializers import RegisterSerializer, LoginSerializer, VerifySerializer
from .services import generate_otp, verify_otp


User = get_user_model()


class RegisterAPIView(APIView):

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        generate_otp(user.email)
        return Response({"message": "Пользователь создан. Проверьте email!"})


class VerifyCodeAPIView(APIView):

    def post(self, request):
        serializer = VerifySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"]
        code = serializer.validated_data["code"]
        ok, msg = verify_otp(email, code)

        if not ok:
            return Response({"error": msg}, status=400)

        user = User.objects.get(email=email)
        user.is_email_verified = True
        user.save()

        return Response({"ok": True, "message": msg})


class LoginAPIView(APIView):

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"]
        password = serializer.validated_data["password"]

        user = authenticate(email=email, password=password)
        if not user:
            return Response({"error": "Неверные данные"}, status=400)

        if not user.is_email_verified:
            generate_otp(email)
            return Response({"message": "Email ещё не подтверждён. Проверьте почту."})

        refresh = RefreshToken.for_user(user)
        return Response({
            "access": str(refresh.access_token),
            "refresh": str(refresh)
        })


class LogoutAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            refresh_token = request.data["refresh"]
            token = RefreshToken(refresh_token)
            token.blacklist()
            return Response({"message": "Вы вышли из аккаунта"})
        except Exception:
            return Response({"error": "Некорректный или отсутствующий токен"}, status=400)
