/*
 Navicat Premium Data Transfer

 Source Server         : mysql
 Source Server Type    : MySQL
 Source Server Version : 80036 (8.0.36)
 Source Host           : localhost:3306
 Source Schema         : backstage

 Target Server Type    : MySQL
 Target Server Version : 80036 (8.0.36)
 File Encoding         : 65001

 Date: 29/11/2026 18:46:48
*/

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

-- ----------------------------
-- Table structure for permissions
-- ----------------------------
DROP TABLE IF EXISTS `permissions`;
CREATE TABLE `permissions`  (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `name` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL,
  `code` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL,
  `description` longtext CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL,
  `type` smallint NOT NULL,
  `menu_id` bigint NULL DEFAULT NULL,
  `parent_id` bigint NOT NULL,
  `api_method` varchar(10) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL DEFAULT NULL,
  `api_path` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL DEFAULT NULL,
  `status` smallint NOT NULL,
  `creator_id` bigint NULL DEFAULT NULL,
  `create_time` datetime(6) NOT NULL,
  `update_time` datetime(6) NOT NULL,
  `is_deleted` smallint NOT NULL,
  PRIMARY KEY (`id`) USING BTREE,
  INDEX `permissions_code_a0a529_idx`(`code` ASC) USING BTREE,
  INDEX `permissions_type_c44994_idx`(`type` ASC) USING BTREE,
  INDEX `permissions_menu_id_8b2461_idx`(`menu_id` ASC) USING BTREE,
  INDEX `permissions_parent__2f4f43_idx`(`parent_id` ASC) USING BTREE,
  INDEX `permissions_status_f0891e_idx`(`status` ASC) USING BTREE
) ENGINE = InnoDB AUTO_INCREMENT = 91 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of permissions
-- ----------------------------
INSERT INTO `permissions` VALUES (1, '概览-页面权限', 'menu:dashboard', '概览访问权限1', 1, 1, 0, NULL, NULL, 1, 1, '2025-09-11 21:36:16.000000', '2026-01-03 11:56:36.000000', 0);
INSERT INTO `permissions` VALUES (2, '分析页-页面权限', 'menu:dashboard:analysis', '分析页访问权限', 1, 2, 1, NULL, NULL, 1, 1, '2025-09-11 21:39:30.000000', '2026-01-01 11:09:31.000000', 0);
INSERT INTO `permissions` VALUES (3, '工作台-页面权限', 'menu:dashboard:workbench', '工作台访问权限', 1, 3, 1, NULL, NULL, 1, 1, '2025-09-11 21:42:20.000000', '2026-01-01 11:09:41.000000', 0);
INSERT INTO `permissions` VALUES (4, '系统管理-页面权限', 'menu:system', '系统管理访问权限', 1, 4, 0, NULL, NULL, 1, 1, '2025-09-11 21:44:04.000000', '2025-09-11 21:44:07.000000', 0);
INSERT INTO `permissions` VALUES (5, '角色管理-页面权限', 'menu:system:role', '角色管理访问权限', 1, 5, 4, NULL, NULL, 1, 1, '2025-09-11 21:45:59.000000', '2026-01-01 11:10:49.000000', 0);
INSERT INTO `permissions` VALUES (6, '部门管理-页面权限', 'menu:system:department', '部门管理访问权限', 1, 6, 4, NULL, NULL, 1, 1, '2025-09-11 21:47:44.000000', '2026-01-01 11:10:59.000000', 0);
INSERT INTO `permissions` VALUES (7, '用户管理-页面权限', 'menu:system:user', '用户管理访问权限', 1, 7, 4, NULL, NULL, 1, 1, '2025-09-11 21:48:42.000000', '2026-01-01 11:11:10.000000', 0);
INSERT INTO `permissions` VALUES (8, '权限管理-页面权限', 'menu:system:permission', '权限管理访问权限', 1, 8, 4, NULL, NULL, 1, 1, '2025-09-11 21:49:48.000000', '2026-01-01 11:11:32.000000', 0);
INSERT INTO `permissions` VALUES (9, '新增用户按钮', 'menu:system:user:add_button', '新增用户按钮', 3, NULL, 7, NULL, NULL, 1, 1, '2025-09-13 16:21:40.000000', '2026-01-01 12:58:57.000000', 0);
INSERT INTO `permissions` VALUES (10, '删除用户按钮', 'menu:system:user:delete_button', '删除用户按钮', 3, NULL, 7, NULL, NULL, 1, 1, '2025-09-13 16:23:11.000000', '2026-01-01 12:59:25.000000', 0);
INSERT INTO `permissions` VALUES (11, '菜单管理-页面权限', 'menu:system:menu', '菜单管理访问权限', 1, 9, 4, NULL, NULL, 1, 1, '2025-09-17 12:11:16.000000', '2026-01-01 11:11:39.000000', 0);
INSERT INTO `permissions` VALUES (44, '新增角色按钮', 'menu:system:role:add_button', '新增角色按钮', 3, NULL, 5, NULL, NULL, 1, 1, '2026-01-01 11:53:55.000000', '2026-01-01 12:52:20.000000', 0);
INSERT INTO `permissions` VALUES (45, '编辑角色按钮', 'menu:system:role:update_button', '编辑角色按钮', 3, NULL, 5, NULL, NULL, 1, 1, '2026-01-01 12:00:38.000000', '2026-01-01 12:52:28.000000', 0);
INSERT INTO `permissions` VALUES (46, '删除角色按钮', 'menu:system:role:delete_button', '删除角色按钮', 3, NULL, 5, NULL, NULL, 1, 1, '2026-01-01 12:01:33.000000', '2026-01-01 12:52:34.000000', 0);
INSERT INTO `permissions` VALUES (47, '查询角色接口', 'menu:system:role:get', '角色查询', 2, NULL, 5, 'GET', '/api/system/roles/', 1, 1, '2026-01-01 12:04:45.000000', '2026-01-01 12:09:03.000000', 0);
INSERT INTO `permissions` VALUES (48, '新增角色接口', 'menu:system:role:add', '新增角色接口', 2, NULL, 44, 'POST', '/api/system/roles/', 1, 1, '2026-01-01 12:08:48.000000', '2026-01-01 12:13:52.000000', 0);
INSERT INTO `permissions` VALUES (49, '编辑角色接口', 'menu:system:role:update', '编辑角色接口', 2, NULL, 45, 'POST', '/api/system/roles/detail_update/<int:pk>/', 1, 1, '2026-01-01 12:12:35.000000', '2026-01-01 12:15:32.000000', 0);
INSERT INTO `permissions` VALUES (50, '删除角色接口', 'menu:system:role:delete', '删除角色接口', 2, NULL, 46, 'POST', '/api/system/roles/delete/<int:pk>/', 1, 1, '2026-01-01 12:49:35.000000', '2026-01-01 12:49:35.000000', 0);
INSERT INTO `permissions` VALUES (51, '新增部门按钮', 'menu:system:department:add_button', '新增部门按钮', 3, NULL, 6, NULL, NULL, 1, 1, '2026-01-01 12:51:17.000000', '2026-01-01 12:53:00.000000', 0);
INSERT INTO `permissions` VALUES (52, '编辑部门按钮', 'menu:system:department:update_button', '编辑部门按钮', 3, NULL, 6, NULL, NULL, 1, 1, '2026-01-01 12:52:11.000000', '2026-01-01 12:52:55.000000', 0);
INSERT INTO `permissions` VALUES (53, '删除部门按钮', 'menu:system:department:delete_button', '删除部门按钮', 3, NULL, 6, NULL, NULL, 1, 1, '2026-01-01 12:53:35.000000', '2026-01-01 12:53:35.000000', 0);
INSERT INTO `permissions` VALUES (54, '查询部门接口', 'menu:system:department:get', '查询部门接口', 2, NULL, 6, 'GET', '/api/system/departments/', 1, 1, '2026-01-01 12:55:44.000000', '2026-01-01 12:55:44.000000', 0);
INSERT INTO `permissions` VALUES (55, '新增部门接口', 'menu:system:department:add', '新增部门接口', 2, NULL, 51, 'POST', '/api/system/departments/create/', 1, 1, '2026-01-01 12:56:54.000000', '2026-01-01 13:14:03.000000', 0);
INSERT INTO `permissions` VALUES (56, '编辑部门接口', 'menu:system:department:update', '编辑部门接口', 2, NULL, 52, 'POST', '/api/system/departments/update/<int:dept_id>/', 1, 1, '2026-01-01 12:57:32.000000', '2026-01-01 13:14:43.000000', 0);
INSERT INTO `permissions` VALUES (57, '删除部门接口', 'menu:system:department:delete', '删除部门接口', 2, NULL, 53, 'POST', '/api/system/departments/delete/<int:dept_id>/', 1, 1, '2026-01-01 12:57:58.000000', '2026-01-01 13:15:37.000000', 0);
INSERT INTO `permissions` VALUES (58, '编辑用户按钮', 'menu:system:user:update_button', '编辑用户按钮', 3, NULL, 7, NULL, NULL, 1, 1, '2026-01-01 13:00:15.000000', '2026-01-01 13:00:15.000000', 0);
INSERT INTO `permissions` VALUES (59, '查询用户接口', 'menu:system:user:get', '查询用户接口', 2, NULL, 7, 'GET', '/api/system/users/', 1, 1, '2026-01-01 13:00:55.000000', '2026-01-01 13:17:12.000000', 0);
INSERT INTO `permissions` VALUES (60, '新增用户接口', 'menu:system:user:add', '新增用户接口', 2, NULL, 9, 'POST', '/api/system/users/', 1, 1, '2026-01-01 13:01:40.000000', '2026-01-01 13:17:44.000000', 0);
INSERT INTO `permissions` VALUES (61, '删除用户接口', 'menu:system:user:delete', '删除用户接口', 2, NULL, 10, 'POST', '/api/system/users/delete/<int:pk>/', 1, 1, '2026-01-01 13:02:14.000000', '2026-01-03 11:51:23.000000', 0);
INSERT INTO `permissions` VALUES (62, '编辑用户接口', 'menu:system:user:update', '编辑用户接口', 2, NULL, 58, 'POST', '/api/system/users/detail_update/<int:pk>/', 1, 1, '2026-01-01 13:03:03.000000', '2026-01-01 13:19:28.000000', 0);
INSERT INTO `permissions` VALUES (63, '添加权限按钮', 'menu:system:permission:add_button', '添加权限按钮', 3, NULL, 8, NULL, NULL, 1, 1, '2026-01-01 13:04:10.000000', '2026-01-01 13:04:10.000000', 0);
INSERT INTO `permissions` VALUES (64, '编辑权限按钮', 'menu:system:permission:update_button', '编辑权限按钮', 3, NULL, 8, NULL, NULL, 1, 1, '2026-01-01 13:04:52.000000', '2026-01-01 13:04:52.000000', 0);
INSERT INTO `permissions` VALUES (65, '删除权限按钮', 'menu:system:permission:delete_button', '删除权限按钮', 3, NULL, 8, NULL, NULL, 1, 1, '2026-01-01 13:05:22.000000', '2026-01-01 13:05:22.000000', 0);
INSERT INTO `permissions` VALUES (66, '查询权限接口', 'menu:system:permission:get', '查询权限接口', 2, NULL, 8, 'GET', '/api/system/permissions/', 1, 1, '2026-01-01 13:06:21.000000', '2026-01-01 13:21:31.000000', 0);
INSERT INTO `permissions` VALUES (67, '添加权限接口', 'menu:system:permission:add', '添加权限接口', 2, NULL, 63, 'POST', '/api/system/permissions/create/', 1, 1, '2026-01-01 13:07:00.000000', '2026-01-01 13:22:00.000000', 0);
INSERT INTO `permissions` VALUES (68, '编辑权限接口', 'menu:system:permission:update', '编辑权限接口', 2, NULL, 64, 'POST', '/api/system/permissions/update/<int:pk>/', 1, 1, '2026-01-01 13:07:44.000000', '2026-01-03 11:54:29.000000', 0);
INSERT INTO `permissions` VALUES (69, '删除权限接口', 'menu:system:permission:delete', '删除权限接口', 2, NULL, 65, 'POST', '/api/system/permissions/delete/<int:pk>/', 1, 1, '2026-01-01 13:08:16.000000', '2026-01-01 13:23:26.000000', 0);
INSERT INTO `permissions` VALUES (70, '添加菜单按钮', 'menu:system:menu:add_button', '添加菜单按钮', 3, NULL, 11, NULL, NULL, 1, 1, '2026-01-01 13:09:04.000000', '2026-01-01 13:09:04.000000', 0);
INSERT INTO `permissions` VALUES (71, '编辑菜单按钮', 'menu:system:menu:update_button', '编辑菜单按钮', 3, NULL, 11, NULL, NULL, 1, 1, '2026-01-01 13:09:41.000000', '2026-01-01 13:09:41.000000', 0);
INSERT INTO `permissions` VALUES (72, '删除菜单按钮', 'menu:system:menu:delete_button', '删除菜单按钮', 3, NULL, 11, NULL, NULL, 1, 1, '2026-01-01 13:10:11.000000', '2026-01-01 13:10:11.000000', 0);
INSERT INTO `permissions` VALUES (73, '查询菜单接口', 'menu:system:menu:get', '查询菜单接口', 2, NULL, 11, 'GET', '/api/system/menus/', 1, 1, '2026-01-01 13:10:43.000000', '2026-01-01 13:25:06.000000', 0);
INSERT INTO `permissions` VALUES (74, '添加菜单接口', 'menu:system:menu:add', '添加菜单接口', 2, NULL, 70, 'POST', '/api/system/menus/create/', 1, 1, '2026-01-01 13:11:11.000000', '2026-01-01 13:25:32.000000', 0);
INSERT INTO `permissions` VALUES (75, '编辑菜单接口', 'menu:system:menu:update', '编辑菜单接口', 2, NULL, 71, 'POST', '/api/system/menus/update/<int:menu_id>/', 1, 1, '2026-01-01 13:11:43.000000', '2026-01-01 13:26:21.000000', 0);
INSERT INTO `permissions` VALUES (76, '删除菜单接口', 'menu:system:menu:delete', '删除菜单接口', 2, NULL, 72, 'POST', '/api/system/menus/delete/<int:menu_id>/', 1, 1, '2026-01-01 13:12:11.000000', '2026-01-01 13:27:27.000000', 0);
INSERT INTO `permissions` VALUES (79, '表单管理-页面权限', 'menu:system/forms', '表单管理访问权限', 1, 12, 4, NULL, NULL, 1, 1, '2026-11-19 07:09:27.026948', '2026-11-19 07:09:27.026948', 0);
INSERT INTO `permissions` VALUES (80, '添加表单按钮', 'menu:system:form:add_button', '添加表单按钮', 3, NULL, 79, NULL, NULL, 1, 1, '2026-11-23 14:04:04.219870', '2026-11-23 14:04:04.219870', 0);
INSERT INTO `permissions` VALUES (81, '编辑表单按钮', 'menu:system:form:update_button', '编辑表单按钮', 3, NULL, 79, NULL, NULL, 1, 1, '2026-11-23 14:04:56.773434', '2026-11-23 14:04:56.773434', 0);
INSERT INTO `permissions` VALUES (82, '删除表单按钮', 'menu:system:form:delete_button', '删除表单按钮', 3, NULL, 79, NULL, NULL, 1, 1, '2026-11-23 14:05:50.803829', '2026-11-23 14:05:50.803829', 0);
INSERT INTO `permissions` VALUES (83, '查询表单接口', 'menu:system:form:get', '表单查询', 2, NULL, 79, 'GET', '/api/system/forms/', 1, 1, '2026-11-24 06:05:01.002195', '2026-11-24 06:05:01.002195', 0);
INSERT INTO `permissions` VALUES (84, '新增表单接口', 'menu:system:form:add', '新增表单接口', 2, NULL, 80, 'POST', '/api/system/forms/', 1, 1, '2026-11-24 06:30:33.297106', '2026-11-24 06:46:54.120210', 0);
INSERT INTO `permissions` VALUES (85, '编辑表单接口', 'menu:system:form:update', '编辑表单接口', 2, NULL, 81, 'POST', '/api/system/forms/<int:pk>/', 1, 1, '2026-11-24 06:34:02.428605', '2026-11-24 06:34:02.428605', 0);
INSERT INTO `permissions` VALUES (89, '菜单code唯一验证', 'menu:system:form:check_code', '新增和修改，表单标识唯一验证', 2, NULL, 11, 'GET', '/api/system/forms/check_code/', 1, 1, '2026-11-24 07:43:29.913255', '2026-11-24 07:43:29.913255', 0);
INSERT INTO `permissions` VALUES (90, '删除表单接口', 'menu:system:form:delete', '删除表单接口', 2, NULL, 82, 'POST', '/api/system/forms/<int:pk>/delete/', 1, 1, '2026-11-24 14:34:10.968171', '2026-11-24 14:37:51.282921', 0);

SET FOREIGN_KEY_CHECKS = 1;
