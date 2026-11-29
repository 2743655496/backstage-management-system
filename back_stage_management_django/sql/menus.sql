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

 Date: 29/11/2026 18:46:23
*/

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

-- ----------------------------
-- Table structure for menus
-- ----------------------------
DROP TABLE IF EXISTS `menus`;
CREATE TABLE `menus`  (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `parent_id` bigint NOT NULL,
  `name` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL,
  `icon` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL DEFAULT NULL,
  `path` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL DEFAULT NULL,
  `component` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NULL DEFAULT NULL,
  `sort` int NOT NULL,
  `visible` smallint NOT NULL,
  `status` smallint NOT NULL,
  `creator_id` bigint NULL DEFAULT NULL,
  `create_time` datetime(6) NOT NULL,
  `update_time` datetime(6) NOT NULL,
  `is_deleted` smallint NOT NULL,
  PRIMARY KEY (`id`) USING BTREE,
  INDEX `menus_parent__faca14_idx`(`parent_id` ASC) USING BTREE,
  INDEX `menus_sort_0edfa9_idx`(`sort` ASC) USING BTREE,
  INDEX `menus_status_90af8b_idx`(`status` ASC) USING BTREE
) ENGINE = InnoDB AUTO_INCREMENT = 15 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci ROW_FORMAT = DYNAMIC;

-- ----------------------------
-- Records of menus
-- ----------------------------
INSERT INTO `menus` VALUES (1, 0, '概览', 'el-icon-menu', '/dashboard', 'Layout', 0, 1, 1, 1, '2025-09-11 21:01:14.000000', '2025-09-11 21:01:16.000000', 0);
INSERT INTO `menus` VALUES (2, 1, '分析页', 'el-icon-s-data', '/dashboard/analysis', 'dashboard/analysis', 0, 1, 1, 1, '2025-09-11 21:14:50.000000', '2025-09-11 21:14:55.000000', 0);
INSERT INTO `menus` VALUES (3, 1, '工作台', 'el-icon-s-cooperation', '/dashboard/workbench', 'dashboard/workbench', 1, 1, 1, 1, '2025-09-11 21:15:47.000000', '2025-09-11 21:15:50.000000', 0);
INSERT INTO `menus` VALUES (4, 0, '系统管理', 'el-icon-setting', '/system', 'Layout', 1, 1, 1, 1, '2025-09-11 21:16:33.000000', '2025-09-11 21:16:36.000000', 0);
INSERT INTO `menus` VALUES (5, 4, '角色管理', 'el-icon-user-solid', '/system/role', 'system/role', 0, 1, 1, 1, '2025-09-11 21:18:47.000000', '2025-09-11 21:18:49.000000', 0);
INSERT INTO `menus` VALUES (6, 4, '部门管理', 'el-icon-s-platform', '/system/department', 'system/department', 1, 1, 1, 1, '2025-09-11 21:19:37.000000', '2025-09-11 21:19:40.000000', 0);
INSERT INTO `menus` VALUES (7, 4, '用户管理', 'el-icon-user', '/system/user', 'system/user', 2, 1, 1, 1, '2025-09-11 21:20:27.000000', '2025-09-11 21:20:30.000000', 0);
INSERT INTO `menus` VALUES (8, 4, '权限管理', 'el-icon-s-grid', '/system/permission', 'system/permission', 3, 1, 1, 1, '2025-09-11 21:21:14.000000', '2025-09-11 21:21:19.000000', 0);
INSERT INTO `menus` VALUES (9, 4, '菜单管理', 'iconfont icon-caidanguanli', '/system/menu', 'system/menu', 4, 1, 1, 1, '2025-09-17 12:09:53.000000', '2025-09-17 12:09:57.000000', 0);
INSERT INTO `menus` VALUES (12, 4, '表单管理', 'el-icon-tickets', '/system/forms', 'system/forms', 5, 1, 1, 1, '2026-11-19 07:09:27.026948', '2026-11-19 07:09:27.026948', 0);

SET FOREIGN_KEY_CHECKS = 1;
