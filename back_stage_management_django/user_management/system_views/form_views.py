from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.core.paginator import Paginator
from django.db.models import Q

from user_management.models import DynamicForm
from user_management.serializers.form_serializers import (
    DynamicFormSerializer,
    DynamicFormUpdateCreateSerializer,
)
from utils.decorators import atomic_view
from utils.serializer_errors import extract_error_message
from utils.validators import strict_validate_fields


class DynamicFormListCreateView(APIView):
    """动态表单列表和创建视图"""

    def get(self, request):
        """获取表单列表"""
        try:
            # 分页参数兜底
            try:
                page = int(request.GET.get('page', 1))
                if page < 1:
                    page = 1
            except (ValueError, TypeError):
                page = 1

            try:
                page_size = int(request.GET.get('page_size', 20))
                if page_size < 1:
                    page_size = 20
                if page_size > 200:  # 防止一次拉太多
                    page_size = 200
            except (ValueError, TypeError):
                page_size = 20
            queryset = DynamicForm.objects.filter(is_deleted=0)
            has_search_params = False
            search_params = {}
            name = (request.GET.get('name') or '').strip()
            code = (request.GET.get('code') or '').strip()
            id_filter = (request.GET.get('id') or '').strip()
            status_filter = request.GET.get('status', '')
            create_time_start = (request.GET.get('create_time_start') or '').strip()
            create_time_end = (request.GET.get('create_time_end') or '').strip()

            if name:
                queryset = queryset.filter(name__icontains=name)
                search_params['name'] = name
                has_search_params = True

            if code:
                queryset = queryset.filter(code__icontains=code)
                search_params['code'] = code
                has_search_params = True

            if id_filter:
                try:
                    queryset = queryset.filter(id=int(id_filter))
                    search_params['id'] = id_filter
                    has_search_params = True
                except (ValueError, TypeError):
                    return Response({
                        'success': False,
                        'message': 'id 参数格式错误'
                    }, status=status.HTTP_400_BAD_REQUEST)

            if status_filter != '':
                try:
                    status_val = int(status_filter)
                    if status_val in (0, 1):
                        queryset = queryset.filter(is_active=(status_val == 1))
                        search_params['status'] = status_filter
                        has_search_params = True
                except (ValueError, TypeError):
                    return Response({
                        'success': False,
                        'message': 'status 参数格式错误'
                    }, status=status.HTTP_400_BAD_REQUEST)

            if create_time_start and create_time_end:
                queryset = queryset.filter(
                    create_time__date__gte=create_time_start,
                    create_time__date__lte=create_time_end
                )
                search_params['create_time_start'] = create_time_start
                search_params['create_time_end'] = create_time_end
                has_search_params = True

            queryset = queryset.order_by('-create_time')

            paginator = Paginator(queryset, page_size)
            try:
                forms = paginator.page(page)
            except Exception:
                forms = paginator.page(1)

            serializer = DynamicFormSerializer(forms, many=True)

            return Response({
                'success': True,
                'data': {
                    'count': paginator.count,
                    'total_pages': paginator.num_pages,
                    'current_page': page,
                    'results': serializer.data,
                    'has_search': has_search_params,
                    'search_params': search_params if has_search_params else None
                }
            })

        except Exception as e:
            return Response({
                'success': False,
                'message': f'获取表单列表失败: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


    @atomic_view
    def post(self, request):
        """创建动态表单"""
        form_schema = {
            "name": {"type": str, "required": True, "allow_blank": False},
            "code": {"type": str, "required": True, "allow_blank": False},
            "description": {"type": str, "required": False, "allow_blank": True},
            "is_active": {"type": bool, "required": True},
            "schema": {"type": list, "required": True},
        }

        error_response = strict_validate_fields(request.data, form_schema)
        if error_response:
            return error_response

        serializer = DynamicFormUpdateCreateSerializer(data=request.data)
        if serializer.is_valid():
            form = serializer.save(creator_id=request.my_user.id)

            return Response({
                'success': True,
                'message': '表单创建成功',
                'data': DynamicFormSerializer(form).data
            }, status=status.HTTP_201_CREATED)

        message = extract_error_message(serializer.errors)
        return Response({
            'success': False,
            'message': message,
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)


class DynamicFormDetailView(APIView):
    """动态表单详情、更新视图"""

    def get_object(self, pk):
        try:
            return DynamicForm.objects.get(id=pk, is_deleted=0)
        except DynamicForm.DoesNotExist:
            return None

    def get(self, request, pk):
        form = self.get_object(pk)
        if not form:
            return Response({
                'success': False,
                'message': '表单不存在'
            }, status=status.HTTP_404_NOT_FOUND)

        return Response({
            'success': True,
            'data': DynamicFormSerializer(form).data
        })

    @atomic_view
    def post(self, request, pk):
        """更新 / 启用 / 禁用 表单"""

        form_schema = {
            "action": {"type": str, "required": True, "allow_blank": False},
            "name": {"type": str, "required": True, "allow_blank": False},
            "code": {"type": str, "required": True, "allow_blank": False},
            "description": {"type": str, "required": False, "allow_blank": True},
            "is_active": {"type": bool, "required": True},
            "schema": {"type": list, "required": True},
        }

        error_response = strict_validate_fields(request.data, form_schema)
        if error_response:
            return error_response

        form = self.get_object(pk)
        if not form:
            return Response({
                'success': False,
                'message': '表单不存在'
            }, status=status.HTTP_404_NOT_FOUND)

        action = request.data.get('action', '')

        if action == 'update':
            serializer = DynamicFormUpdateCreateSerializer(form, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save(updater_id=request.my_user.id)
                return Response({
                    'success': True,
                    'message': '表单更新成功',
                    'data': DynamicFormSerializer(form).data
                })
            message = extract_error_message(serializer.errors)
            return Response({
                'success': False,
                'message': message,
                'errors': serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)

        elif action == 'enable':
            form.is_active = True
            form.updater_id = request.my_user.id
            form.save()
            return Response({
                'success': True,
                'message': '表单已启用'
            })

        elif action == 'disable':
            form.is_active = False
            form.updater_id = request.my_user.id
            form.save()
            return Response({
                'success': True,
                'message': '表单已禁用'
            })

        else:
            return Response({
                'success': False,
                'message': '未知操作'
            }, status=status.HTTP_400_BAD_REQUEST)


class DynamicFormDeleteView(APIView):
    """动态表单删除视图（软删除）"""

    def get_object(self, pk):
        try:
            return DynamicForm.objects.get(id=pk, is_deleted=0)
        except DynamicForm.DoesNotExist:
            return None

    @atomic_view
    def post(self, request, pk):
        form = self.get_object(pk)
        if not form:
            return Response({
                'success': False,
                'message': '表单不存在'
            }, status=status.HTTP_404_NOT_FOUND)

        form.is_deleted = 1
        form.updater_id = request.my_user.id
        form.save()

        return Response({
            'success': True,
            'message': '表单删除成功'
        })



class DynamicFormCheckCodeView(APIView):
    """校验表单标识是否已存在"""

    def get(self, request):
        code = request.GET.get('code', '').strip()
        exclude_id = request.GET.get('exclude_id', '')
        print(code)

        if not code:
            return Response({
                'success': False,
                'message': '表单标识不能为空'
            }, status=status.HTTP_400_BAD_REQUEST)

        # queryset = DynamicForm.objects.filter(code=code, is_deleted=0)
        queryset = DynamicForm.objects.filter(code=code)
        # 编辑时排除自己，避免"自己和自己重复"
        if exclude_id:
            try:
                queryset = queryset.exclude(id=int(exclude_id))
            except (ValueError, TypeError):
                return Response({
                    'success': False,
                    'message': 'exclude_id 参数格式错误'
                }, status=status.HTTP_400_BAD_REQUEST)

        exists = queryset.exists()

        return Response({
            'success': True,
            'data': {
                'exists': exists,
                'code': code
            }
        })