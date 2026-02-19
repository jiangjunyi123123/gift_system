from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password
from .models import User, UserProfile


class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = ['id', 'department', 'position', 'avatar']
        read_only_fields = ['id']


class UserSerializer(serializers.ModelSerializer):
    profile = UserProfileSerializer(read_only=True)
    full_name = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name', 'full_name',
            'role', 'phone', 'is_active', 'is_staff', 'is_superuser',
            'date_joined', 'last_login', 'created_at', 'profile'
        ]
        read_only_fields = [
            'id', 'is_staff', 'is_superuser', 'date_joined',
            'last_login', 'created_at'
        ]

    def get_full_name(self, obj):
        return f"{obj.first_name} {obj.last_name}".strip()


class UserListSerializer(serializers.ModelSerializer):
    """用户列表序列化器 - 专门用于列表和分页显示"""
    role_display = serializers.CharField(source='get_role_display', read_only=True)
    department = serializers.CharField(source='profile.department', read_only=True)
    position = serializers.CharField(source='profile.position', read_only=True)

    class Meta:
        model = User
        fields = [
            'id', 'username', 'role', 'role_display',
            'is_active', 'date_joined', 'last_login',
            'department', 'position'
        ]
        read_only_fields = fields


class UserCreateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        write_only=True,
        required=True,
        validators=[validate_password],
        style={'input_type': 'password'}
    )
    password_confirm = serializers.CharField(
        write_only=True,
        required=True,
        style={'input_type': 'password'}
    )

    # 用户资料字段
    department = serializers.CharField(write_only=True, required=False, allow_blank=True)
    position = serializers.CharField(write_only=True, required=False, allow_blank=True)

    class Meta:
        model = User
        fields = [
            'username', 'email', 'password', 'password_confirm',
            'first_name', 'last_name', 'role', 'phone',
            'department', 'position'  # 用户资料字段
        ]
        extra_kwargs = {
            'email': {'required': True},
            'first_name': {'required': True},
            'last_name': {'required': True},
        }

    def validate(self, attrs):
        # 验证密码匹配
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError({"password": "密码不匹配"})

        # 验证邮箱唯一性
        if User.objects.filter(email=attrs.get('email')).exists():
            raise serializers.ValidationError({"email": "该邮箱已被注册"})

        # 验证用户名唯一性
        if User.objects.filter(username=attrs.get('username')).exists():
            raise serializers.ValidationError({"username": "该用户名已被使用"})

        return attrs

    def create(self, validated_data):
        # 提取用户资料数据
        department = validated_data.pop('department', '')
        position = validated_data.pop('position', '')
        validated_data.pop('password_confirm')

        # 创建用户
        user = User.objects.create_user(**validated_data)

        # 创建用户资料
        UserProfile.objects.create(
            user=user,
            department=department,
            position=position
        )

        return user


class UserUpdateSerializer(serializers.ModelSerializer):
    profile = UserProfileSerializer(required=False)

    class Meta:
        model = User
        fields = [
            'email', 'first_name', 'last_name', 'role',
            'phone', 'is_active', 'profile'
        ]

    def update(self, instance, validated_data):
        profile_data = validated_data.pop('profile', None)

        # 更新用户信息
        instance = super().update(instance, validated_data)

        # 更新用户资料
        if profile_data:
            profile, created = UserProfile.objects.get_or_create(user=instance)
            for attr, value in profile_data.items():
                setattr(profile, attr, value)
            profile.save()

        return instance


class UserListUpdateSerializer(serializers.ModelSerializer):
    """用户列表更新序列化器 - 用于列表页面的快速编辑"""

    class Meta:
        model = User
        fields = ['username', 'role', 'is_active']


class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(required=True, write_only=True)
    new_password = serializers.CharField(
        required=True,
        write_only=True,
        validators=[validate_password]
    )
    new_password_confirm = serializers.CharField(required=True, write_only=True)

    def validate(self, attrs):
        if attrs['new_password'] != attrs['new_password_confirm']:
            raise serializers.ValidationError({"new_password": "新密码不匹配"})
        return attrs


class UserLoginSerializer(serializers.Serializer):
    username = serializers.CharField(required=True)
    password = serializers.CharField(required=True, write_only=True)


class UserSummarySerializer(serializers.ModelSerializer):
    """简化的用户序列化器，用于列表显示"""
    full_name = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'full_name',
            'role', 'phone', 'is_active', 'created_at'
        ]

    def get_full_name(self, obj):
        return f"{obj.first_name} {obj.last_name}".strip()