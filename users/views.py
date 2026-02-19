from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.contrib.auth import authenticate
from django.db.models import Q
from rest_framework_simplejwt.tokens import RefreshToken
from .models import User, UserProfile
from .serializers import (
    UserSerializer, UserCreateSerializer, UserUpdateSerializer,
    UserProfileSerializer, ChangePasswordSerializer,
    UserSummarySerializer, UserLoginSerializer,
    UserListSerializer, UserListUpdateSerializer
)


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all().select_related('userprofile')
    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_class(self):
        if self.action == 'create':
            return UserCreateSerializer
        elif self.action in ['update', 'partial_update']:
            return UserUpdateSerializer
        elif self.action == 'list':
            return UserListSerializer  # 改为使用新的列表序列化器
        elif self.action == 'quick_update':
            return UserListUpdateSerializer
        return UserSerializer

    def get_permissions(self):
        if self.action in ['create', 'register', 'login']:
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated()]

    def get_queryset(self):
        """
        根据用户角色过滤数据
        - 超级用户：查看所有用户
        - 老板：查看所有用户
        - 管理员：查看员工和查看员
        - 员工/查看员：只能查看自己的信息
        """
        user = self.request.user

        if user.is_superuser or user.role == 'owner':
            return User.objects.all().select_related('userprofile').order_by('-date_joined')
        elif user.role == 'manager':
            return User.objects.filter(
                Q(role='staff') | Q(role='viewer') | Q(id=user.id)
            ).select_related('userprofile').order_by('-date_joined')
        else:
            # 员工和查看员只能查看自己的信息
            return User.objects.filter(id=user.id).select_related('userprofile')

    def list(self, request, *args, **kwargs):
        """
        用户列表（带分页和搜索）
        """
        # 检查权限
        if not self._has_user_list_permission(request.user):
            return Response(
                {"detail": "您没有查看用户列表的权限"},
                status=status.HTTP_403_FORBIDDEN
            )

        # 获取查询参数
        search = request.GET.get('search', '')
        role = request.GET.get('role', '')
        is_active = request.GET.get('is_active', '')
        page = int(request.GET.get('page', 1))
        page_size = int(request.GET.get('page_size', 10))

        # 获取基础查询集
        queryset = self.get_queryset()

        # 搜索过滤
        if search:
            queryset = queryset.filter(
                Q(username__icontains=search)
            )

        # 角色过滤
        if role:
            queryset = queryset.filter(role=role)

        # 状态过滤
        if is_active != '':
            queryset = queryset.filter(is_active=is_active.lower() == 'true')

        # 手动分页实现
        total_count = queryset.count()
        total_pages = (total_count + page_size - 1) // page_size

        start_index = (page - 1) * page_size
        end_index = start_index + page_size

        paginated_users = queryset[start_index:end_index]

        serializer = self.get_serializer(paginated_users, many=True)

        return Response({
            'users': serializer.data,
            'pagination': {
                'current_page': page,
                'page_size': page_size,
                'total_count': total_count,
                'total_pages': total_pages,
                'has_previous': page > 1,
                'has_next': page < total_pages,
            }
        })

    def create(self, request, *args, **kwargs):
        """创建用户（需要权限控制）"""
        # 检查权限
        if not self._has_user_creation_permission(request.user):
            return Response(
                {"detail": "您没有创建用户的权限"},
                status=status.HTTP_403_FORBIDDEN
            )

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        return Response(
            UserSerializer(user).data,
            status=status.HTTP_201_CREATED
        )

    def update(self, request, *args, **kwargs):
        """更新用户（需要权限控制）"""
        instance = self.get_object()

        # 检查权限：用户只能更新自己的信息，或者有权限的用户可以更新其他人
        if not self._has_user_update_permission(request.user, instance):
            return Response(
                {"detail": "您没有更新该用户的权限"},
                status=status.HTTP_403_FORBIDDEN
            )

        return super().update(request, *args, **kwargs)

    def destroy(self, request, *args, **kwargs):
        """删除用户（需要权限控制）"""
        instance = self.get_object()

        # 检查权限
        if not self._has_user_deletion_permission(request.user, instance):
            return Response(
                {"detail": "您没有删除该用户的权限"},
                status=status.HTTP_403_FORBIDDEN
            )

        # 防止用户删除自己
        if instance == request.user:
            return Response(
                {"detail": "不能删除自己的账户"},
                status=status.HTTP_400_BAD_REQUEST
            )

        return super().destroy(request, *args, **kwargs)

    def _has_user_list_permission(self, user):
        """检查用户列表查看权限"""
        return user.is_superuser or user.role in ['owner', 'manager']

    def _has_user_creation_permission(self, user):
        """检查用户创建权限"""
        return user.is_superuser or user.role in ['owner', 'manager']

    def _has_user_update_permission(self, user, target_user):
        """检查用户更新权限"""
        if user.is_superuser or user.role == 'owner':
            return True
        elif user.role == 'manager':
            # 管理员只能更新员工和查看员，以及自己
            return target_user.role in ['staff', 'viewer'] or target_user == user
        else:
            # 员工和查看员只能更新自己的信息
            return target_user == user

    def _has_user_deletion_permission(self, user, target_user):
        """检查用户删除权限"""
        if user.is_superuser or user.role == 'owner':
            return True
        elif user.role == 'manager':
            # 管理员只能删除员工和查看员
            return target_user.role in ['staff', 'viewer']
        return False

    @action(detail=False, methods=['post'], permission_classes=[permissions.AllowAny])
    def register(self, request):
        """用户注册（公开接口）"""
        serializer = UserCreateSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            refresh = RefreshToken.for_user(user)
            return Response({
                'user': UserSerializer(user).data,
                'refresh': str(refresh),
                'access': str(refresh.access_token),
                'message': '用户注册成功'
            }, status=status.HTTP_201_CREATED)
        return Response({
            'errors': serializer.errors,
            'message': '注册失败，请检查输入'
        }, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['post'], permission_classes=[permissions.AllowAny])
    def login(self, request):
        """用户登录（公开接口）"""
        serializer = UserLoginSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        username = serializer.validated_data['username']
        password = serializer.validated_data['password']

        user = authenticate(username=username, password=password)
        if user is not None and user.is_active:
            refresh = RefreshToken.for_user(user)
            return Response({
                'user': UserSerializer(user).data,
                'refresh': str(refresh),
                'access': str(refresh.access_token),
                'message': '登录成功'
            })
        else:
            return Response({
                'message': '用户名或密码错误'
            }, status=status.HTTP_401_UNAUTHORIZED)

    @action(detail=False, methods=['get'])
    def me(self, request):
        """获取当前用户信息"""
        serializer = UserSerializer(request.user)
        return Response(serializer.data)

    @action(detail=False, methods=['put', 'patch'])
    def update_me(self, request):
        """更新当前用户信息"""
        serializer = UserUpdateSerializer(
            request.user,
            data=request.data,
            partial=True
        )
        if serializer.is_valid():
            serializer.save()
            return Response({
                'user': UserSerializer(request.user).data,
                'message': '个人信息更新成功'
            })
        return Response({
            'errors': serializer.errors,
            'message': '更新失败，请检查输入'
        }, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['post'])
    def change_password(self, request):
        """修改当前用户密码"""
        serializer = ChangePasswordSerializer(data=request.data)
        if serializer.is_valid():
            # 验证旧密码
            if not request.user.check_password(serializer.validated_data['old_password']):
                return Response({
                    'old_password': ['旧密码错误']
                }, status=status.HTTP_400_BAD_REQUEST)

            # 设置新密码
            request.user.set_password(serializer.validated_data['new_password'])
            request.user.save()

            return Response({
                'message': '密码修改成功'
            })
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['post'])
    def activate(self, request, pk=None):
        """激活/禁用用户"""
        user = self.get_object()

        if not self._has_user_update_permission(request.user, user):
            return Response(
                {"detail": "您没有操作该用户的权限"},
                status=status.HTTP_403_FORBIDDEN
            )

        user.is_active = not user.is_active
        user.save()

        action = "激活" if user.is_active else "禁用"
        return Response({
            'message': f'用户 {user.username} 已{action}',
            'is_active': user.is_active
        })

    @action(detail=False, methods=['get'])
    def stats(self, request):
        """用户统计信息"""
        if not (request.user.is_superuser or request.user.role in ['owner', 'manager']):
            return Response(
                {"detail": "您没有查看统计信息的权限"},
                status=status.HTTP_403_FORBIDDEN
            )

        total_users = User.objects.count()
        active_users = User.objects.filter(is_active=True).count()
        role_stats = User.objects.values('role').annotate(count=models.Count('id'))

        return Response({
            'total_users': total_users,
            'active_users': active_users,
            'role_distribution': list(role_stats)
        })

    @action(detail=True, methods=['put', 'patch'])
    def quick_update(self, request, pk=None):
        """
        快速更新用户信息（用于列表页面的快速编辑）
        """
        user = self.get_object()

        if not self._has_user_update_permission(request.user, user):
            return Response(
                {"detail": "您没有更新该用户的权限"},
                status=status.HTTP_403_FORBIDDEN
            )

        serializer = self.get_serializer(user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({
                'message': '用户信息更新成功',
                'user': UserListSerializer(user).data
            })
        return Response({
            'errors': serializer.errors,
            'message': '更新失败，请检查输入'
        }, status=status.HTTP_400_BAD_REQUEST)


class UserProfileViewSet(viewsets.ModelViewSet):
    queryset = UserProfile.objects.all()
    serializer_class = UserProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """用户只能访问自己的资料"""
        return UserProfile.objects.filter(user=self.request.user)

    @action(detail=False, methods=['get', 'put', 'patch'])
    def my_profile(self, request):
        """获取或更新当前用户资料"""
        profile, created = UserProfile.objects.get_or_create(user=request.user)

        if request.method == 'GET':
            serializer = self.get_serializer(profile)
            return Response(serializer.data)

        elif request.method in ['PUT', 'PATCH']:
            serializer = self.get_serializer(
                profile,
                data=request.data,
                partial=request.method == 'PATCH'
            )
            if serializer.is_valid():
                serializer.save()
                return Response({
                    'profile': serializer.data,
                    'message': '用户资料更新成功'
                })
            return Response({
                'errors': serializer.errors,
                'message': '更新失败，请检查输入'
            }, status=status.HTTP_400_BAD_REQUEST)