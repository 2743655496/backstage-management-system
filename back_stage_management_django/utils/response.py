from rest_framework.response import Response
from django.http import JsonResponse
from rest_framework import status


class ApiResponse:
    """DRF 视图统一返回工具"""

    @staticmethod
    def success(data=None, message=None, code=200):
        payload = {
            "success": True,
            "code": code,
            "message": message,
            "data": data
        }
        # 剔除值为 None 的字段（如果你希望空字符串 "" 也剔除，可以在下面判断中加入 or v == ""）
        payload = {k: v for k, v in payload.items() if v is not None}

        return Response(payload, status=status.HTTP_200_OK)

    @staticmethod
    def error(message=None, code=400, data=None):
        payload = {
            "success": False,
            "code": code,
            "message": message,
            "data": data
        }
        # 同样剔除值为 None 的字段
        payload = {k: v for k, v in payload.items() if v is not None}

        return Response(payload, status=code)


def json_response_error(message="认证失败", code=401):
    """专用于 Django 原生中间件的统一返回（无法使用 DRF Response）"""
    return JsonResponse({
        "success": False,
        "code": code,
        "message": message,
    }, status=code)