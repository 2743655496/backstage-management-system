import logging
import uuid
import jwt
import json
import random
import re
from user_management.models import User, UserRole, RolePermission, Permission, Menu
from user_management.serializers.auth_serializers import UserLoginSerializer
from user_management.utils.jwt_utils import JWTUtils
from django.utils import timezone
from rest_framework.views import APIView
from rest_framework import status
from django.conf import settings
from utils.redis_client import RedisClient
from utils.serializer_errors import extract_error_message
from utils.response import ApiResponse
from rest_framework.response import Response

# 获取审计日志 logger
audit_logger = logging.getLogger('audit')


class SliderVerifyView(APIView):
    def post(self, request):
        trail = request.data.get('trail', [])
        if not trail or not isinstance(trail, list):
            return ApiResponse.error("轨迹数据无效", 400)

        if not self._is_human_like(trail):
            return ApiResponse.error("滑动行为异常", 403)

        # 验证通过，生成一次性 token
        token = str(uuid.uuid4())
        RedisClient.set(f"slider_token:{token}", "1", ex=300)  # 5分钟有效

        return Response({'success': True, 'token': token}, status=200)

    def _is_human_like(self, trail):
        if len(trail) < 6:
            return False

        duration = trail[-1]['time'] - trail[0]['time']
        jitter_count = sum(
            1 for i in range(1, len(trail))
            if abs(trail[i]['x'] - trail[i - 1]['x']) > 2
        )
        jitter_ratio = jitter_count / len(trail)

        return duration >= 250 or jitter_ratio >= 0.3


class LoginView(APIView):
    def post(self, request):
        slider_token = request.data.get('slider_token')
        if not slider_token or not RedisClient.get(f"slider_token:{slider_token}"):
            return ApiResponse.error("滑块验证未通过", 403)

        # 验证通过后删除 token，防止复用
        RedisClient.delete(f"slider_token:{slider_token}")

        ip = self.get_client_ip(request)
        serializer = UserLoginSerializer(data=request.data, context={'ip': ip})
        remember = request.data.get('remember')
        if serializer.is_valid():
            user = serializer.validated_data['user']

            # 更新最后登录信息
            user.last_login_time = timezone.now()
            user.last_login_ip = self.get_client_ip(request)
            user.save(update_fields=['last_login_time', 'last_login_ip'])

            # 统一计算 refresh_token 的过期秒数（必须与 Cookie 保持一致）
            refresh_expiry_seconds = 7 * 24 * 3600 if remember else 24 * 3600
            # 生成 token
            access_token = JWTUtils.create_access_token(user, 1)
            if remember:
                refresh_token = JWTUtils.create_refresh_token(user, 7)
            else:
                refresh_token = JWTUtils.create_refresh_token(user, 1)

            # ================= 新增：单设备登录控制 =================
            # 将最新的 refresh_token 存入 Redis。如果用户在新设备登录，这里会直接覆盖旧值
            RedisClient.set(
                f"user:active_session:{user.id}",
                refresh_token,
                ex=refresh_expiry_seconds
            )
            # ========================================================
            # 审计日志 - 登录成功
            audit_logger.info({
                "event": "login_success",
                "username": user.username,
                "ip": user.last_login_ip,
                "ua": request.META.get('HTTP_USER_AGENT'),
                "time": timezone.now().strftime("%Y-%m-%d %H:%M:%S")
            })

            # 构造响应
            response = Response({
                'user': {
                    'id': user.id,
                    'username': user.username,
                    'avatar': user.avatar,
                    'email': user.email,
                }
            })
            # 设置 HttpOnly Cookie
            response.set_cookie(
                key='access_token',
                value=access_token,
                httponly=True,
                secure=not settings.DEBUG,  # 生产环境启用 HTTPS
                # samesite='Lax',
                samesite='Strict',
                # samesite='None',
                max_age=3600  # 1小时有效期
                # max_age = 10
            )
            response.set_cookie(
                key='refresh_token',
                value=refresh_token,
                httponly=True,
                secure=not settings.DEBUG,
                # samesite='Lax',
                samesite='Strict',
                # samesite='None',
                # max_age=10
                max_age=7 * 24 * 3600 if remember else 24 * 3600
            )

            return response
        # 审计日志 - 登录失败
        audit_logger.info({
            "event": "login_failed",
            "username": request.data.get('username'),
            "ip": self.get_client_ip(request),
            "ua": request.META.get('HTTP_USER_AGENT'),
            "errors": serializer.errors,
            "time": timezone.now().strftime("%Y-%m-%d %H:%M:%S")
        })
        message = extract_error_message(serializer.errors)
        return ApiResponse.error(message, 400)


    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0].strip()
        else:
            ip = request.META.get('REMOTE_ADDR').strip()
        return ip


class AuthStatusView(APIView):
    def get(self, request):
        user = getattr(request, 'my_user', None)
        access_expires_in = getattr(request, 'access_token_expires_in', None)

        # 获取 refresh_token（HttpOnly Cookie）
        refresh_token = request.COOKIES.get('refresh_token')
        refresh_expires_in = None
        is_refresh_expiring_soon = False

        if refresh_token:
            try:
                payload = JWTUtils.verify_token(refresh_token)
                exp = payload.get('exp')
                if exp:
                    now = timezone.now().timestamp()
                    refresh_expires_in = int(exp - now)
                    is_refresh_expiring_soon = refresh_expires_in < 300  # 少于5分钟
            except jwt.ExpiredSignatureError:
                refresh_expires_in = 0
            except jwt.InvalidTokenError:
                refresh_expires_in = None

        if user:
            return Response({
                'is_authenticated': True,
                'user': {
                    'id': user.id,
                    'username': user.username,
                    'avatar': user.avatar,
                    'email': user.email,
                },
                'access_expires_in': access_expires_in,
                'refresh_expires_in': refresh_expires_in,
                'is_refresh_expiring_soon': is_refresh_expiring_soon,
                'ip': request.META.get('REMOTE_ADDR'),
                'device': request.META.get('HTTP_USER_AGENT'),
            })
        else:
            return Response({
                'is_authenticated': False,
                'error': '未登录或令牌无效'
            }, status=status.HTTP_401_UNAUTHORIZED)


class TokenRefreshView(APIView):
    def post(self, request):
        refresh_token = request.COOKIES.get('refresh_token')
        if not refresh_token:
            return ApiResponse.error('缺少 Refresh Token', 401)
        try:
            payload = JWTUtils.verify_token(refresh_token)
            user_id = payload['user_id']

            # ================= 新增：刷新时校验单设备状态 =================
            active_refresh_token = RedisClient.get(f"user:active_session:{user_id}")
            if active_refresh_token and active_refresh_token != refresh_token:
                return ApiResponse.error('账号已在其他地方登录，请重新登录', 401)
            # ==========================================================
            user = User.objects.get(id=user_id, is_deleted=0, status=1)
        except Exception:
            return ApiResponse.error('Refresh Token 无效或已过期', 401)

        new_access_token = JWTUtils.create_access_token(user, 1)
        response = Response({'code': 200, 'message': 'Token 已刷新'})
        response.set_cookie('access_token', new_access_token, httponly=True, secure=not settings.DEBUG,
                            samesite='Strict',
                            max_age=3600
                            )
        return response


class UserProfileView(APIView):
    def get(self, request):
        # 用户信息可以从 request.user 获取（通过认证中间件）
        user = request.my_user
        return Response({
            'id': user.id,
            'username': user.username,
            'avatar': user.avatar,
            'email': user.email,
        })


class LogoutView(APIView):
    def post(self, request):
        refresh_token = request.COOKIES.get('refresh_token')

        if refresh_token:
            try:
                payload = JWTUtils.verify_token(refresh_token)
                exp_timestamp = payload['exp']
                current_timestamp = int(timezone.now().timestamp())
                ttl = exp_timestamp - current_timestamp
                if ttl > 0:
                    RedisClient.add_to_blacklist(refresh_token, ttl)
            except jwt.ExpiredSignatureError:
                pass  # 已过期，无需拉黑
            except Exception:
                pass  # 非法 token，忽略处理

        # ================= 新增：清除活跃状态记录 =================
        user = getattr(request, 'my_user', None)
        if user:
            RedisClient.delete(f"user:active_session:{user.id}")
        # ========================================================

        response = Response({'message': '已退出登录'})

        # 清除 Cookie
        response.delete_cookie('access_token')
        response.delete_cookie('refresh_token')

        return response


class UserPermissionView(APIView):

    def get(self, request):
        user_id = request.my_user.id
        cache_key = f"user:permissions:tree:{user_id}"

        # 获取用户角色
        role_ids = UserRole.objects.filter(user_id=user_id).values_list('role_id', flat=True)

        # 获取角色权限
        permission_ids = RolePermission.objects.filter(role_id__in=role_ids).values_list('permission_id', flat=True)

        # 获取所有权限
        permissions = Permission.objects.filter(
            id__in=permission_ids,
            status=1,
            is_deleted=0
        )

        # -----------------------------
        # ① 菜单权限（type=1）
        # -----------------------------
        menu_ids = permissions.filter(type=1).values_list('menu_id', flat=True)
        menus = Menu.objects.filter(id__in=menu_ids, status=1, is_deleted=0).order_by('sort')
        menus_list = []

        def build_tree(menu_list, parent_id=0):
            tree = []
            for menu in menu_list:
                if menu.parent_id == parent_id:
                    item = {
                        'id': menu.id,
                        'name': menu.name,
                        'path': menu.path,
                        'component': menu.component,
                        'icon': menu.icon,
                        'children': build_tree(menu_list, menu.id)
                    }
                    tree.append(item)

                    if parent_id != 0:
                        menus_list.append({
                            'id': menu.id,
                            'name': menu.name,
                            'path': menu.path,
                            'component': menu.component,
                        })
            return tree

        menu_permissions = build_tree(list(menus))

        # -----------------------------
        # ② 接口权限（type=2）
        # ⭐ 按方法分组结构：GET/POST/PUT/DELETE
        # -----------------------------
        api_permissions = {
            "GET": [],
            "POST": [],
            "PUT": [],
            "DELETE": []
        }

        api_perms = permissions.filter(type=2).values("api_path", "api_method")

        for perm in api_perms:
            api_path = perm["api_path"]
            api_method = perm["api_method"].upper()

            if not api_path:
                continue

            # 只加入合法方法
            if api_method in api_permissions:
                api_permissions[api_method].append(api_path)

        # -----------------------------
        # ③ 所有权限 code（通用）
        # -----------------------------
        permission_codes = list(permissions.values_list("code", flat=True))

        # -----------------------------
        # 最终返回结构
        # -----------------------------
        result = {
            "menus_list": menus_list,
            "menu_permissions": menu_permissions,
            "api_permissions": api_permissions,   # ⭐ 现在是按方法分组的结构
            "permission_codes": permission_codes
        }

        RedisClient.set(cache_key, json.dumps(result), ex=1800)

        return Response(result)



class SendSmsCodeView(APIView):
    """发送短信验证码"""

    def post(self, request):
        phone = request.data.get('phone', '').strip()
        slider_token = request.data.get('slider_token', '').strip()

        # 1. 基础格式校验
        if not re.match(r'^1[3-9]\d{9}$', phone):
            return ApiResponse.error("请输入正确的手机号", 400)

        # 2. 校验滑块（防止恶意刷短信）
        if not slider_token or not RedisClient.get(f"slider_token:{slider_token}"):
            return ApiResponse.error("请先完成滑块验证", 403)

        # 滑块验证通过后，立刻销毁 token，防止复用
        # RedisClient.delete(f"slider_token:{slider_token}")

        # 3. 频控校验（60秒内只能发一次）
        limit_key = f"sms_limit:{phone}"
        if RedisClient.get(limit_key):
            return ApiResponse.error("发送过于频繁，请稍后再试", 429)

        # 4. 生成6位随机验证码
        sms_code = str(random.randint(100000, 999999))

        # 5. 存入 Redis（5分钟有效）并设置发送频控（60秒）
        RedisClient.set(f"sms_code:{phone}", sms_code, ex=300)
        RedisClient.set(limit_key, "1", ex=60)

        # 6. TODO: 对接真实的短信服务商（如阿里云、腾讯云）发送短信
        # send_sms(phone, sms_code)
        print(f"\n[模拟发送短信] 手机号: {phone}, 验证码: {sms_code}\n")

        return ApiResponse.success(message="验证码发送成功")


class PhoneLoginView(APIView):
    """手机号验证码登录（仅限已注册用户）"""

    def post(self, request):
        phone = request.data.get('phone', '').strip()
        code = request.data.get('code', '').strip()
        remember = request.data.get('remember', False)
        slider_token = request.data.get('slider_token', '').strip()

        # 1. 基础校验
        if not re.match(r'^1[3-9]\d{9}$', phone):
            return ApiResponse.error("手机号格式错误", 400)
        if not code:
            return ApiResponse.error("请输入验证码", 400)

        # 2. 校验滑块
        if slider_token:
            if not RedisClient.get(f"slider_token:{slider_token}"):
                return ApiResponse.error("滑块验证已失效", 403)
            RedisClient.delete(f"slider_token:{slider_token}")

        # 3. 校验短信验证码
        cached_code = RedisClient.get(f"sms_code:{phone}")
        if not cached_code:
            return ApiResponse.error("验证码已过期，请重新获取", 400)
        if cached_code != code:
            return ApiResponse.error("验证码错误", 400)

        # 验证成功，删除缓存中的验证码防止复用
        RedisClient.delete(f"sms_code:{phone}")

        # 4. 查询用户（移除自动注册逻辑，查不到直接报错）
        user = User.objects.filter(phone=phone, is_deleted=0).first()
        if not user:
            return ApiResponse.error("该手机号尚未注册，请先前往注册页面", 404)

        if user.status == 0:
            return ApiResponse.error("该账号已被禁用，请联系管理员", 403)

        # 5. 更新登录信息
        ip = self.get_client_ip(request)
        user.last_login_time = timezone.now()
        user.last_login_ip = ip
        user.save(update_fields=['last_login_time', 'last_login_ip'])

        # 6. 生成 Token
        refresh_expiry_seconds = 7 * 24 * 3600 if remember else 24 * 3600
        access_token = JWTUtils.create_access_token(user, 1)
        refresh_token = JWTUtils.create_refresh_token(user, 7 if remember else 1)

        # 7. 单设备登录控制（覆盖旧 Token）
        RedisClient.set(
            f"user:active_session:{user.id}",
            refresh_token,
            ex=refresh_expiry_seconds
        )

        # 8. 审计日志
        audit_logger.info({
            "event": "phone_login_success",
            "username": user.username,
            "phone": phone,
            "ip": ip,
            "ua": request.META.get('HTTP_USER_AGENT'),
            "time": timezone.now().strftime("%Y-%m-%d %H:%M:%S")
        })

        # 9. 构造响应并设置 Cookie
        response = ApiResponse.success(data={
            'user': {
                'id': user.id,
                'username': user.username,
                'avatar': user.avatar,
                'email': user.email,
                'phone': user.phone,
            }
        }, message="登录成功")

        response.set_cookie(
            key='access_token',
            value=access_token,
            httponly=True,
            secure=not settings.DEBUG,
            samesite='Strict',
            max_age=3600
        )
        response.set_cookie(
            key='refresh_token',
            value=refresh_token,
            httponly=True,
            secure=not settings.DEBUG,
            samesite='Strict',
            max_age=refresh_expiry_seconds
        )

        return response

    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0].strip()
        else:
            ip = request.META.get('REMOTE_ADDR').strip()
        return ip

