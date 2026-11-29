export const componentMap = {
  'Layout': () => import('@/views/Layout/Layout.vue'),
  // 概览
  'dashboard/workbench': () => import('@/views/Overview/Workbench.vue'),
  'dashboard/analysis': () => import('@/views/Overview/Dashboard.vue'),
  // 系统管理
  'system/role': () => import('@/views/System/Role.vue'),
  'system/department': () => import('@/views/System/Department.vue'),
  'system/user': () => import('@/views/System/User.vue'),
  'system/permission': () => import('@/views/System/Permission.vue'),
  'system/menu': () => import('@/views/System/MenuManagement.vue'),
  'system/forms': () => import('@/views/System/Forms.vue'),
}
