<template>
  <div class="form-page">
    <!-- 搜索区域 -->
    <div class="search-section" v-show="showSearchArea">
      <el-card class="search-card">
        <div class="large-screen-layout" v-show="!isSmallScreen">
          <el-row :gutter="20">
            <el-col :span="16" class="form-item">
              <span class="label">表单名称:</span>
              <el-input
                v-model="searchForm.name"
                placeholder="请输入表单名称"
                clearable
                size="small"
                class="input-field"
              />
            </el-col>
            <el-col :span="8" class="form-item actions-col">
              <div class="search-actions-wrapper">
                <el-button
                  type="primary"
                  icon="el-icon-search"
                  size="small"
                  @click="handleSearch"
                  >搜索</el-button
                >
                <el-button
                  icon="el-icon-refresh"
                  size="small"
                  @click="resetSearch"
                  >重置</el-button
                >
              </div>
            </el-col>
          </el-row>
        </div>

        <!-- 屏幕 < 768px 时的布局 -->
        <div class="small-screen-layout" v-show="isSmallScreen">
          <el-row :gutter="20">
            <el-col :span="24" class="form-item">
              <span class="label">表单名称:</span>
              <el-input
                v-model="searchForm.name"
                placeholder="请输入表单名称"
                clearable
                size="small"
                class="input-field"
              />
            </el-col>
          </el-row>
          <el-row :gutter="20">
            <el-col :span="24" class="form-item actions-col">
              <div class="search-actions-wrapper">
                <el-button
                  type="primary"
                  icon="el-icon-search"
                  size="small"
                  @click="handleSearch"
                  >搜索</el-button
                >
                <el-button
                  icon="el-icon-refresh"
                  size="small"
                  @click="resetSearch"
                  >重置</el-button
                >
              </div>
            </el-col>
          </el-row>
        </div>
      </el-card>
    </div>

    <!-- 表格展示区域 -->
    <div class="table-section">
      <el-card class="card">
        <div class="header">
          <el-button
            v-permission="['menu:system:form:add']"
            type="primary"
            icon="el-icon-plus"
            @click="openForm()"
            size="medium"
            >新增表单</el-button
          >
          <el-button
            circle
            :type="showSearchArea ? 'primary' : ''"
            icon="el-icon-search"
            @click="toggleSearchArea"
            size="medium"
            class="search-toggle-btn"
          />
        </div>

        <div class="table-wrapper" :style="{ height: tableHeight + 'px' }">
          <table class="role-table">
            <thead>
              <tr>
                <th class="sticky-left col-name">表单名称</th>
                <th class="col-id">表单标识</th>
                <th class="col-creator">创建人</th>
                <th class="col-status">状态</th>
                <th class="col-schema">表单结构</th>
                <th class="col-description">描述</th>
                <th class="col-time">创建时间</th>
                <th class="sticky-right col-actions">操作</th>
              </tr>
            </thead>

            <tbody>
              <template v-for="row in roleList">
                <tr :key="row.id" :class="rowStatusClass(row)">
                  <td class="sticky-left col-name">{{ row.name }}</td>
                  <td class="col-id">{{ row.code }}</td>
                  <td class="col-creator" align="center">
                    {{ row.creator_name || "-" }}
                  </td>
                  <td class="col-status" align="center">
                    <el-tag :type="row.status === 1 ? 'success' : 'danger'">
                      {{ row.status === 1 ? "启用" : "禁用" }}
                    </el-tag>
                  </td>
                  <td class="col-schema">{{ row.schema || "-" }}</td>
                  <td class="col-description">{{ row.description || "-" }}</td>
                  <td class="col-time">
                    {{ formatDateTime(row.create_time) }}
                  </td>

                  <td class="sticky-right col-actions" align="center">
                    <el-button
                      v-permission="['menu:system:form:update_button']"
                      type="text"
                      size="small"
                      @click="editRow(row)"
                      style="color: #67c23a"
                    >
                      编辑
                    </el-button>
                    <el-button
                      v-permission="['menu:system:form:delete_button']"
                      type="text"
                      size="small"
                      style="color: red"
                      @click="deleteRow(row)"
                    >
                      删除
                    </el-button>
                    <span
                      class="no-permission-tag"
                      v-permission="{
                        mode: 'not',
                        codes: [
                          'menu:system:form:delete_button',
                          'menu:system:form:update_button',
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

        <my-pagination
          :total="pagination.total"
          :pageSize="pagination.pageSize"
          :currentPage="pagination.currentPage"
          @changePageNum="handlePageChange"
        />
      </el-card>
    </div>

    <forms-form
      :outer_visible.sync="formVisible"
      :form-id="currentFormId"
      @refresh="fetchForms"
    />
  </div>
</template>

<script>
import FormsForm from "@/components/System/FormsForm.vue";
import MyPagination from "@/components/MyPagination.vue";
import { getForms, toDeleteForm } from "@/api/modules/System/form";
import { TimeFormatter } from "@/utils/timeFormatter";
import { mapGetters } from "vuex";

export default {
  components: {
    FormsForm,
    MyPagination,
  },

  computed: {
    ...mapGetters("LightModule", [
      "textColor",
      "subBackgroundColor",
      "tableBackgroundColor",
      "tableTextColor",
      "tableHeaderBackgroundColor",
      "tableHeaderTextColor",
      "tableRowHoverBackgroundColor",
      "border_color",
      "table_header_border_color",
    ]),
  },

  data() {
    return {
      tableHeight: 500,
      showSearchArea: true,
      isSmallScreen: false,

      searchForm: {
        name: "",
      },
      roleList: [],
      formVisible: false,
      currentFormId: null,
      screenResizeTimer: null,
      resizeTimer: null,
      pagination: {
        total: 0,
        pageSize: 10,
        currentPage: 1,
      },
    };
  },

  created() {
    this.fetchForms();
    this.checkScreenSize();
  },

  mounted() {
    this.$nextTick(() => {
      this.updateTableHeight();
      window.addEventListener("resize", this.handleResize);
      window.addEventListener("resize", this.handleScreenResize);
    });
  },

  beforeDestroy() {
    window.removeEventListener("resize", this.handleResize);
    window.removeEventListener("resize", this.handleScreenResize);
    if (this.screenResizeTimer) clearTimeout(this.screenResizeTimer);
    if (this.resizeTimer) clearTimeout(this.resizeTimer);
  },

  methods: {
  rowStatusClass(row) {
    return row.status === 0 ? "row-disabled" : "";
  },

  toggleSearchArea() {
    this.showSearchArea = !this.showSearchArea;
    this.$nextTick(() => {
      setTimeout(() => this.updateTableHeight(), 50);
    });
    // 删掉 this.fetchForms()：切换显隐不需要重新拉数据
  },

  formatDateTime(time) {
    if (!time) return "";
    return TimeFormatter.formatFull(time, { useUTC: true });
  },

  checkScreenSize() {
    this.isSmallScreen = window.innerWidth < 768;
  },
  handleScreenResize() {
    if (this.screenResizeTimer) clearTimeout(this.screenResizeTimer);
    this.screenResizeTimer = setTimeout(() => {
      this.checkScreenSize();
      this.$nextTick(() => this.updateTableHeight());
    }, 150);
  },

  handleResize() {
    if (this.resizeTimer) clearTimeout(this.resizeTimer);
    this.resizeTimer = setTimeout(() => this.updateTableHeight(), 150);
  },

  updateTableHeight() {
    const cardEl = this.$el.querySelector(".card");
    const headerEl = cardEl.querySelector(".header");
    if (cardEl && headerEl) {
      const cardHeight = cardEl.clientHeight;
      const headerHeight = headerEl.clientHeight;
      const marginBottom = 10;
      const paddingFix = 40;
      const paginationHeight = 50;
      this.tableHeight =
        cardHeight - headerHeight - marginBottom - paddingFix - paginationHeight;
    }
  },

  handleSearch() {
    this.pagination.currentPage = 1;
    this.fetchForms();
  },

  async fetchForms() {
    try {
      const params = {
        page: this.pagination.currentPage,
        page_size: this.pagination.pageSize,
      };
      const name = (this.searchForm.name || "").trim();
      if (name) {
        params.name = name;
      }

      const res = await getForms(params);

      if (res.data && res.data.success) {
        this.roleList = res.data.data.results || [];
        this.pagination.total = res.data.data.count || 0;
      } else {
        throw new Error(res.data?.message || "获取数据失败");
      }
    } catch (error) {
    }
  },

  resetSearch() {
    this.searchForm.name = "";
    this.pagination.currentPage = 1;
    this.fetchForms();
  },

  handlePageChange(page) {
    this.pagination.currentPage = page;
    this.fetchForms();
  },

  openForm() {
    this.currentFormId = null;
    this.formVisible = true;
  },

  editRow(row) {
    this.currentFormId = row.id;
    this.formVisible = true;
  },

  async deleteRow(row) {
    try {
      await this.$confirm(`确定删除表单 ${row.name} 吗？`, "提示", {
        type: "warning",
      });
      await toDeleteForm(row.id);
      this.$message.success("表单删除成功");
      this.fetchForms();
    } catch (error) {
      if (error !== "cancel" && !error.__handled) {
        this.$message.error(error.response?.data?.error || "表单删除失败");
      }
    }
  },
},
};
</script>

<style lang="less" scoped>
.form-page {
  display: flex;
  flex-direction: column;
  flex: 1;
  min-height: 0;
  height: 100%;
  overflow: hidden;

  .search-section {
    margin-bottom: 20px;
    flex-shrink: 0;
    .search-card {
      background: v-bind(subBackgroundColor);
      border: none;
      transition: none !important;
      .form-item .label {
        flex-shrink: 0;
        font-size: 14px;
        color: v-bind(textColor);
        line-height: 32px;
        width: 80px;
        text-align: right;
        padding-right: 12px;
      }
    }

    ::v-deep .el-card .el-card__body {
      padding: 20px;
      margin-bottom: -20px;
    }

    .form-item {
      display: flex;
      align-items: center;
      margin-bottom: 16px;

      .label {
        flex-shrink: 0;
        font-size: 14px;
        color: #606266;
        line-height: 32px;
        width: 80px;
        text-align: right;
        padding-right: 12px;
      }

      .input-field {
        flex: 1;
        min-width: 0;
        max-width: 365.06px;
      }
    }

    .actions-col {
      display: flex;
      justify-content: flex-end;
      align-items: center;

      .search-actions-wrapper {
        display: flex;
        align-items: center;
        gap: 8px;
      }
    }
  }

  .table-section {
    flex: 1;
    display: flex;
    flex-direction: column;
    min-height: 0;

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
        align-items: center;
        gap: 10px;
      }

      .table-wrapper {
        flex: 1;
        min-height: 0;
        overflow: auto;
        position: relative;
        border: 1px solid v-bind(border_color);

        .role-table {
          width: 100%;
          border-collapse: collapse;
          table-layout: fixed;
          background-color: v-bind(tableBackgroundColor);
          color: v-bind(tableTextColor);
        }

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
          position: relative;
        }

        th,
        td {
          padding: 8px 12px;
          border-bottom: 1px solid rgba(255, 255, 255, 0.06);
          white-space: nowrap;
          text-overflow: ellipsis;
          overflow: hidden;
        }

        tbody tr:hover td {
          background-color: v-bind(tableRowHoverBackgroundColor);
        }

        .row-disabled td {
          background-color: rgba(245, 108, 108, 0.05) !important;
          color: #f56c6c !important;
        }
        .row-disabled:hover td {
          background-color: rgba(245, 108, 108, 0.15) !important;
        }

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

        .row-disabled .sticky-left,
        .row-disabled .sticky-right {
          background-color: v-bind(tableBackgroundColor) !important;
          box-shadow: inset 0 0 0 100px rgba(245, 108, 108, 0.05);
        }
        .row-disabled:hover .sticky-left,
        .row-disabled:hover .sticky-right {
          background-color: v-bind(tableBackgroundColor) !important;
          box-shadow: inset 0 0 0 100px rgba(245, 108, 108, 0.15);
        }

        thead .sticky-left,
        thead .sticky-right {
          z-index: 6;
          background-color: v-bind(tableHeaderBackgroundColor);
          box-shadow: 2px 0 4px rgba(0, 0, 0, 0.1), 0 2px 4px rgba(0, 0, 0, 0.1);
        }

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

        .col-name {
          width: 200px;
          min-width: 200px;
          text-align: center;
        }
        .col-id {
          width: 100px;
          min-width: 100px;
          text-align: center;
        }
        .col-creator {
          width: 120px;
          min-width: 120px;
        }
        .col-status {
          width: 100px;
          min-width: 100px;
        }
        .col-schema {
          width: 360px;
          min-width: 360px;
          text-align: left;
        }
        .col-description {
          width: 360px;
          min-width: 360px;
          text-align: left;
        }
        .col-time {
          width: 180px;
          min-width: 180px;
          text-align: center;
        }
        .col-actions {
          width: 180px;
          min-width: 180px;
        }

        tbody tr:last-child td {
          border-bottom: none;
        }

        .sticky-left,
        .sticky-right {
          position: -webkit-sticky;
          position: sticky;
        }

        .el-tag {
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

        &::-webkit-scrollbar {
          background: rgba(0, 0, 0, 0.05);
          width: 8px;
          height: 8px;
          &:vertical {
            border-left: 1px solid v-bind(border_color);
          }
        }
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
}
</style>