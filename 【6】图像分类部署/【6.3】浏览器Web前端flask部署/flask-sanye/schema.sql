-- 三叶青 Flask Web 后端数据库表结构（纯 DDL，不含任何真实数据）
-- 适用 MySQL 8.0+ / utf8mb4；也可直接运行同目录下的 `python init_db.py` 自动建表。

CREATE TABLE IF NOT EXISTS `users` (
  `userid` INT NOT NULL AUTO_INCREMENT,
  `username` VARCHAR(100) NOT NULL,
  `password` VARCHAR(255) NOT NULL,
  `nickname` VARCHAR(100) DEFAULT NULL,
  `avatar` VARCHAR(100) DEFAULT NULL,
  `role` VARCHAR(20) NOT NULL DEFAULT 'user',
  `introduce` TEXT DEFAULT NULL,
  `createtime` VARCHAR(32) DEFAULT NULL,
  `updatetime` VARCHAR(32) DEFAULT NULL,
  PRIMARY KEY (`userid`),
  UNIQUE KEY `uk_users_username` (`username`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `photos` (
  `photos_id` INT NOT NULL AUTO_INCREMENT,
  `photos_userid` INT NOT NULL,
  `photos_type` VARCHAR(64) NOT NULL,
  `photos_name` VARCHAR(255) NOT NULL,
  `photos_hide` INT NOT NULL DEFAULT 0,
  `createtime` VARCHAR(32) DEFAULT NULL,
  PRIMARY KEY (`photos_id`),
  KEY `idx_photos_userid` (`photos_userid`),
  KEY `idx_photos_type` (`photos_type`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `ecode` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `email` VARCHAR(100) NOT NULL,
  `code` VARCHAR(32) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_ecode_email` (`email`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
