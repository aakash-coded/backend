from django.conf import settings
from django.contrib.auth.tokens import PasswordResetTokenGenerator
from django.core.mail import send_mail
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from rest_framework import status, views
from rest_framework.response import Response
from .models import Address
from .serializers import AddressSerializer, UserSerializer, CustomTokenObtainPairSerializer
from rest_framework.permissions import AllowAny, IsAuthenticated

class RegisterView(views.APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = UserSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            return Response({'message': 'User registered successfully'}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class CustomTokenObtainPairView(views.APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = CustomTokenObtainPairSerializer(data=request.data)
        if serializer.is_valid():
            return Response(serializer.validated_data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class ForgotPasswordView(views.APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        email = request.data.get('email')
        if not email:
            return Response({'detail': 'Email is required.'}, status=status.HTTP_400_BAD_REQUEST)

        user = None
        try:
            from .models import User
            user = User.objects.get(email=email)
        except Exception:
            pass

        if user:
            uidb64 = urlsafe_base64_encode(force_bytes(user.pk))
            token = PasswordResetTokenGenerator().make_token(user)
            reset_url = f"{settings.FRONTEND_URL}/reset-password?uid={uidb64}&token={token}&email={email}"

            send_mail(
                subject='Password Reset Request',
                message=f'Use the link below to reset your password:\n\n{reset_url}',
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[email],
                fail_silently=True,
            )

            response_data = {'message': 'If that email address exists, reset instructions have been sent.'}
            if settings.DEBUG:
                response_data['reset_url'] = reset_url
            return Response(response_data, status=status.HTTP_200_OK)

        return Response({'message': 'If that email address exists, reset instructions have been sent.'}, status=status.HTTP_200_OK)

class ResetPasswordView(views.APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        email = request.data.get('email')
        uid = request.data.get('uid')
        token = request.data.get('token')
        password = request.data.get('password')

        if not email or not uid or not token or not password:
            return Response({'detail': 'Email, uid, token and password are required.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            uid = force_str(urlsafe_base64_decode(uid))
            from .models import User
            user = User.objects.get(pk=uid, email=email)
        except Exception:
            return Response({'detail': 'Invalid reset link.'}, status=status.HTTP_400_BAD_REQUEST)

        if not PasswordResetTokenGenerator().check_token(user, token):
            return Response({'detail': 'Invalid or expired reset token.'}, status=status.HTTP_400_BAD_REQUEST)

        user.set_password(password)
        user.save()

        return Response({'message': 'Password has been reset successfully.'}, status=status.HTTP_200_OK)

class UserProfileView(views.APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        serializer = UserSerializer(request.user)
        # Include is_staff in frontend user profile info
        data = serializer.data
        data['is_staff'] = request.user.is_staff
        return Response(data)


class AddressListCreateView(views.APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        addresses = request.user.addresses.all()
        serializer = AddressSerializer(addresses, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = AddressSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        is_default = serializer.validated_data.get('is_default')
        if is_default or not request.user.addresses.exists():
            request.user.addresses.update(is_default=False)
            serializer.save(user=request.user, is_default=True)
        else:
            serializer.save(user=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class AddressDetailView(views.APIView):
    permission_classes = [IsAuthenticated]

    def get_object(self, request, pk):
        try:
            return request.user.addresses.get(pk=pk)
        except Address.DoesNotExist:
            return None

    def put(self, request, pk):
        address = self.get_object(request, pk)
        if not address:
            return Response({'detail': 'Address not found.'}, status=status.HTTP_404_NOT_FOUND)

        serializer = AddressSerializer(address, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        is_default = serializer.validated_data.get('is_default')
        if is_default:
            request.user.addresses.exclude(pk=address.pk).update(is_default=False)
        serializer.save()
        return Response(serializer.data)

    def delete(self, request, pk):
        address = self.get_object(request, pk)
        if not address:
            return Response({'detail': 'Address not found.'}, status=status.HTTP_404_NOT_FOUND)

        was_default = address.is_default
        address.delete()
        if was_default:
            next_address = request.user.addresses.order_by('-updated_at').first()
            if next_address:
                next_address.is_default = True
                next_address.save(update_fields=['is_default', 'updated_at'])
        return Response(status=status.HTTP_204_NO_CONTENT)
