from rest_framework.views import APIView
from rest_framework.response import Response
from utils.qiniu_utils import (
    get_upload_token,QiniuConfigError,get_private_download_url
)

class QiniuAvatarTokenView(APIView):
    """
    七牛云上传图片
    """
    def get(self, request):
        ext = request.query_params.get('ext', 'png')
        try:
            data = get_upload_token(ext=ext, prefix='avatars')
            return Response({'success': True, 'data': data})
        except ValueError as e:
            return Response({'success': False, 'message': str(e)}, status=400)
        except QiniuConfigError as e:
            return Response({'success': False, 'message': '上传服务未配置'}, status=500)
        except Exception as e:  # ✅ 用 Exception 兜底
            return Response({'success': False, 'message': f'生成凭证失败: {e}'}, status=500)


class QiniuPrivateUrlView(APIView):
    """
    获取七牛私有空间的临时签名访问链接
    （用于上传后立刻预览，或单独获取某张图的访问权限）
    """

    def get(self, request):
        # 接收前端传来的 key (例如: avatars/20240520/abc.png)
        key = request.query_params.get('key', '').strip()
        # 接收前端期望的有效期，默认 1 小时 (3600秒)
        expires = int(request.query_params.get('expires', 3600))

        if not key:
            return Response({'success': False, 'message': '缺少 key 参数'}, status=400)

        # 如果前端传的是完整 URL，先提取出 key
        if key.startswith('http'):
            # 假设你的 domain 是 https://cdn.xxx.com
            # 截取域名后的部分，并去掉开头的斜杠
            key = key.split('.com/')[-1] if '.com/' in key else key.split('/')[-1]

        try:
            # 调用工具函数生成临时链接
            signed_url = get_private_download_url(key, expires=expires)

            return Response({
                'success': True,
                'data': {
                    'url': signed_url,
                    'expires_in': expires,
                    'key': key
                }
            })
        except QiniuConfigError:
            return Response({'success': False, 'message': '上传服务未配置'}, status=500)
        except Exception as e:
            return Response({'success': False, 'message': f'生成签名失败: {str(e)}'}, status=500)