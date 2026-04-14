-- Ligtas Tupi Community Issue Monitoring System Database Schema
-- MySQL Database Schema

-- Create database
CREATE DATABASE IF NOT EXISTS tupi_lgu CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE tupi_lgu;

-- Reports table
CREATE TABLE IF NOT EXISTS reports (
  id INT AUTO_INCREMENT PRIMARY KEY,
  tracking_id VARCHAR(20) NOT NULL UNIQUE,
  description TEXT NOT NULL,
  category ENUM('Flood', 'Accident', 'Fire', 'Medical', 'Crime', 'Other') NOT NULL,
  department ENUM('MDRRMO', 'PNP', 'BFP', 'Health Office', 'Engineering') NOT NULL,
  ai_confidence DECIMAL(5,2) NULL COMMENT 'AI confidence score (0-100)',
  barangay VARCHAR(120) NOT NULL,
  street VARCHAR(255) NULL,
  latitude DECIMAL(10,7) NOT NULL,
  longitude DECIMAL(10,7) NOT NULL,
  status ENUM('Pending', 'In Progress', 'Resolved', 'Escalated') NOT NULL DEFAULT 'Pending',
  priority ENUM('Low', 'Medium', 'High', 'Urgent') NOT NULL DEFAULT 'Medium',
  expected_resolution_time DATETIME NULL COMMENT 'When issue should be resolved',
  actual_resolution_time DATETIME NULL COMMENT 'When issue was actually resolved',
  image_path VARCHAR(255) NULL,
  citizen_email VARCHAR(120) NOT NULL,
  citizen_name VARCHAR(100) NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  
  INDEX idx_tracking_id (tracking_id),
  INDEX idx_status (status),
  INDEX idx_category (category),
  INDEX idx_created_at (created_at),
  INDEX idx_expected_resolution (expected_resolution_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Messages table
CREATE TABLE IF NOT EXISTS messages (
  id INT AUTO_INCREMENT PRIMARY KEY,
  report_id INT NOT NULL,
  sender_type ENUM('citizen', 'admin') NOT NULL,
  sender_name VARCHAR(100) NOT NULL,
  sender_email VARCHAR(120) NULL,
  message TEXT NOT NULL,
  timestamp DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  
  FOREIGN KEY (report_id) REFERENCES reports(id) ON DELETE CASCADE,
  INDEX idx_report_id (report_id),
  INDEX idx_timestamp (timestamp)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Escalation Logs table
CREATE TABLE IF NOT EXISTS escalation_logs (
  id INT AUTO_INCREMENT PRIMARY KEY,
  report_id INT NOT NULL,
  escalated_by VARCHAR(100) NOT NULL,
  reason TEXT NOT NULL,
  escalated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  
  FOREIGN KEY (report_id) REFERENCES reports(id) ON DELETE CASCADE,
  INDEX idx_report_id (report_id),
  INDEX idx_escalated_at (escalated_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Notifications table
CREATE TABLE IF NOT EXISTS notifications (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_type ENUM('admin', 'citizen') NOT NULL,
  user_email VARCHAR(120) NULL COMMENT 'Specific citizen email (null for all admins)',
  report_id INT NULL,
  title VARCHAR(200) NOT NULL,
  message TEXT NOT NULL,
  notification_type ENUM('new_report', 'status_update', 'new_message', 'escalation') NOT NULL,
  is_read BOOLEAN DEFAULT FALSE NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  
  FOREIGN KEY (report_id) REFERENCES reports(id) ON DELETE CASCADE,
  INDEX idx_user_type (user_type),
  INDEX idx_user_email (user_email),
  INDEX idx_is_read (is_read),
  INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Insert sample data for testing
INSERT INTO reports (
  tracking_id, description, category, department, barangay, latitude, longitude, 
  citizen_email, citizen_name, priority, expected_resolution_time
) VALUES 
('TUPI-20240322-A1B2', 'Major flooding in Poblacion area after heavy rainfall, streets are impassable', 'Flood', 'MDRRMO', 'Poblacion', 6.5041, 124.8466, 'citizen@example.com', 'Juan Santos', 'High', DATE_ADD(NOW(), INTERVAL 12 HOUR)),
('TUPI-20240322-C3D4', 'Fire incident at commercial building downtown', 'Fire', 'BFP', 'Poblacion', 6.5050, 124.8470, 'resident@example.com', 'Maria Reyes', 'Urgent', DATE_ADD(NOW(), INTERVAL 2 HOUR)),
('TUPI-20240322-E5F6', 'Medical emergency at school, student needs immediate attention', 'Medical', 'Health Office', 'Kablon', 6.5120, 124.8500, 'parent@example.com', 'Roberto Cruz', 'Urgent', DATE_ADD(NOW(), INTERVAL 4 HOUR)),
('TUPI-20240322-G7H8', 'Traffic accident on national highway, vehicles collided', 'Accident', 'PNP', 'Miasong', 6.5180, 124.8520, 'driver@example.com', 'Elena Garcia', 'High', DATE_ADD(NOW(), INTERVAL 8 HOUR)),
('TUPI-20240322-I9J0', 'Suspicious activity near market area, need police investigation', 'Crime', 'PNP', 'Tanan', 6.5250, 124.8550, 'concerned@example.com', 'Antonio Santos', 'Medium', DATE_ADD(NOW(), INTERVAL 6 HOUR));

-- Insert sample messages
INSERT INTO messages (report_id, sender_type, sender_name, message) VALUES
(1, 'citizen', 'Juan Santos', 'The flooding is getting worse, please send help immediately'),
(1, 'admin', 'MDRRMO Team', 'We are dispatching a team to your location. Please stay safe.'),
(2, 'citizen', 'Maria Reyes', 'People are trapped inside the building!'),
(2, 'admin', 'BFP Response', 'Fire trucks are on the way. Please evacuate the area.'),
(3, 'citizen', 'Roberto Cruz', 'Student is unconscious and not breathing'),
(3, 'admin', 'Health Office', 'Ambulance dispatched. Please perform CPR if trained.');

-- Display summary
SELECT 
  'Database Setup Complete' as status,
  COUNT(*) as total_reports,
  SUM(CASE WHEN status = 'Pending' THEN 1 ELSE 0 END) as pending,
  SUM(CASE WHEN status = 'In Progress' THEN 1 ELSE 0 END) as in_progress,
  SUM(CASE WHEN status = 'Resolved' THEN 1 ELSE 0 END) as resolved,
  SUM(CASE WHEN status = 'Escalated' THEN 1 ELSE 0 END) as escalated
FROM reports;
