<template>
  <!-- ========== 外层抽屉：表单基础信息 ========== -->
  <el-drawer
    :title="form.id ? '编辑表单' : '新增表单'"
    :visible="outer_visible"
    direction="rtl"
    size="520px"
    :with-header="true"
    append-to-body
    custom-class="outer-form-drawer"
    @close="handleOuterClosed"
  >
    <el-form
      :model="form"
      :rules="rules"
      ref="formRef"
      label-width="100px"
      class="outer-form"
    >
      <el-form-item label="表单名称" prop="name">
        <el-input
          v-model="form.name"
          placeholder="请输入表单名称"
          maxlength="100"
        />
      </el-form-item>

      <el-form-item label="表单标识" prop="code">
        <el-input
          v-model="form.code"
          placeholder="请输入表单标识（字母/数字/_/-)"
        />
      </el-form-item>

      <el-form-item label="表单描述" prop="description">
        <el-input
          v-model="form.description"
          type="textarea"
          :rows="3"
          placeholder="请输入表单描述"
          maxlength="500"
        />
      </el-form-item>

      <el-form-item label="状态" prop="status">
        <el-radio-group v-model="form.status">
          <el-radio :label="1">启用</el-radio>
          <el-radio :label="0">禁用</el-radio>
        </el-radio-group>
      </el-form-item>

      <el-form-item label="表单字段">
        <div class="forms-box">
          <template v-if="form.schema.length">
            <div
              v-for="(f, i) in form.schema"
              :key="f.name + i"
              class="schema-item"
            >
              <span class="idx">{{ i + 1 }}</span>
              <span class="label">{{ f.label }}</span>
              <el-tag size="mini" type="info" effect="plain">
                {{ typeLabel(f.type) }}
              </el-tag>
              <el-tag v-if="f.required" size="mini" type="danger" effect="plain"
                >必填</el-tag
              >
            </div>
          </template>
          <div v-else class="forms-empty">当前无数据</div>
        </div>
        <div class="el-form-bottom">
          <el-button
            type="primary"
            icon="el-icon-plus"
            circle
            @click="openInnerDrawer"
          />
        </div>
      </el-form-item>
    </el-form>

    <div class="drawer-footer">
      <el-button @click="handleCancel">取消</el-button>
      <el-button @click="resetForm">重置</el-button>
      <el-button type="primary" @click="submitForm" :loading="loading">
        确认
      </el-button>
    </div>

    <!-- ========== 内层抽屉：字段配置 ========== -->
    <el-drawer
      title="字段配置"
      :append-to-body="true"
      :before-close="handleInnerBeforeClose"
      :visible.sync="innerDrawer"
      size="860px"
      direction="rtl"
      custom-class="field-config-drawer"
    >
      <div class="field-config-wrap">
        <!-- 顶部：添加字段 -->
        <div class="config-card">
          <div class="config-card-title">
            <i class="el-icon-edit-outline"></i>
            <span>添加字段</span>
          </div>

          <div class="config-row">
            <el-input
              v-model="currentField.label"
              placeholder="字段标签，如：用户名"
              maxlength="9"
              style="width: 200px"
              @keyup.enter.native="addField"
            />
            <el-select
              v-model="currentField.type"
              placeholder="字段类型"
              style="width: 140px"
              @change="onTypeChange"
            >
              <el-option
                v-for="item in types"
                :key="item.value"
                :label="item.label"
                :value="item.value"
              />
            </el-select>
            <el-input
              v-model="currentField.placeholder"
              placeholder="占位提示（可选）"
              style="width: 180px"
            />

            必填：
            <el-switch v-model="currentField.required" />

            <el-button
              type="primary"
              icon="el-icon-plus"
              @click="addField"
              class="add_button_1"
            >
              添加
            </el-button>
          </div>

          <transition name="el-fade-in">
            <div
              v-if="needOptions.includes(currentField.type)"
              class="options-row"
            >
              <span class="options-label">选项：</span>
              <div class="options-list">
                <div
                  v-for="(o, oi) in currentField.options"
                  :key="oi"
                  class="opt-row"
                >
                  <el-input
                    v-model="o.label"
                    size="mini"
                    placeholder="显示名"
                    style="width: 120px"
                  />
                  <el-input
                    v-model="o.value"
                    size="mini"
                    placeholder="值"
                    style="width: 100px"
                  />
                  <el-button
                    type="text"
                    icon="el-icon-close"
                    @click="currentField.options.splice(oi, 1)"
                  />
                </div>
                <el-button
                  type="text"
                  size="mini"
                  icon="el-icon-plus"
                  @click="currentField.options.push({ label: '', value: '' })"
                >
                  添加选项
                </el-button>
              </div>
            </div>
          </transition>
        </div>

        <!-- 下方双栏：已添加字段 | 表单预览 -->
        <div class="fields-row">
          <!-- 左：已添加字段 -->
          <div class="added-card">
            <div class="added-head">
              <div class="added-head-left">
                <span class="added-title">已添加字段</span>
                <el-badge
                  :value="draftSchema.length"
                  type="primary"
                  class="count-badge"
                />
              </div>
              <div class="added-head-right" @click.stop>
                <el-button
                  type="text"
                  size="mini"
                  icon="el-icon-delete"
                  @click="clearAllFields"
                  >清空</el-button
                >
              </div>
            </div>

            <div class="added-body">
              <div
                v-for="(f, i) in draftSchema"
                :key="f.name + i"
                class="added-item"
              >
                <span class="idx">{{ i + 1 }}</span>
                <span class="label">{{ f.label }}</span>
                <el-tag size="mini" type="info" effect="plain">
                  {{ typeLabel(f.type) }}
                </el-tag>
                <el-tag
                  v-if="f.required"
                  size="mini"
                  type="danger"
                  effect="plain"
                  >必填</el-tag
                >
                <span class="spacer" />
                <el-button
                  type="text"
                  icon="el-icon-delete"
                  class="danger-text"
                  @click="removeField(i)"
                />
              </div>
            </div>
          </div>

          <!-- 右：表单预览 -->
          <div class="preview-card">
            <div class="preview-head">
              <i class="el-icon-view"></i>
              <span>表单预览</span>
            </div>
            <div class="preview-body">
              <el-form
                :model="previewModel"
                label-position="right"
                label-width="90px"
                size="small"
                class="preview-form"
              >
                <el-form-item
                  v-for="f in draftSchema"
                  :key="f.name"
                  :label="f.label"
                  :required="f.required"
                >
                  <el-input
                    v-if="f.type === 'text'"
                    v-model="previewModel[f.name]"
                    style="width: 270px"
                    :placeholder="f.placeholder || '请输入'"
                  />
                  <el-input
                    v-else-if="f.type === 'textarea'"
                    type="textarea"
                    :rows="3"
                    v-model="previewModel[f.name]"
                    style="width: 270px"
                    :placeholder="f.placeholder || '请输入'"
                  />
                  <el-input-number
                    v-else-if="f.type === 'number'"
                    v-model="previewModel[f.name]"
                    style="width: 270px"
                  />
                  <el-select
                    v-else-if="f.type === 'select'"
                    v-model="previewModel[f.name]"
                    placeholder="请选择"
                    style="width: 270px"
                  >
                    <el-option
                      v-for="o in f.options"
                      :key="o.value"
                      :label="o.label"
                      :value="o.value"
                    />
                  </el-select>
                  <el-radio-group
                    v-else-if="f.type === 'radio'"
                    v-model="previewModel[f.name]"
                    style="width: 270px"
                  >
                    <el-radio
                      v-for="o in f.options"
                      :key="o.value"
                      :label="o.value"
                      >{{ o.label }}</el-radio
                    >
                  </el-radio-group>
                  <el-checkbox-group
                    v-else-if="f.type === 'checkbox'"
                    v-model="previewModel[f.name]"
                    style="width: 270px"
                  >
                    <el-checkbox
                      v-for="o in f.options"
                      :key="o.value"
                      :label="o.value"
                      >{{ o.label }}</el-checkbox
                    >
                  </el-checkbox-group>
                  <el-date-picker
                    v-else-if="f.type === 'date'"
                    v-model="previewModel[f.name]"
                    type="date"
                    placeholder="选择日期"
                    style="width: 270px"
                    value-format="yyyy-MM-dd"
                  />
                  <el-switch
                    v-else-if="f.type === 'switch'"
                    v-model="previewModel[f.name]"
                  />
                </el-form-item>
              </el-form>
            </div>
          </div>
        </div>

        <!-- 底部按钮 -->
        <div class="inner-footer">
          <el-button @click="handleInnerBeforeClose(true)">取消</el-button>
          <el-button type="primary" @click="confirmFields">保存字段</el-button>
        </div>
      </div>
    </el-drawer>
  </el-drawer>
</template>

<script>
import { getPermissions } from "@/api/modules/System/permission";
import { v4 as uuidv4 } from "uuid";
import {
  toAddForm,
  toUpdateForm,
  toGetFormDetail,
  CheckFormCode,
} from "@/api/modules/System/form";

export default {
  name: "RoleForm",
  props: {
    outer_visible: Boolean,
    formId: { type: [Number, String], default: null },
  },
  data() {
    return {
      codeCheckTimer: null,
      form: {
        name: "",
        code: "",
        description: "",
        status: 1,
        schema: [],
      },
      types: [
        { value: "text", label: "单行文本" },
        { value: "textarea", label: "多行文本" },
        { value: "number", label: "数字" },
        { value: "select", label: "下拉选择" },
        { value: "radio", label: "单选" },
        { value: "checkbox", label: "多选" },
        { value: "date", label: "日期" },
        { value: "switch", label: "开关" },
      ],
      needOptions: ["select", "radio", "checkbox"],
      currentField: {
        label: "",
        type: "text",
        required: false,
        placeholder: "",
        options: [],
      },
      draftSchema: [],
      previewModel: {},
      innerDrawer: false,
      loading: false,
      rules: {
        name: [
          { required: true, message: "请输入表单名称", trigger: "blur" },
          { max: 100, message: "表单名称不能超过100个字符", trigger: "blur" },
          {
            validator: (rule, value, callback) => {
              if (value && value.trim() === "") {
                callback(new Error("表单名称不能为空白字符"));
              } else {
                callback();
              }
            },
            trigger: "blur",
          },
        ],
        code: [
          { required: true, message: "请输入表单标识", trigger: "blur" },
          { max: 100, message: "表单标识不能超过100个字符", trigger: "blur" },
          {
            pattern: /^[a-zA-Z0-9_-]+$/,
            message: "只能包含字母、数字、下划线(_)和连字符(-)",
            trigger: "blur",
          },
          {
            validator: (rule, value, callback) => {
              if (!value) return callback();
              if (/^[-_]|[-_]$/.test(value)) {
                return callback(new Error("不能以连字符或下划线开头/结尾"));
              }
              if (/[-_]{2,}/.test(value)) {
                return callback(new Error("不能出现连续的特殊字符"));
              }
              callback();
            },
            trigger: "blur",
          },
          {
            // ⭐ 异步校验：失焦时调后端检查是否已存在
            validator: (rule, value, callback) => {
              if (!value) return callback(); // 空值交给 required

              // 本地格式先过一遍，格式不对就不发请求
              if (!/^[a-zA-Z0-9_-]+$/.test(value)) return callback();
              if (/^[-_]|[-_]$/.test(value)) return callback();
              if (/[-_]{2,}/.test(value)) return callback();

              // 防抖：300ms 内连续 blur 只发最后一次
              if (this.codeCheckTimer) clearTimeout(this.codeCheckTimer);

              this.codeCheckTimer = setTimeout(() => {
                CheckFormCode({
                  code: value,
                  exclude_id: this.form.id || undefined, // ← 关键：空时不传，不要 null
                })
                  .then((res) => {
                    const exists =
                      res?.data?.data?.exists ??
                      res?.data?.exists ??
                      res?.exists;
                    if (exists) {
                      callback(new Error("该表单标识已存在，请更换"));
                    } else {
                      callback();
                    }
                  })
                  .catch(() => {
                    // 接口异常放行，避免阻塞提交
                    callback();
                  });
              }, 300);
            },
            trigger: "blur",
          },
        ],
        description: [
          { max: 500, message: "表单描述不能超过500个字符", trigger: "blur" },
        ],
        status: [{ required: true, message: "请选择状态", trigger: "change" }],
      },
    };
  },

  watch: {
    outer_visible: {
      immediate: true,
      handler(val) {
        if (val) {
          this.$nextTick(() => {
            this.$refs.formRef && this.$refs.formRef.clearValidate();
            this.loadData();
          });
        } else {
          if (this.form.id) {
            this.resetForm();
          }
        }
      },
    },
  },
  methods: {
    /* ===================== 业务加载 ===================== */
    async loadData() {
      this.loading = true;
      try {
        await Promise.all([
          this.formId ? this.loadFormDetail() : Promise.resolve(),
        ]);
      } finally {
        this.loading = false;
      }
    },
    async loadFormDetail() {
      const reqId = this.formId; // 快照本次请求的 id
      const res = await toGetFormDetail(reqId);
      if (this.formId !== reqId) return; // 期间切换了，丢弃旧结果
      if (res.data && res.data.success) {
        const d = res.data.data;
        this.form = {
          id: d.id,
          name: d.name || "",
          code: d.code || "",
          description: d.description || "",
          status: d.status === 0 ? 0 : 1, // 修掉 0||1 吞 0
          schema: Array.isArray(d.schema) ? d.schema : [],
        };
        this.draftSchema = []; // 重置草稿，避免上次残留
        this.previewModel = {};
      }
    },

    /* ===================== 外层关闭 ===================== */
    handleOuterClosed() {
      this.$emit("update:outer_visible", false);
    },
    handleCancel() {
      this.$emit("update:outer_visible", false);
    },

    resetForm() {
      this.$refs.formRef && this.$refs.formRef.resetFields();
      this.$nextTick(() => {
        this.$refs.formRef && this.$refs.formRef.clearValidate();
      });
      this.form = {
        name: "",
        code: "",
        description: "",
        status: 1,
        schema: [],
      };
      this.draftSchema = [];
      this.previewModel = {};
      this.innerDrawer = false;
    },

    async submitForm() {
      this.loading = true;
      try {
        const valid = await this.$refs.formRef.validate().catch(() => false);
        if (!valid) return;

        const isEdit = !!this.form.id;
        const payload = {
          name: this.form.name,
          code: this.form.code,
          description: this.form.description,
          is_active: this.form.status === 1, // ← status 映射到 is_active
          schema: this.form.schema,
        };
        if (isEdit) {
          payload.action = "update";
          await toUpdateForm(this.form.id, payload);
        } else {
          await toAddForm(payload);
        }

        this.$message.success(isEdit ? "修改成功" : "添加成功");
        this.$emit("refresh");
        this.handleCancel();
      } catch (error) {
        // 接口报错时给出提示，避免静默失败
        if (!error.__handled) {
          this.$message.error(err.response?.data?.message || "数据异常");
        }
      } finally {
        this.loading = false;
        this.resetForm()
      }
    },

    /* ===================== 内层抽屉 ===================== */
    openInnerDrawer() {
      this.draftSchema = JSON.parse(JSON.stringify(this.form.schema || []));
      this.rebuildPreviewModel();
      this.resetCurrentField();
      this.innerDrawer = true;
    },

    handleInnerBeforeClose(done) {
      this.$confirm("关闭后未保存的字段修改将丢失，确定关闭？", "提示", {
        type: "warning",
        confirmButtonText: "确定",
        cancelButtonText: "取消",
      })
        .then(() => {
          if (done === true) {
            this.innerDrawer = false;
          } else {
            done();
          }
        })
        .catch(() => {});
    },

    resetCurrentField() {
      this.currentField = {
        label: "",
        type: "text",
        required: false,
        placeholder: "",
        options: [],
      };
    },

    addField() {
      const label = (this.currentField.label || "").trim();
      if (!label) {
        return this.$message.warning("请输入字段标签");
      }
      const name = "field_" + uuidv4().replace(/-/g, "").slice(0, 12);

      const field = {
        name,
        label,
        type: this.currentField.type,
        required: this.currentField.required,
        placeholder: this.currentField.placeholder || "",
        options: this.needOptions.includes(this.currentField.type)
          ? JSON.parse(JSON.stringify(this.currentField.options)).filter(
              (o) => o.label || o.value
            )
          : [],
      };

      this.draftSchema.push(field);
      this.rebuildPreviewModel();
      this.resetCurrentField();
      this.$message.success(`已添加字段：${label}`);
    },

    removeField(i) {
      this.draftSchema.splice(i, 1);
      this.rebuildPreviewModel();
    },

    clearAllFields() {
      this.$confirm("确定清空所有字段吗？", "提示", {
        type: "warning",
      })
        .then(() => {
          this.draftSchema = [];
          this.rebuildPreviewModel();
        })
        .catch(() => {});
    },

    onTypeChange(type) {
      if (
        this.needOptions.includes(type) &&
        !this.currentField.options.length
      ) {
        this.currentField.options = [
          { label: "选项1", value: "v1" },
          { label: "选项2", value: "v2" },
        ];
      }
      if (!this.needOptions.includes(type)) {
        this.currentField.options = [];
      }
    },

    rebuildPreviewModel() {
      const m = {};
      this.draftSchema.forEach((f) => {
        if (f.type === "checkbox") m[f.name] = [];
        else if (f.type === "switch") m[f.name] = false;
        else if (f.type === "number") m[f.name] = undefined;
        else m[f.name] = "";
      });
      this.previewModel = m;
    },

    typeLabel(type) {
      const t = this.types.find((x) => x.value === type);
      return t ? t.label : type;
    },

    confirmFields() {
      if (!this.draftSchema.length) {
        return this.$message.warning("请至少添加一个字段");
      }
      this.form.schema = JSON.parse(JSON.stringify(this.draftSchema));
      this.innerDrawer = false;
      this.$message.success("字段已保存");
    },
  },
  beforeDestroy() {
    if (this.codeCheckTimer) clearTimeout(this.codeCheckTimer);
  },
};
</script>

<style scoped>
/* ================= 外层抽屉 ================= */
::v-deep .outer-form-drawer .el-drawer__body {
  padding: 20px 20px 70px;
  overflow-y: auto;
}
.outer-form {
  padding-bottom: 20px;
}
.outer-form .el-form-item .el-input,
.outer-form .el-form-item .el-textarea,
.outer-form .el-form-item .el-radio-group {
  width: 100%;
}
.forms-box {
  border: 1px solid #ebeef5;
  border-radius: 6px;
  background-color: #fafafa;
  width: 100%;
  max-height: 260px;
  overflow-y: auto;
  padding: 6px;
  box-sizing: border-box;
}
.forms-empty {
  color: #98a2b3;
  font-size: 13px;
  text-align: center;
  padding: 18px 0;
}
.schema-item {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 6px 8px;
  background: #fff;
  border-radius: 4px;
  margin-bottom: 4px;
  font-size: 13px;
}
.schema-item .idx {
  width: 18px;
  height: 18px;
  border-radius: 50%;
  background: #e6f0ff;
  color: #409eff;
  font-size: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}
.schema-item .label {
  flex: 1;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.el-form-bottom {
  width: 100%;
  display: flex;
  justify-content: flex-end;
  margin-top: 8px;
}
.drawer-footer {
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  padding: 10px 20px;
  text-align: right;
  border-top: 1px solid #eee;
  background: #fff;
  z-index: 10;
}

/* ================= 内层抽屉 ================= */
::v-deep .field-config-drawer .el-drawer__body {
  background: #f5f7fa;
  padding: 16px;
  overflow: hidden;
  box-sizing: border-box;
  height: 100%;
}
.field-config-wrap {
  display: flex;
  flex-direction: column;
  width: 100%;
  height: 100%;
  padding-bottom: 60px;
  position: relative;
  box-sizing: border-box;
}

/* ===== 添加字段卡片（独占一行） ===== */
.config-card {
  flex-shrink: 0;
  width: 100%;
  background: #fff;
  border-radius: 10px;
  padding: 14px 16px;
  margin-bottom: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.04);
  border: 1px solid #ebeef5;
  box-sizing: border-box;
}

.config-card .config-card-title {
  margin-bottom: 10px;
}

/* ===== 双栏行：已添加字段 | 表单预览 ===== */
.fields-row {
  flex: 1;
  min-height: 0;
  width: 100%;
  display: flex;
  flex-direction: row;
  gap: 12px;
  overflow: hidden;
}

.fields-row > .added-card,
.fields-row > .preview-card {
  flex: 1 1 50%;
  min-width: 0;
  min-height: 0;
  height: 100%;
  box-sizing: border-box;
  display: flex;
  flex-direction: column;
  background: #fff;
  border-radius: 10px;
  border: 1px solid #ebeef5;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.04);
  overflow: hidden;
}

/* 已添加字段 */
.added-head {
  flex-shrink: 0;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 14px;
  background: linear-gradient(90deg, #f0f7ff 0%, #fafcff 100%);
  border-bottom: 1px solid #ebeef5;
}
.added-head-left {
  display: flex;
  align-items: center;
  gap: 6px;
}
.added-title {
  font-weight: 600;
  font-size: 14px;
  color: #303133;
}
.count-badge ::v-deep .el-badge__content {
  background: #409eff;
  border: none;
  margin-top: 8px;
}
.added-body {
  flex: 1;
  min-height: 0;
  overflow-y: auto;
  padding: 10px 14px;
}
.added-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 10px;
  background: #fafbfc;
  border-radius: 6px;
  margin-bottom: 6px;
  font-size: 13px;
  transition: background 0.2s, box-shadow 0.2s;
}
.added-item:hover {
  background: #f0f7ff;
  box-shadow: 0 1px 4px rgba(64, 158, 255, 0.1);
}
.added-item .idx {
  width: 20px;
  height: 20px;
  border-radius: 50%;
  background: #e6f0ff;
  color: #409eff;
  font-size: 12px;
  font-weight: 600;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}
.added-item .label {
  max-width: 160px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  color: #303133;
}
.spacer {
  flex: 1;
}
.danger-text {
  color: #ff4d4f;
}

/* 预览卡片 */
.preview-head {
  flex-shrink: 0;
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 14.2px 14px;
  background: linear-gradient(90deg, #f0fff4 0%, #fafffb 100%);
  border-bottom: 1px solid #ebeef5;
  font-weight: 600;
  font-size: 14px;
  color: #303133;
}
.preview-head i {
  color: #67c23a;
  font-size: 16px;
  margin-top: 2px;
}
.preview-body {
  flex: 1;
  min-height: 0;
  overflow-y: auto;
  padding: 14px;
}
.preview-body .el-form-item {
  margin-bottom: 16px;
}
/* 内层底部按钮 */
.inner-footer {
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  width: 100%;
  padding: 10px 20px;
  text-align: right;
  border-top: 1px solid #eee;
  background: #fff;
  z-index: 10;
  box-sizing: border-box;
}
.add_button_1 {
  margin-left: 10px;
}
.preview-form ::v-deep .el-form-item__label {
  /* ① 允许换行，长 label 不横向溢出 */
  white-space: normal;
  word-break: break-all;
  line-height: 1.4;
  padding-top: 6px;
  /* ② 超出 label-width 的部分裁掉，绝不压到输入框 */
  overflow: hidden;
  /* ③ 最多两行，超出省略号 */
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  text-align: right;
  box-sizing: border-box;
}

/* required 星号不额外占宽度导致换行错位，用 padding 给星号留位置 */
.preview-form ::v-deep .el-form-item.is-required .el-form-item__label::before {
  margin-right: 4px;
}

/* 内容区可收缩，防止 flex 撑开 */
.preview-form ::v-deep .el-form-item__content {
  width: 270px;
  min-width: 0;
  margin-left: 0px !important;
}

/* label 多行时和输入框顶部对齐 */
.preview-form ::v-deep .el-form-item {
  display: flex;
  align-items: flex-start;
  margin-bottom: 16px;
}
/* 单选/多选组：flex 换行容器 */
.preview-form ::v-deep .el-radio-group,
.preview-form ::v-deep .el-checkbox-group {
  display: flex;
  flex-wrap: wrap;
  width: 270px;
  max-width: 100%;
  box-sizing: border-box;
  /* 关键：负 margin 抵消子项 margin，避免右侧/底部多出空隙 */
  margin-right: -16px;
  margin-bottom: -8px;
}

/* 单个选项：统一 margin 控制间距 */
.preview-form ::v-deep .el-radio,
.preview-form ::v-deep .el-checkbox {
  margin-right: 16px !important; /* 列间距 */
  margin-bottom: 8px; /* 行间距 */
  margin-left: 0 !important;
  line-height: 28px;
  height: 28px;
  display: inline-flex;
  align-items: center;
  /* 去掉 Element 默认的 margin-top/bottom 干扰 */
  margin-top: 0;
}

/* 文字垂直居中 */
.preview-form ::v-deep .el-radio__label,
.preview-form ::v-deep .el-checkbox__label {
  line-height: 28px;
  padding-left: 6px;
}
</style>