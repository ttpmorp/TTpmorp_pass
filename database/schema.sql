-- ArcVault - Schema MySQL
-- Migracao a partir do banco "faccpass":
--   RENAME DATABASE faccpass TO arcvault;
--   ou CREATE DATABASE arcvault; USE arcvault; e recrie as tabelas abaixo.

CREATE DATABASE IF NOT EXISTS arcvault CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE arcvault;

CREATE TABLE sectors (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_name (name)
) ENGINE=InnoDB;

CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(100) NOT NULL UNIQUE,
    email VARCHAR(255) NOT NULL UNIQUE,
    sector_id INT,
    role VARCHAR(50) DEFAULT 'viewer',
    password_hash VARCHAR(255),
    is_active BOOLEAN DEFAULT TRUE,
    must_change_password BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP NULL,
    FOREIGN KEY (sector_id) REFERENCES sectors(id) ON DELETE SET NULL,
    INDEX idx_username (username),
    INDEX idx_email (email),
    INDEX idx_sector_id (sector_id)
) ENGINE=InnoDB;

CREATE TABLE passwords (
    id INT AUTO_INCREMENT PRIMARY KEY,
    sector_id INT NOT NULL,
    site_name VARCHAR(255) NOT NULL,
    site_url VARCHAR(500),
    site_domain VARCHAR(255),
    username_credential VARCHAR(255),
    encrypted_password TEXT NOT NULL,
    iv VARCHAR(255) NOT NULL,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (sector_id) REFERENCES sectors(id) ON DELETE CASCADE,
    INDEX idx_sector_id (sector_id),
    INDEX idx_site_domain (site_domain)
) ENGINE=InnoDB;

CREATE TABLE sessions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    token_hash VARCHAR(255) NOT NULL UNIQUE,
    ip_address VARCHAR(45),
    user_agent TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_token_hash (token_hash),
    INDEX idx_user_id (user_id),
    INDEX idx_expires_at (expires_at)
) ENGINE=InnoDB;

CREATE TABLE audit_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    password_id INT,
    action VARCHAR(50) NOT NULL,
    ip_address VARCHAR(45),
    user_agent TEXT,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    details TEXT,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (password_id) REFERENCES passwords(id) ON DELETE SET NULL,
    INDEX idx_user_id (user_id),
    INDEX idx_password_id (password_id),
    INDEX idx_action (action),
    INDEX idx_timestamp (timestamp)
) ENGINE=InnoDB;

CREATE TABLE user_sector_access (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    sector_id INT NOT NULL,
    granted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (sector_id) REFERENCES sectors(id) ON DELETE CASCADE,
    UNIQUE KEY uk_user_sector (user_id, sector_id),
    INDEX idx_user_id (user_id),
    INDEX idx_sector_id (sector_id)
) ENGINE=InnoDB;

INSERT INTO sectors (name, description) VALUES ('TI', 'Tecnologia da Informação');
INSERT INTO users (username, email, sector_id, role, must_change_password)
VALUES ('admin', 'admin@empresa.com', 1, 'superadmin', TRUE);
INSERT INTO users (username, email, sector_id, role, must_change_password)
VALUES ('suporte', 'suporte@empresa.com', 1, 'mestre', TRUE);
