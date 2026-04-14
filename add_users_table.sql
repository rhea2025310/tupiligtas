-- Add USERS table for better authentication management
-- Run this in MySQL to create the users table

CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(80) UNIQUE NOT NULL,
    email VARCHAR(120) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('admin', 'staff') NOT NULL DEFAULT 'staff',
    full_name VARCHAR(100),
    is_active BOOLEAN DEFAULT TRUE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    last_login DATETIME NULL,
    
    INDEX idx_users_username (username),
    INDEX idx_users_email (email),
    INDEX idx_users_role (role),
    INDEX idx_users_active (is_active)
);

-- Add sender_user_id to messages table to link with users
ALTER TABLE messages 
ADD COLUMN sender_user_id INT NULL,
ADD INDEX idx_messages_sender_user (sender_user_id);

-- Insert default admin user
-- Password: admin123 (will be hashed)
INSERT INTO users (username, email, password_hash, role, full_name) 
VALUES ('admin', 'admin@tupi.gov.ph', 'hashed_password_here', 'admin', 'System Administrator');

-- Insert sample staff user
-- Password: staff123 (will be hashed)
INSERT INTO users (username, email, password_hash, role, full_name) 
VALUES ('staff1', 'staff1@tupi.gov.ph', 'hashed_password_here', 'staff', 'Staff Member 1');
