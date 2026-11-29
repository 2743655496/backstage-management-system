# user_management/utils/qiniu_utils.py
import os
import uuid
from datetime import datetime

from qiniu import Auth

# ============ 配置（建议从环境变量读取，切勿硬编码密钥） ============
QINIU_AK = os.getenv('QINIU_AK', '')
QINIU_SK = os.getenv('QINIU_SK', '')
QINIU_BUCKET = os.getenv('QINIU_BUCKET', '')
QINIU_DOMAIN = os.getenv('QINIU_DOMAIN', '')          # 如 https://cdn.xxx.com（末尾不带 /）
QINIU_UPLOAD_URL = os.getenv('QINIU_UPLOAD_URL', '')  # 按存储区域调整

# 允许的图片后缀
ALLOWED_IMAGE_EXT = {'jpg', 'jpeg', 'png', 'gif', 'webp'}
# 头像大小上限（字节）：5MB
AVATAR_FSIZE_LIMIT = 5 * 1024 * 1024
# 凭证有效期（秒）
TOKEN_EXPIRES = 3600


class QiniuConfigError(Exception):
    """七牛配置缺失或非法"""
    pass


def _ensure_config():
    """校验必要配置，缺失则抛异常，避免运行期静默失败"""
    missing = [
        name for name, val in {
            'QINIU_AK': QINIU_AK,
            'QINIU_SK': QINIU_SK,
            'QINIU_BUCKET': QINIU_BUCKET,
            'QINIU_DOMAIN': QINIU_DOMAIN,
        }.items() if not val
    ]
    if missing:
        raise QiniuConfigError(f"七牛配置缺失: {', '.join(missing)}")


def get_upload_token(ext: str = 'png', prefix: str = 'avatars') -> dict:
    """
    生成七牛直传凭证（前端直传用）。

    :param ext:    文件后缀（不含点），如 'png'、'jpg'
    :param prefix: 存储目录前缀，默认 'avatars'，最终 key 形如 avatars/20261129/<uuid>.png
    :return: {
        'token':      上传凭证,
        'key':        本次唯一文件名（七牛存储路径）,
        'upload_url': 上传地址,
        'domain':     访问域名（用于拼接完整 URL）,
    }
    :raises QiniuConfigError: 配置缺失
    :raises ValueError:      后缀不合法
    :raises QiniuError:      七牛 SDK 生成 token 失败
    """
    _ensure_config()

    ext = (ext or '').lower().lstrip('.')
    if ext not in ALLOWED_IMAGE_EXT:
        raise ValueError(f"不支持的图片类型: {ext}，仅允许 {', '.join(sorted(ALLOWED_IMAGE_EXT))}")

    # 唯一 key：目录/日期/uuid.后缀
    key = f"{prefix.strip('/')}/{datetime.now():%Y%m%d}/{uuid.uuid4().hex}.{ext}"

    # 上传策略：企业级强校验（前端无法绕过）
    policy = {
        'scope': f'{QINIU_BUCKET}:{key}',      # 只能上传到该 key，防篡改路径
        'deadline': TOKEN_EXPIRES,              # 有效期
        'insertOnly': 1,                        # 禁止覆盖，只能新增
        'mimeLimit': 'image/*',                 # 只允许图片 MIME
        'fsizeLimit': AVATAR_FSIZE_LIMIT,       # 服务端硬限制大小
        'returnBody': '{"key":"$(key)","hash":"$(etag)"}',
    }

    try:
        token = Auth(QINIU_AK, QINIU_SK).upload_token(
            QINIU_BUCKET, key, TOKEN_EXPIRES, policy
        )
    except Exception as e:
        # 捕获所有异常，并包装成更明确的错误信息
        raise Exception(f"生成七牛上传凭证失败: {e}") from e

    return {
        'token': token,
        'key': key,
        'upload_url': QINIU_UPLOAD_URL,
        'domain': QINIU_DOMAIN.rstrip('/'),
    }


def build_public_url(key: str) -> str:
    """根据 key 拼接七牛访问完整 URL（公开空间用）"""
    _ensure_config()
    return f"{QINIU_DOMAIN.rstrip('/')}/{key.lstrip('/')}"


def is_valid_qiniu_url(url: str) -> bool:
    """
    校验一个 URL 是否属于本项目的七牛域名（用户创建/更新头像时用，
    防止前端传任意 URL 造成 SSRF / 盗链）。
    """
    if not url or not isinstance(url, str):
        return False
    _ensure_config()
    domain = QINIU_DOMAIN.rstrip('/') + '/'
    return url.startswith(domain)


def get_private_download_url(key: str, expires: int = 3600) -> str:
    """
    生成私有空间的临时下载链接
    :param key: 七牛云存储的文件名 (如 'avatars/xxx.png')
    :param expires: 链接有效期（秒），默认1小时
    :return: 带签名的完整 URL
    """
    _ensure_config()

    # 清理前缀，确保只有 key
    clean_key = key.replace(QINIU_DOMAIN, '').lstrip('/')

    q = Auth(QINIU_AK, QINIU_SK)
    # 生成带签名的 URL
    base_url = f"{QINIU_DOMAIN.rstrip('/')}/{clean_key}"
    private_url = q.private_download_url(base_url, expires=expires)
    return private_url

