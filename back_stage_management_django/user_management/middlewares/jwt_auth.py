# middlewares/jwt_auth.py
from django.utils import timezone
from django.utils.deprecation import MiddlewareMixin
from user_management.utils.jwt_utils import JWTUtils
from utils.redis_client import RedisClient
from .whitelist import PUBLIC_WHITELIST
from utils.response import json_response_error

class JWTAuthMiddleware(MiddlewareMixin):

    def process_request(self, request):
        path = request.path
        method = request.method.upper()

        # ① PUBLIC 白名单（无需登录）
        if path in PUBLIC_WHITELIST:
            allowed = PUBLIC_WHITELIST[path]
            if allowed == "*" or method in allowed:
                return None
        # -------------------------
        # ② 获取 Token
        # -------------------------
        token = request.COOKIES.get('access_token')

        if not token:
            return json_response_error('未提供令牌',401)

        # 黑名单校验
        if RedisClient.is_blacklisted(token):
            return json_response_error('令牌已失效', 401)

        try:
            payload = JWTUtils.verify_token(token)
            user = JWTUtils.get_user_from_token(token)

            if not user:
                return json_response_error('认证失败', 401)

            # ================= 新增：单设备拦截校验 =================
            # 获取前端传过来的 refresh_token (通常存在 Cookie 里)
            req_refresh_token = request.COOKIES.get('refresh_token')
            if req_refresh_token:
                active_refresh_token = RedisClient.get(f"user:active_session:{user.id}")

                # 如果 Redis 中有记录，且当前请求的 refresh_token 与之不符，说明被踢
                if active_refresh_token and active_refresh_token != req_refresh_token:
                    return json_response_error('账号已在其他地方登录，您已被强制下线', 401)
            # ========================================================

            request.my_user = user

            exp_timestamp = payload.get('exp')
            if exp_timestamp:
                now = timezone.now().timestamp()
                request.access_token_expires_in = int(exp_timestamp - now)

            return None

        except Exception as e:
            return json_response_error('认证错误', 401)

