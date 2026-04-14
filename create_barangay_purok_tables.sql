-- Create normalized barangay and purok tables for Tupi
-- Run this in MySQL to create the proper structure

USE tupi_lgu;

-- Create barangays table
CREATE TABLE IF NOT EXISTS barangays (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) UNIQUE NOT NULL,
    type ENUM('urban', 'rural') NOT NULL,
    zone ENUM('northern', 'western', 'central', 'eastern', 'southern') NOT NULL,
    population INT DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    
    INDEX idx_barangay_name (name),
    INDEX idx_barangay_type (type),
    INDEX idx_barangay_zone (zone)
);

-- Create puroks table
CREATE TABLE IF NOT EXISTS puroks (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    barangay_id INT NOT NULL,
    type ENUM('purok', 'sitio', 'street') NOT NULL DEFAULT 'purok',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (barangay_id) REFERENCES barangays(id) ON DELETE CASCADE,
    INDEX idx_purok_barangay (barangay_id),
    INDEX idx_purok_name (name),
    UNIQUE KEY unique_purok (barangay_id, name)
);

-- Insert all barangays of Tupi
INSERT INTO barangays (name, type, zone, population) VALUES
('Acmonan', 'urban', 'central', 4482),
('Bololmala', 'rural', 'western', 2156),
('Bunao', 'urban', 'central', 3847),
('Cebuano', 'rural', 'eastern', 2934),
('Crossing Rubber', 'urban', 'central', 3244),
('Juan-Loreto Tamayo', 'rural', 'eastern', 2789),
('Kablon', 'rural', 'western', 3123),
('Kalkam', 'rural', 'western', 2678),
('Linan', 'rural', 'southern', 2456),
('Lunen', 'rural', 'eastern', 2890),
('Miasong', 'rural', 'eastern', 2345),
('Palian', 'rural', 'northern', 3234),
('Polonuling', 'urban', 'eastern', 4567),
('Poblacion', 'urban', 'central', 8901),
('Simbo', 'rural', 'southern', 1987),
('Tubeng', 'rural', 'northern', 2789)
ON DUPLICATE KEY UPDATE population=VALUES(population);

-- Insert puroks for each barangay
-- Acmonan
INSERT INTO puroks (name, barangay_id, type) VALUES
('National Highway', (SELECT id FROM barangays WHERE name = 'Acmonan'), 'street'),
('Purok 1', (SELECT id FROM barangays WHERE name = 'Acmonan'), 'purok'),
('Purok 2', (SELECT id FROM barangays WHERE name = 'Acmonan'), 'purok'),
('Purok 3', (SELECT id FROM barangays WHERE name = 'Acmonan'), 'purok'),
('Sitio Kapatagan', (SELECT id FROM barangays WHERE name = 'Acmonan'), 'sitio');

-- Bololmala
INSERT INTO puroks (name, barangay_id, type) VALUES
('Purok Masigla', (SELECT id FROM barangays WHERE name = 'Bololmala'), 'purok'),
('Purok Maunlad', (SELECT id FROM barangays WHERE name = 'Bololmala'), 'purok'),
('Purok Pag-asa', (SELECT id FROM barangays WHERE name = 'Bololmala'), 'purok'),
('Sitio Lambing', (SELECT id FROM barangays WHERE name = 'Bololmala'), 'sitio');

-- Bunao
INSERT INTO puroks (name, barangay_id, type) VALUES
('Purok Bagong Silang', (SELECT id FROM barangays WHERE name = 'Bunao'), 'purok'),
('Purok San Isidro', (SELECT id FROM barangays WHERE name = 'Bunao'), 'purok'),
('Purok San Roque', (SELECT id FROM barangays WHERE name = 'Bunao'), 'purok'),
('National Highway', (SELECT id FROM barangays WHERE name = 'Bunao'), 'street');

-- Cebuano
INSERT INTO puroks (name, barangay_id, type) VALUES
('Purok 1', (SELECT id FROM barangays WHERE name = 'Cebuano'), 'purok'),
('Purok 2', (SELECT id FROM barangays WHERE name = 'Cebuano'), 'purok'),
('Purok 3', (SELECT id FROM barangays WHERE name = 'Cebuano'), 'purok'),
('Sitio Cebuano', (SELECT id FROM barangays WHERE name = 'Cebuano'), 'sitio');

-- Crossing Rubber
INSERT INTO puroks (name, barangay_id, type) VALUES
('National Highway', (SELECT id FROM barangays WHERE name = 'Crossing Rubber'), 'street'),
('Purok Crossing', (SELECT id FROM barangays WHERE name = 'Crossing Rubber'), 'purok'),
('Purok Rubber', (SELECT id FROM barangays WHERE name = 'Crossing Rubber'), 'purok'),
('Sitio Crossing', (SELECT id FROM barangays WHERE name = 'Crossing Rubber'), 'sitio');

-- Juan-Loreto Tamayo
INSERT INTO puroks (name, barangay_id, type) VALUES
('Purok Tamayo', (SELECT id FROM barangays WHERE name = 'Juan-Loreto Tamayo'), 'purok'),
('Purok Juan-Loreto', (SELECT id FROM barangays WHERE name = 'Juan-Loreto Tamayo'), 'purok'),
('National Highway', (SELECT id FROM barangays WHERE name = 'Juan-Loreto Tamayo'), 'street'),
('Sitio Tamayo', (SELECT id FROM barangays WHERE name = 'Juan-Loreto Tamayo'), 'sitio');

-- Kablon
INSERT INTO puroks (name, barangay_id, type) VALUES
('Purok Kablon', (SELECT id FROM barangays WHERE name = 'Kablon'), 'purok'),
('Purok Bagong Kablon', (SELECT id FROM barangays WHERE name = 'Kablon'), 'purok'),
('Sitio Kablon', (SELECT id FROM barangays WHERE name = 'Kablon'), 'sitio');

-- Kalkam
INSERT INTO puroks (name, barangay_id, type) VALUES
('Purok Kalkam', (SELECT id FROM barangays WHERE name = 'Kalkam'), 'purok'),
('Purok San Miguel', (SELECT id FROM barangays WHERE name = 'Kalkam'), 'purok'),
('Sitio Kalkam', (SELECT id FROM barangays WHERE name = 'Kalkam'), 'sitio');

-- Linan
INSERT INTO puroks (name, barangay_id, type) VALUES
('Purok Linan', (SELECT id FROM barangays WHERE name = 'Linan'), 'purok'),
('Purok Bagong Linan', (SELECT id FROM barangays WHERE name = 'Linan'), 'purok'),
('National Highway', (SELECT id FROM barangays WHERE name = 'Linan'), 'street');

-- Lunen
INSERT INTO puroks (name, barangay_id, type) VALUES
('Purok Lunen', (SELECT id FROM barangays WHERE name = 'Lunen'), 'purok'),
('Purok San Jose', (SELECT id FROM barangays WHERE name = 'Lunen'), 'purok'),
('Sitio Lunen', (SELECT id FROM barangays WHERE name = 'Lunen'), 'sitio');

-- Miasong
INSERT INTO puroks (name, barangay_id, type) VALUES
('Purok Miasong', (SELECT id FROM barangays WHERE name = 'Miasong'), 'purok'),
('Purok Bagong Miasong', (SELECT id FROM barangays WHERE name = 'Miasong'), 'purok'),
('Sitio Miasong', (SELECT id FROM barangays WHERE name = 'Miasong'), 'sitio');

-- Palian
INSERT INTO puroks (name, barangay_id, type) VALUES
('Purok Palian', (SELECT id FROM barangays WHERE name = 'Palian'), 'purok'),
('Purok San Antonio', (SELECT id FROM barangays WHERE name = 'Palian'), 'purok'),
('Sitio Palian', (SELECT id FROM barangays WHERE name = 'Palian'), 'sitio');

-- Polonuling
INSERT INTO puroks (name, barangay_id, type) VALUES
('Purok Polonuling', (SELECT id FROM barangays WHERE name = 'Polonuling'), 'purok'),
('Purok Bagong Polonuling', (SELECT id FROM barangays WHERE name = 'Polonuling'), 'purok'),
('National Highway', (SELECT id FROM barangays WHERE name = 'Polonuling'), 'street');

-- Poblacion
INSERT INTO puroks (name, barangay_id, type) VALUES
('Poblacion Proper', (SELECT id FROM barangays WHERE name = 'Poblacion'), 'purok'),
('Purok 1', (SELECT id FROM barangays WHERE name = 'Poblacion'), 'purok'),
('Purok 2', (SELECT id FROM barangays WHERE name = 'Poblacion'), 'purok'),
('Purok 3', (SELECT id FROM barangays WHERE name = 'Poblacion'), 'purok'),
('Purok 4', (SELECT id FROM barangays WHERE name = 'Poblacion'), 'purok'),
('Purok 5', (SELECT id FROM barangays WHERE name = 'Poblacion'), 'purok'),
('National Highway', (SELECT id FROM barangays WHERE name = 'Poblacion'), 'street');

-- Simbo
INSERT INTO puroks (name, barangay_id, type) VALUES
('Purok Simbo', (SELECT id FROM barangays WHERE name = 'Simbo'), 'purok'),
('Purok Bagong Simbo', (SELECT id FROM barangays WHERE name = 'Simbo'), 'purok'),
('Sitio Simbo', (SELECT id FROM barangays WHERE name = 'Simbo'), 'sitio'),
('National Highway', (SELECT id FROM barangays WHERE name = 'Simbo'), 'street');

-- Tubeng
INSERT INTO puroks (name, barangay_id, type) VALUES
('Purok Tubeng', (SELECT id FROM barangays WHERE name = 'Tubeng'), 'purok'),
('Purok San Francisco', (SELECT id FROM barangays WHERE name = 'Tubeng'), 'purok'),
('Sitio Tubeng', (SELECT id FROM barangays WHERE name = 'Tubeng'), 'sitio');

-- Update reports table to use foreign keys (if not already present)
-- Note: This assumes the reports table exists and we're adding new columns
ALTER TABLE reports 
ADD COLUMN IF NOT EXISTS barangay_id INT NULL,
ADD COLUMN IF NOT EXISTS purok_id INT NULL,
ADD COLUMN IF NOT EXISTS street VARCHAR(200) NULL,
ADD INDEX idx_reports_barangay (barangay_id),
ADD INDEX idx_reports_purok (purok_id);

-- Add foreign key constraints
ALTER TABLE reports 
ADD CONSTRAINT fk_reports_barangay FOREIGN KEY (barangay_id) REFERENCES barangays(id) ON DELETE SET NULL,
ADD CONSTRAINT fk_reports_purok FOREIGN KEY (purok_id) REFERENCES puroks(id) ON DELETE SET NULL;
