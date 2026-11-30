# user_management/middlewares/whitelist.py
"""
权限中间件白名单配置
"""

#完全公开接口（无需登录、无需权限）
PUBLIC_WHITELIST = {
    "/api/system/auth/login/": ["POST"],
    "/api/system/auth/slider_verify/": ["POST"],
    "/api/system/auth/refresh/": ["POST"],
    "/api/system/auth/logout/": ["POST"],
    "/api/system/auth/send_sms/": ["POST"],
    "/api/system/auth/phone_login/": ["POST"],
    "/api/system/qiniu_token/": ["GET"],
    "/api/system/qiniu_private_url/": ["GET"],
}

#登录即可访问（无需权限）
LOGIN_ONLY_WHITELIST = {
    "/api/system/auth/status/": ["GET"],
    "/api/system/auth/permission/": ["GET"],
    # "/api/system/departments": ["GET"],
    # "/api/system/menus": ["GET"],
    # "/api/system/roles": ["GET"],
    # "/api/system/departments/principal": ["GET"],
}

#登录即可访问（拥有某个接口权限，立刻获得的一些接口权限,建议只增加get权限）
PERMISSION_DEPENDENCY_MAP = {
    "POST:/api/system/roles/detail_update/<int:pk>/": [
        "GET:/api/system/roles/detail_update/<int:pk>/",
    ],
    "POST:/api/system/roles/": [
        "GET:/api/system/roles/detail_update/<int:pk>/",
    ],
    "POST:/api/system/departments/update/<int:dept_id>/": [
        "GET:/api/system/departments/principal/",
    ],
    "POST:/api/system/departments/create/": [
        "GET:/api/system/departments/principal/",
    ],
    "POST:/api/system/users/detail_update/<int:pk>/": [
        "GET:/api/system/users/detail_update/<int:pk>/",
    ],
    "POST:/api/system/users/": [
        "GET:/api/system/users/detail_update/<int:pk>/",
    ],
    "POST:/api/system/permissions/create/": [
            "GET:/api/system/menus/",
        ],
    "POST:/api/system/permissions/update/<int:pk>/": [
                "GET:/api/system/menus/",
            ],
    "POST:/api/system/forms/<int:pk>/": [
        "GET:/api/system/forms/<int:pk>/",
    ],
}
