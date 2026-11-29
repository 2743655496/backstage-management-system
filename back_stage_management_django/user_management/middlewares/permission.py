# middlewares/permission.py
import json
from django.http import JsonResponse
from django.urls import resolve
from django.utils.deprecation import MiddlewareMixin
from utils.redis_client import RedisClient
from user_management.services.permission_service import get_user_permissions
from .whitelist import (
    PUBLIC_WHITELIST,
    LOGIN_ONLY_WHITELIST,
    PERMISSION_DEPENDENCY_MAP
)


class PermissionMiddleware(MiddlewareMixin):

    def process_request(self, request):
        path = request.path
        method = request.method.upper()

        # 解析路由
        try:
            match = resolve(request.path)
        except Exception:
            return None
        normalized_path = "/" + match.route

        #PUBLIC 白名单（无需登录、无需权限）
        if path in PUBLIC_WHITELIST:
            allowed = PUBLIC_WHITELIST[path]
            if allowed == "*" or method in allowed:
                return None

        # 未登录 → 401（JWT 中间件兜底）
        user = getattr(request, 'my_user', None)
        if not user:
            return JsonResponse({"error": "未登录"}, status=401)

        # LOGIN_ONLY 白名单（需要登录，但无需权限）
        if path in LOGIN_ONLY_WHITELIST:
            allowed = LOGIN_ONLY_WHITELIST[path]
            if allowed == "*" or method in allowed:
                return None

        #权限判断
        cache_key = f"user:permissions:tree:{user.id}"
        cached = RedisClient.get(cache_key)
        data = json.loads(cached) if cached else get_user_permissions(user.id)

        api_permissions = data.get("api_permissions", {})
        method_list = api_permissions.get(method, [])

        if normalized_path in method_list:
            return None
        if PERMISSION_DEPENDENCY_MAP:
            for k_method,v_paths in api_permissions.items():
                for v_path in v_paths:
                    map_key = f"{k_method}:{v_path}"
                    if map_key in PERMISSION_DEPENDENCY_MAP:
                        pass_paths = PERMISSION_DEPENDENCY_MAP[map_key]
                        cmp_path = f"{method}:{normalized_path}"
                        if cmp_path in pass_paths:
                            return None

        return JsonResponse({
            "error": "无权限访问该接口",
            "detail": f"需要权限：{normalized_path} [{method}]"
        }, status=403)
