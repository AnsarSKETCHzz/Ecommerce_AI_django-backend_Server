from rest_framework import generics, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView
from django.utils import timezone
from .models import User, Address
from .serializers import (
    UserSerializer, UserRegistrationSerializer, UserLoginSerializer,
    UserProfileUpdateSerializer, ChangePasswordSerializer, AddressSerializer
)
from apps.common.responses import success_response, error_response
from apps.common.permissions import IsAdminUser


class RegisterView(generics.CreateAPIView):
    """User registration view."""
    queryset = User.objects.all()
    serializer_class = UserRegistrationSerializer
    permission_classes = [permissions.AllowAny]
    
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        
        # Generate tokens
        refresh = RefreshToken.for_user(user)
        
        return success_response(
            data={
                'user': user.to_public_profile(),
                'token': str(refresh.access_token),
                'refresh': str(refresh)
            },
            message='User registered successfully',
            status_code=status.HTTP_201_CREATED
        )


class LoginView(TokenObtainPairView):
    """User login view using SimpleJWT."""
    permission_classes = [permissions.AllowAny]
    
    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        
        try:
            serializer.is_valid(raise_exception=True)
        except Exception as e:
            return error_response(
                message='Invalid email or password',
                status_code=status.HTTP_401_UNAUTHORIZED
            )
        
        # Update last login
        user = User.objects.get(email=request.data['email'])
        user.last_login = timezone.now()
        user.save(update_fields=['last_login'])
        
        return success_response(
            data={
                'user': user.to_public_profile(),
                'token': serializer.validated_data['access'],
                'refresh': serializer.validated_data['refresh']
            },
            message='Login successful'
        )


class ProfileView(generics.RetrieveUpdateAPIView):
    """Get and update user profile."""
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_object(self):
        return self.request.user
    
    def retrieve(self, request, *args, **kwargs):
        serializer = self.get_serializer(self.get_object())
        return success_response(
            data={'user': serializer.data},
            message='Profile retrieved successfully'
        )
    
    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = UserProfileUpdateSerializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        
        # Return full user data
        user_serializer = UserSerializer(instance)
        return success_response(
            data={'user': user_serializer.data},
            message='Profile updated successfully'
        )


class ChangePasswordView(generics.UpdateAPIView):
    """Change user password."""
    serializer_class = ChangePasswordSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_object(self):
        return self.request.user
    
    def update(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        
        user = self.get_object()
        user.set_password(serializer.validated_data['new_password'])
        user.save()
        
        return success_response(message='Password changed successfully')


class AddressListCreateView(generics.ListCreateAPIView):
    """List and create addresses."""
    serializer_class = AddressSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Address.objects.filter(user=self.request.user)
    
    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        return success_response(
            data={'addresses': serializer.data},
            message='Addresses retrieved successfully'
        )
    
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(user=self.request.user)
        
        # Return all addresses
        addresses = Address.objects.filter(user=self.request.user)
        address_serializer = AddressSerializer(addresses, many=True)
        
        return success_response(
            data={'addresses': address_serializer.data},
            message='Address added successfully',
            status_code=status.HTTP_201_CREATED
        )


class AddressDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update or delete an address."""
    serializer_class = AddressSerializer
    permission_classes = [permissions.IsAuthenticated]
    lookup_field = 'pk'
    lookup_url_kwarg = 'address_id'
    
    def get_queryset(self):
        return Address.objects.filter(user=self.request.user)
    
    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        
        # Return all addresses
        addresses = Address.objects.filter(user=self.request.user)
        address_serializer = AddressSerializer(addresses, many=True)
        
        return success_response(
            data={'addresses': address_serializer.data},
            message='Address updated successfully'
        )
    
    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        self.perform_destroy(instance)
        
        # Return remaining addresses
        addresses = Address.objects.filter(user=self.request.user)
        address_serializer = AddressSerializer(addresses, many=True)
        
        return success_response(
            data={'addresses': address_serializer.data},
            message='Address deleted successfully'
        )


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def logout_view(request):
    """Logout view - client should discard tokens."""
    return success_response(message='Logged out successfully')
