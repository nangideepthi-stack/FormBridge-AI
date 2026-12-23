CREATE DATABASE IF NOT EXISTS formbridge_ai CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE formbridge_ai;

-- SQLAlchemy creates these tables automatically at FastAPI startup.
-- This file documents the intended MySQL schema and can be used for manual setup.
CREATE TABLE IF NOT EXISTS users (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(120) NOT NULL,
  email VARCHAR(255) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  preferred_language VARCHAR(10) NOT NULL DEFAULT 'en',
  created_at DATETIME NOT NULL,
  updated_at DATETIME NOT NULL
) ENGINE=InnoDB;
