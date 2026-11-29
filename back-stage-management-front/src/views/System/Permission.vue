<template>
  <div class="permission-page">
    <el-card class="card">
      <div class="header">
        <el-button
          size="medium"
          type="primary"
          icon="el-icon-plus"
          @click="openForm()"
          v-permission="['menu:system:permission:add_button']"
        >
          新增权限
        </el-button>
      </div>

      <div class="table-wrapper" :style="{ height: tableHeight + 'px' }">
        <table class="permission-table">
          <thead>
            <tr>
              <th class="sticky-left col-name">权限名称</th>
              <th class="col-code">权限标识</th>
              <th class="col-type">类型</th>
              <th class="col-method">接口方法</th>
              <th class="col-path">接口路径</th>
              <th class="col-description">描述</th>
              <th class="col-creator">创建人</th>
              <th class="col-status">状态</th>
              <th class="sticky-right col-actions">操作</th>
            </tr>
          </thead>

          <tbody>
            <template v-for="row in flatTree">
              <tr :key="`${row.id}-${row.expanded}`" :class="rowTypeClass(row)">
                <!-- 左侧固定列：权限名称 + 缩进 + 展开按钮 -->
                <td class="sticky-left col-name">
                  <div
                    class="tree-cell"
                    :style="{ paddingLeft: row.level * 20 + 'px' }"
                  >
                    <i
                      v-if="row.hasChildren"
                      :class="
                        row.expanded
                          ? 'el-icon-arrow-down'
                          : 'el-icon-arrow-right'
                      "
                      class="toggle-btn"
                      @click="toggle(row)"
                    ></i>
                    <i
                      v-else
                      class="toggle-placeholder el-icon-arrow-right"
                      style="visibility: hidden"
                    ></i>
                    {{ row.name }}
                  </div>
                </td>

                <td class="col-code">{{ row.code }}</td>
                <td class="col-type" align="center">
                  <el-tag :type="typeTag(row.type)">
                    {{ typeLabel(row.type) }}
                  </el-tag>
                </td>
                <td class="col-method" align="center">{{ row.api_method }}</td>
                <td class="col-path">{{ row.api_path }}</td>
                <td class="col-description">{{ row.description }}</td>
                <td class="col-creator" align="center">
                  {{ row.creator?.username || "-" }}
                </td>
                <td class="col-status" align="center">
                  <el-tag :type="row.status === 1 ? 'success' : 'danger'">
                    {{ row.status === 1 ? "启用" : "禁用" }}
                  </el-tag>
                </td>

                <!-- 右侧固定列 -->
                <td class="sticky-right col-actions" align="center">
                  <el-button
                    type="text"
                    size="small"
                    @click="addChild(row)"
                    style="color: #409eff"
                    v-permission="['menu:system:permission:add_button']"
                  >
                    新增下级
                  </el-button>
                  <el-button
                    type="text"
                    size="small"
                    @click="editRow(row)"
                    style="color: #67c23a"
                    v-permission="['menu:system:permission:update_button']"
                  >
                    编辑
                  </el-button>
                  <el-button
                    v-permission="['menu:system:permission:delete_button']"
                    type="text"
                    size="small"
                    @click="deleteRow(row)"
                    style="color: red"
                  >
                    删除
                  </el-button>
                  <span
                    class="no-permission-tag"
                    v-permission="{
                      mode: 'not',
                      codes: [
                        'menu:system:permission:add_button',
                        'menu:system:permission:delete_button',
                        'menu:system:permission:update_button',
                      ],
                    }"
                    >无操作权限</span
                  >
                </td>
              </tr>
            </template>
          </tbody>
        </table>
      </div>
    </el-card>

    <permission-form
      :visible.sync="formVisible"
      :permission="currentPermission"
      :permissions="permissionTree"
      @refresh="fetchPermissions"
    />
  </div>
</template>

<script>
import PermissionForm from "@/components/System/PermissionForm.vue";
import {
  getPermissions,
  toDeletePermission,
} from "@/api/modules/System/permission";
import { mapGetters } from "vuex";

export default {
  components: { PermissionForm },

  computed: {
    ...mapGetters("LightModule", [
      "subBackgroundColor",
      "tableBackgroundColor",
      "tableTextColor",
      "tableHeaderBackgroundColor",
      "tableHeaderTextColor",
      "tableRowHoverBackgroundColor",
      "border_color",
      "table_header_border_color",
      "permissionButtonBgColor",
      "permissionButtonHoverBgColor",
      "permissionApiBgColor",
      "permissionApiHoverBgColor",
    ]),

    // ⭐ 将树形结构拍平成可渲染的列表
    flatTree() {
      const result = [];

      const dfs = (nodes, level = 0, parentRef = null) => {
        nodes.forEach((node, index) => {
          // 创建节点引用，保持对原始节点的引用
          const nodeRef = {
            ...node,
            level,
            hasChildren: node.children && node.children.length > 0,
            // 关键：保持对原始节点的引用
            _originalNode: node,
          };

          result.push(nodeRef);

          // 只有当节点被展开且存在子节点时，才继续遍历子节点
          if (node.expanded && node.children && node.children.length) {
            dfs(node.children, level + 1, nodeRef);
          }
        });
      };

      dfs(this.permissionTree);
      return result;
    },
  },

  data() {
    return {
      tableHeight: 500,
      formVisible: false,
      currentPermission: null,
      permissionTree: [],
      resizeTimer: null,
      // 添加一个标志来触发 flatTree 重新计算
      treeVersion: 0,
    };
  },

  created() {
    this.fetchPermissions();
  },

  mounted() {
    this.$nextTick(() => {
      this.updateTableHeight();
      window.addEventListener("resize", this.handleResize);
    });
  },

  beforeDestroy() {
    window.removeEventListener("resize", this.handleResize);
    if (this.resizeTimer) clearTimeout(this.resizeTimer);
  },

  methods: {
    // 切换展开/折叠状态
    toggle(row) {
      // 直接修改原始节点的 expanded 属性
      const originalNode = row._originalNode;

      // 使用 Vue.set 确保响应式
      this.$set(originalNode, "expanded", !originalNode.expanded);

      // 增加版本号触发计算属性重新计算
      this.treeVersion++;
    },

    // 根据权限类型返回对应的CSS类名
    rowTypeClass(row) {
      if (row.type === 3) {
        return "row-button";
      } else if (row.type === 2) {
        return "row-api";
      }
      return "";
    },

    handleResize() {
      if (this.resizeTimer) clearTimeout(this.resizeTimer);
      this.resizeTimer = setTimeout(() => {
        this.updateTableHeight();
      }, 150);
    },

    updateTableHeight() {
      const cardEl = this.$el.querySelector(".card");
      const headerEl = cardEl.querySelector(".header");

      if (cardEl && headerEl) {
        const cardHeight = cardEl.clientHeight;
        const headerHeight = headerEl.clientHeight;
        const marginBottom = 10;
        const paddingFix = 40;

        this.tableHeight =
          cardHeight - headerHeight - marginBottom - paddingFix;
      }
    },

    fetchPermissions() {
      // 1. 先收集当前树中所有节点的展开状态（按 id 记录）
      //    初始化时 permissionTree 为空，map 也是空的，
      //    回填后所有节点 expanded 都是 false，符合初始化默认折叠
      const expandedMap = {};
      const collectExpanded = (nodes) => {
        if (!nodes || !nodes.length) return;
        nodes.forEach((node) => {
          // 只记录展开的节点，折叠的不用记（默认就是折叠）
          if (node.expanded) {
            expandedMap[node.id] = true;
          }
          if (node.children && node.children.length) {
            collectExpanded(node.children);
          }
        });
      };
      collectExpanded(this.permissionTree);

      getPermissions()
        .then((res) => {
          // 2. 用 expandedMap 回填展开状态
          const initExpanded = (nodes) => {
            return nodes.map((node) => {
              const newNode = {
                ...node,
                // 之前展开过的节点保持展开；否则折叠
                expanded: !!expandedMap[node.id],
              };
              if (newNode.children && newNode.children.length) {
                newNode.children = initExpanded(newNode.children);
              }
              return newNode;
            });
          };

          this.permissionTree = initExpanded(res.data.data || []);
          // 重置版本号，触发 flatTree 重新计算
          this.treeVersion = 0;
        })
        .catch(() => {});
    },

    openForm(row = null) {
      this.currentPermission = row ? { ...row } : null;
      this.formVisible = true;
    },

    addChild(parentRow) {
      this.currentPermission = {
        parent_id: parentRow.id,
        name: "",
        code: "",
        type: 3,
        api_method: "",
        api_path: "",
        description: "",
        status: 1,
      };
      this.formVisible = true;
    },

    editRow(row) {
      this.currentPermission = { ...row };
      this.formVisible = true;
    },

    deleteRow(row) {
      this.$confirm(`确定删除权限 ${row.name} 吗？`, "提示", {
        type: "warning",
      })
        .then(() => {
          toDeletePermission(row.id)
            .then(() => {
              this.$message.success("权限删除成功");
              this.fetchPermissions();
            })
            .catch((err) => {
              this.$message.error(err.response?.data?.error || "权限删除失败");
            });
        })
        .catch(() => {});
    },

    typeLabel(type) {
      return (
        {
          1: "菜单权限",
          2: "接口权限",
          3: "按钮权限",
        }[type] || "未知"
      );
    },

    typeTag(type) {
      return (
        {
          1: "primary",
          2: "warning",
          3: "success",
        }[type] || "default"
      );
    },
  },
};
</script>

<style lang="less" scoped>
.permission-page {
  display: flex;
  flex-direction: column;
  flex: 1;
  min-height: 0;
  height: 100%;
  overflow: hidden;

  .card {
    flex: 1;
    display: flex;
    flex-direction: column;
    min-height: 0;
    background: v-bind(subBackgroundColor);
    border: none;
    transition: none !important;

    .header {
      display: flex;
      justify-content: flex-end;
      margin-bottom: 10px;
      flex-shrink: 0;
    }

    .table-wrapper {
      flex: 1;
      min-height: 0;
      overflow: auto;
      position: relative;
      border: 1px solid v-bind(border_color);

      .permission-table {
        width: 100%;
        border-collapse: collapse;
        table-layout: fixed;
        background-color: v-bind(tableBackgroundColor);
        color: v-bind(tableTextColor);
      }

      /* 固定表头 - 使用伪元素实现下边框 */
      thead {
        position: sticky;
        top: 0;
        z-index: 5;
      }

      thead::after {
        content: "";
        position: absolute;
        left: 0;
        right: 0;
        bottom: 0;
        height: 1px;
        background-color: v-bind(table_header_border_color);
        z-index: 7;
      }

      thead tr {
        background-color: v-bind(tableHeaderBackgroundColor);
        color: v-bind(tableHeaderTextColor);
        position: relative; /* 确保伪元素定位正确 */
      }

      th,
      td {
        padding: 8px 12px;
        border-bottom: 1px solid rgba(255, 255, 255, 0.06);
        white-space: nowrap;
        text-overflow: ellipsis;
        overflow: hidden;
      }

      /* 行 hover */
      tbody tr:hover td {
        background-color: v-bind(tableRowHoverBackgroundColor);
      }

      /* 树形缩进 */
      .tree-cell {
        display: flex;
        align-items: center;
        gap: 6px;
      }

      .toggle-btn {
        cursor: pointer;
        font-size: 12px;
        width: 12px;
        height: 12px;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        color: #909399;
      }

      .toggle-btn:hover {
        color: #409eff;
        transform: scale(1.1);
      }

      .toggle-placeholder {
        font-size: 12px;
        width: 12px;
        display: inline-flex;
        align-items: center;
        justify-content: center;
      }

      /* 特殊类型行的样式 - 使用主题控制的颜色 */
      .row-button td {
        background-color: v-bind(permissionButtonBgColor) !important;
      }

      .row-button:hover td {
        background-color: v-bind(permissionButtonHoverBgColor) !important;
      }

      .row-api td {
        background-color: v-bind(permissionApiBgColor) !important;
      }

      .row-api:hover td {
        background-color: v-bind(permissionApiHoverBgColor) !important;
      }

      /* 固定列 */
      .sticky-left {
        position: sticky;
        left: 0;
        z-index: 4;
        background-color: v-bind(tableBackgroundColor);
        box-shadow: 2px 0 4px rgba(0, 0, 0, 0.1);
      }

      .sticky-right {
        position: sticky;
        right: 0;
        z-index: 4;
        background-color: v-bind(tableBackgroundColor);
        box-shadow: -2px 0 4px rgba(0, 0, 0, 0.1);
      }

      /* 特殊类型行的固定列背景色 */
      .row-button .sticky-left,
      .row-button .sticky-right {
        background-color: v-bind(permissionButtonBgColor) !important;
      }

      .row-button:hover .sticky-left,
      .row-button:hover .sticky-right {
        background-color: v-bind(permissionButtonHoverBgColor) !important;
      }

      .row-api .sticky-left,
      .row-api .sticky-right {
        background-color: v-bind(permissionApiBgColor) !important;
      }

      .row-api:hover .sticky-left,
      .row-api:hover .sticky-right {
        background-color: v-bind(permissionApiHoverBgColor) !important;
      }

      /* 表头中的固定列需要有更高的 z-index */
      thead .sticky-left,
      thead .sticky-right {
        z-index: 6;
        background-color: v-bind(tableHeaderBackgroundColor);
        box-shadow: 2px 0 4px rgba(0, 0, 0, 0.1), 0 2px 4px rgba(0, 0, 0, 0.1);
      }

      /* 修复表头固定列在滚动时的样式 */
      thead .sticky-left::after,
      thead .sticky-right::after {
        content: "";
        position: absolute;
        top: 0;
        right: -4px;
        width: 4px;
        height: 100%;
        background: linear-gradient(
          90deg,
          rgba(0, 0, 0, 0.1) 0%,
          rgba(0, 0, 0, 0) 100%
        );
      }

      thead .sticky-right::after {
        right: auto;
        left: -4px;
        background: linear-gradient(
          270deg,
          rgba(0, 0, 0, 0.1) 0%,
          rgba(0, 0, 0, 0) 100%
        );
      }

      /* 列宽 */
      .col-name {
        width: 200px;
        min-width: 200px;
        text-align: left;
      }
      .col-code {
        width: 200px;
        min-width: 200px;
        text-align: left;
      }
      .col-type {
        width: 100px;
        min-width: 100px;
      }
      .col-method {
        width: 100px;
        min-width: 100px;
      }
      .col-path {
        width: 250px;
        min-width: 250px;
        text-align: left;
      }
      .col-description {
        width: 200px;
        min-width: 200px;
        text-align: left;
      }
      .col-creator {
        width: 120px;
        min-width: 120px;
      }
      .col-status {
        width: 100px;
        min-width: 100px;
      }
      .col-actions {
        width: 180px;
        min-width: 180px;
      }

      /* 修复表格滚动时的边框问题 */
      tbody tr:last-child td {
        border-bottom: none;
      }

      /* 确保固定列在滚动时不被遮挡 */
      .sticky-left,
      .sticky-right {
        position: -webkit-sticky; /* Safari 支持 */
        position: sticky;
      }

      /* Tag标签颜色适配 */
      .el-tag {
        &.el-tag--primary {
          background-color: rgba(64, 158, 255, 0.1);
          border-color: rgba(64, 158, 255, 0.2);
          color: #409eff;
        }
        &.el-tag--warning {
          background-color: rgba(230, 162, 60, 0.1);
          border-color: rgba(230, 162, 60, 0.2);
          color: #e6a23c;
        }
        &.el-tag--success {
          background-color: rgba(103, 194, 58, 0.1);
          border-color: rgba(103, 194, 58, 0.2);
          color: #67c23a;
        }
        &.el-tag--danger {
          background-color: rgba(245, 108, 108, 0.1);
          border-color: rgba(245, 108, 108, 0.2);
          color: #f56c6c;
        }
      }

      /* 美化滚动条 */
      &::-webkit-scrollbar {
        background: rgba(0, 0, 0, 0.05);
        width: 8px;
        height: 8px;
        &:vertical {
          border-left: 1px solid v-bind(border_color);
        }
      }
      /* 改变滚动条交叉区域背景 - 主题色 */
      &::-webkit-scrollbar-corner {
        background: rgba(0, 0, 0, 0.05);
        border-left: 1px solid v-bind(border_color);
        border-top: 1px solid v-bind(border_color);
      }

      &::-webkit-scrollbar-track {
        background: rgba(0, 0, 0, 0.05);
        border: 1px solid v-bind(border_color);
        border-right: none;
        border-bottom: none;
        border-left: none;
        margin-top: 35px;
      }

      &::-webkit-scrollbar-thumb {
        background: rgba(144, 147, 153, 0.3);
        transition: background 0.3s;

        &:hover {
          background: rgba(144, 147, 153, 0.5);
        }

        &:active {
          background: rgba(144, 147, 153, 0.7);
        }
      }
    }
  }
}
</style>