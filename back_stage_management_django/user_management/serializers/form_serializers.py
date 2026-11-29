from rest_framework import serializers
from user_management.models import DynamicForm


class DynamicFormSerializer(serializers.ModelSerializer):
    """动态表单列表 / 详情序列化"""

    is_active = serializers.BooleanField()
    status = serializers.SerializerMethodField()
    creator_name = serializers.CharField(source='creator.username', read_only=True, default='')
    updater_name = serializers.CharField(source='updater.username', read_only=True, default='')

    class Meta:
        model = DynamicForm
        fields = [
            'id', 'name', 'code', 'description', 'schema',
            'is_active', 'status',
            'creator_name', 'updater_name',
            'create_time', 'update_time',
        ]

    def get_status(self, obj):
        # 前端用 1/0 表示启用/禁用，映射 is_active
        return 1 if obj.is_active else 0


class DynamicFormUpdateCreateSerializer(serializers.ModelSerializer):
    """创建 / 更新序列化"""

    # 前端传 status(1/0)，映射到 is_active
    status = serializers.IntegerField(write_only=True, required=False, min_value=0, max_value=1)

    class Meta:
        model = DynamicForm
        fields = ['name', 'code', 'description', 'schema', 'is_active', 'status']
        extra_kwargs = {
            'name': {'required': True, 'allow_blank': False, 'max_length': 100},
            'code': {'required': True, 'allow_blank': False, 'max_length': 100},
            'description': {'required': False, 'allow_blank': True},
            'schema': {'required': False},
            'is_active': {'required': False},
        }

    def validate_code(self, value):
        """code 唯一性校验（软删除的不算冲突）"""
        qs = DynamicForm.objects.filter(code=value, is_deleted=0)
        if self.instance:
            qs = qs.exclude(id=self.instance.id)
        if qs.exists():
            raise serializers.ValidationError('表单标识已存在，请更换')
        return value

    def validate_schema(self, value):
        """schema 结构校验：必须是字段数组（前端传数组）"""
        # 模型默认是 dict，但前端传的是数组，这里统一按数组存
        if value is None:
            return []
        if not isinstance(value, list):
            raise serializers.ValidationError('表单结构必须是数组')
        for idx, f in enumerate(value):
            if not isinstance(f, dict):
                raise serializers.ValidationError(f'第 {idx + 1} 个字段格式错误')
            for key in ('name', 'label', 'type'):
                if not f.get(key):
                    raise serializers.ValidationError(f'第 {idx + 1} 个字段缺少 {key}')
            if not isinstance(f.get('name'), str):
                raise serializers.ValidationError(f'第 {idx + 1} 个字段 name 必须是字符串')
            if f.get('type') in ('select', 'radio', 'checkbox'):
                opts = f.get('options')
                if opts is not None and not isinstance(opts, list):
                    raise serializers.ValidationError(f'第 {idx + 1} 个字段 options 必须是数组')
        # 校验 name 是否重复
        names = [f.get('name') for f in value]
        if len(names) != len(set(names)):
            raise serializers.ValidationError('字段 name 存在重复')
        return value

    def to_internal_value(self, data):
        ret = super().to_internal_value(data)
        # status 映射到 is_active
        if 'status' in ret:
            ret['is_active'] = ret.pop('status') == 1
        return ret