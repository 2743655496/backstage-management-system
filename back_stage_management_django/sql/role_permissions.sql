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

 Date: 29/11/2026 18:47:07
*/

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

-- ----------------------------
-- Table structure for role_permissions
-- ----------------------------
DROP TABLE IF EXISTS `role_permissions`;
CREATE TABLE `role_permissions`  (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `role_id` bigint NOT NULL,
  `permission_id` bigint NOT NULL,
  `creator_id` bigint NULL DEFAULT NULL,
  `create_time` datetime(6) NOT NULL,
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE INDEX `role_permissions_role_id_permission_id_04f77df0_uniq`(`role_id` ASC, `permission_id` ASC) USING BTREE,
  INDEX `role_permis_role_id_0ea48f_idx`(`role_id` ASC) USING BTREE,
  INDEX `role_permis_permiss_96a6c9_idx`(`permission_id` ASC) USING BTREE
) ENGINE = InnoDB AUTO_INCREMENT = 163 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_0900_ai_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of role_permissions
-- ----------------------------
INSERT INTO `role_permissions` VALUES (1, 1, 1, 1, '2025-09-11 21:52:16.000000');
INSERT INTO `role_permissions` VALUES (2, 1, 2, 1, '2025-09-11 21:52:32.000000');
INSERT INTO `role_permissions` VALUES (3, 1, 3, 1, '2025-09-11 21:52:44.000000');
INSERT INTO `role_permissions` VALUES (4, 1, 4, 1, '2025-09-11 21:52:56.000000');
INSERT INTO `role_permissions` VALUES (5, 1, 5, 1, '2025-09-11 21:53:10.000000');
INSERT INTO `role_permissions` VALUES (6, 1, 6, 1, '2025-09-11 21:53:34.000000');
INSERT INTO `role_permissions` VALUES (7, 1, 7, 1, '2025-09-11 21:53:46.000000');
INSERT INTO `role_permissions` VALUES (8, 1, 8, 1, '2025-09-11 21:54:01.000000');
INSERT INTO `role_permissions` VALUES (9, 1, 9, 1, '2025-09-13 16:38:32.000000');
INSERT INTO `role_permissions` VALUES (10, 1, 10, 1, '2025-09-13 16:38:41.000000');
INSERT INTO `role_permissions` VALUES (11, 1, 11, 1, '2025-09-17 12:12:24.000000');
INSERT INTO `role_permissions` VALUES (116, 1, 44, 1, '2026-01-01 11:53:55.000000');
INSERT INTO `role_permissions` VALUES (117, 1, 45, 1, '2026-01-01 12:00:38.000000');
INSERT INTO `role_permissions` VALUES (118, 1, 46, 1, '2026-01-01 12:01:33.000000');
INSERT INTO `role_permissions` VALUES (119, 1, 47, 1, '2026-01-01 12:04:45.000000');
INSERT INTO `role_permissions` VALUES (120, 1, 48, 1, '2026-01-01 12:08:48.000000');
INSERT INTO `role_permissions` VALUES (121, 1, 49, 1, '2026-01-01 12:12:35.000000');
INSERT INTO `role_permissions` VALUES (122, 1, 50, 1, '2026-01-01 12:49:35.000000');
INSERT INTO `role_permissions` VALUES (123, 1, 51, 1, '2026-01-01 12:51:17.000000');
INSERT INTO `role_permissions` VALUES (124, 1, 52, 1, '2026-01-01 12:52:11.000000');
INSERT INTO `role_permissions` VALUES (125, 1, 53, 1, '2026-01-01 12:53:35.000000');
INSERT INTO `role_permissions` VALUES (126, 1, 54, 1, '2026-01-01 12:55:44.000000');
INSERT INTO `role_permissions` VALUES (127, 1, 55, 1, '2026-01-01 12:56:54.000000');
INSERT INTO `role_permissions` VALUES (128, 1, 56, 1, '2026-01-01 12:57:32.000000');
INSERT INTO `role_permissions` VALUES (129, 1, 57, 1, '2026-01-01 12:57:58.000000');
INSERT INTO `role_permissions` VALUES (130, 1, 58, 1, '2026-01-01 13:00:15.000000');
INSERT INTO `role_permissions` VALUES (131, 1, 59, 1, '2026-01-01 13:00:55.000000');
INSERT INTO `role_permissions` VALUES (132, 1, 60, 1, '2026-01-01 13:01:40.000000');
INSERT INTO `role_permissions` VALUES (133, 1, 61, 1, '2026-01-01 13:02:14.000000');
INSERT INTO `role_permissions` VALUES (134, 1, 62, 1, '2026-01-01 13:03:03.000000');
INSERT INTO `role_permissions` VALUES (135, 1, 63, 1, '2026-01-01 13:04:10.000000');
INSERT INTO `role_permissions` VALUES (136, 1, 64, 1, '2026-01-01 13:04:52.000000');
INSERT INTO `role_permissions` VALUES (137, 1, 65, 1, '2026-01-01 13:05:22.000000');
INSERT INTO `role_permissions` VALUES (138, 1, 66, 1, '2026-01-01 13:06:21.000000');
INSERT INTO `role_permissions` VALUES (139, 1, 67, 1, '2026-01-01 13:07:00.000000');
INSERT INTO `role_permissions` VALUES (140, 1, 68, 1, '2026-01-01 13:07:44.000000');
INSERT INTO `role_permissions` VALUES (141, 1, 69, 1, '2026-01-01 13:08:16.000000');
INSERT INTO `role_permissions` VALUES (142, 1, 70, 1, '2026-01-01 13:09:04.000000');
INSERT INTO `role_permissions` VALUES (143, 1, 71, 1, '2026-01-01 13:09:41.000000');
INSERT INTO `role_permissions` VALUES (144, 1, 72, 1, '2026-01-01 13:10:11.000000');
INSERT INTO `role_permissions` VALUES (145, 1, 73, 1, '2026-01-01 13:10:43.000000');
INSERT INTO `role_permissions` VALUES (146, 1, 74, 1, '2026-01-01 13:11:11.000000');
INSERT INTO `role_permissions` VALUES (147, 1, 75, 1, '2026-01-01 13:11:43.000000');
INSERT INTO `role_permissions` VALUES (148, 1, 76, 1, '2026-01-01 13:12:11.000000');
INSERT INTO `role_permissions` VALUES (151, 1, 79, 1, '2026-11-19 07:09:27.034557');
INSERT INTO `role_permissions` VALUES (152, 1, 80, 1, '2026-11-23 14:04:04.228282');
INSERT INTO `role_permissions` VALUES (153, 1, 81, 1, '2026-11-23 14:04:56.778336');
INSERT INTO `role_permissions` VALUES (154, 1, 82, 1, '2026-11-23 14:05:50.807959');
INSERT INTO `role_permissions` VALUES (155, 1, 83, 1, '2026-11-24 06:05:01.037415');
INSERT INTO `role_permissions` VALUES (156, 1, 84, 1, '2026-11-24 06:30:33.297106');
INSERT INTO `role_permissions` VALUES (157, 1, 85, 1, '2026-11-24 06:34:02.432091');
INSERT INTO `role_permissions` VALUES (161, 1, 89, 1, '2026-11-24 07:43:29.918617');
INSERT INTO `role_permissions` VALUES (162, 1, 90, 1, '2026-11-24 14:34:10.974224');

SET FOREIGN_KEY_CHECKS = 1;
