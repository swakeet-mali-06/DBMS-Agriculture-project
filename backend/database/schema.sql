-- Smart Agriculture Database Schema
-- Database: smart_agriculture_db
-- Version: 2.0
-- Description: Normalized database schema for Smart Agriculture Web Application

-- Drop existing tables if they exist (for development)
DROP TABLE IF EXISTS CropRecommendation;
DROP TABLE IF EXISTS SoilData;
DROP TABLE IF EXISTS Farmer;
DROP TABLE IF EXISTS CropInfo;
DROP TABLE IF EXISTS Fertilizer;
DROP TABLE IF EXISTS LogTable;

-- Create Farmer table
CREATE TABLE Farmer (
    farmer_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    location VARCHAR(100),
    contact_no VARCHAR(15),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- Create SoilData table
CREATE TABLE SoilData (
    soil_id INT AUTO_INCREMENT PRIMARY KEY,
    farmer_id INT NOT NULL,
    soil_type VARCHAR(50) NOT NULL,
    ph_value FLOAT NOT NULL CHECK (ph_value >= 0 AND ph_value <= 14),
    temperature FLOAT NOT NULL,
    humidity FLOAT NOT NULL CHECK (humidity >= 0 AND humidity <= 100),
    rainfall FLOAT NOT NULL CHECK (rainfall >= 0),
    season VARCHAR(50) NOT NULL,
    entry_date DATE DEFAULT (CURRENT_DATE),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (farmer_id) REFERENCES Farmer(farmer_id) ON DELETE CASCADE
);

-- Create CropInfo table
CREATE TABLE CropInfo (
    crop_id INT AUTO_INCREMENT PRIMARY KEY,
    crop_name VARCHAR(100) NOT NULL UNIQUE,
    ideal_ph_min FLOAT NOT NULL,
    ideal_ph_max FLOAT NOT NULL,
    ideal_temp_min FLOAT NOT NULL,
    ideal_temp_max FLOAT NOT NULL,
    soil_type VARCHAR(50) NOT NULL,
    season VARCHAR(50) NOT NULL,
    water_requirements VARCHAR(50),
    growth_period_days INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create Fertilizer table
CREATE TABLE Fertilizer (
    fert_id INT AUTO_INCREMENT PRIMARY KEY,
    fert_name VARCHAR(100) NOT NULL UNIQUE,
    nitrogen_ratio FLOAT NOT NULL CHECK (nitrogen_ratio >= 0),
    phosphorus_ratio FLOAT NOT NULL CHECK (phosphorus_ratio >= 0),
    potassium_ratio FLOAT NOT NULL CHECK (potassium_ratio >= 0),
    description TEXT,
    application_method VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create CropRecommendation table
CREATE TABLE CropRecommendation (
    rec_id INT AUTO_INCREMENT PRIMARY KEY,
    soil_id INT NOT NULL,
    crop_name VARCHAR(100) NOT NULL,
    fertilizer VARCHAR(100),
    irrigation_method VARCHAR(100),
    yield_prediction FLOAT CHECK (yield_prediction >= 0 AND yield_prediction <= 100),
    confidence_score FLOAT CHECK (confidence_score >= 0 AND confidence_score <= 1),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (soil_id) REFERENCES SoilData(soil_id) ON DELETE CASCADE,
    FOREIGN KEY (crop_name) REFERENCES CropInfo(crop_name) ON DELETE CASCADE
);

-- Create LogTable for triggers
CREATE TABLE LogTable (
    log_id INT AUTO_INCREMENT PRIMARY KEY,
    action VARCHAR(255) NOT NULL,
    table_name VARCHAR(50),
    record_id INT,
    log_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    details JSON
);

-- Create indexes for performance optimization
CREATE INDEX idx_farmer_email ON Farmer(email);
CREATE INDEX idx_soil_farmer_id ON SoilData(farmer_id);
CREATE INDEX idx_soil_entry_date ON SoilData(entry_date);
CREATE INDEX idx_crop_name ON CropInfo(crop_name);
CREATE INDEX idx_crop_soil_type ON CropInfo(soil_type);
CREATE INDEX idx_crop_season ON CropInfo(season);
CREATE INDEX idx_fertilizer_name ON Fertilizer(fert_name);
CREATE INDEX idx_recommendation_soil_id ON CropRecommendation(soil_id);
CREATE INDEX idx_recommendation_crop_name ON CropRecommendation(crop_name);
CREATE INDEX idx_log_time ON LogTable(log_time);

-- Create a view for Farmer Crop Summary
CREATE VIEW FarmerCropSummary AS
SELECT 
    f.farmer_id,
    f.name as farmer_name,
    f.location,
    COUNT(DISTINCT s.soil_id) as total_soil_analyses,
    COUNT(DISTINCT cr.rec_id) as total_recommendations,
    AVG(cr.yield_prediction) as avg_yield_prediction,
    MAX(s.entry_date) as last_analysis_date
FROM Farmer f
LEFT JOIN SoilData s ON f.farmer_id = s.farmer_id
LEFT JOIN CropRecommendation cr ON s.soil_id = cr.soil_id
GROUP BY f.farmer_id, f.name, f.location;

-- Create a view for Crop Performance Analysis
CREATE VIEW CropPerformanceAnalysis AS
SELECT 
    ci.crop_name,
    ci.season,
    ci.soil_type,
    COUNT(cr.rec_id) as recommendation_count,
    AVG(cr.yield_prediction) as avg_yield,
    AVG(cr.confidence_score) as avg_confidence,
    COUNT(DISTINCT s.farmer_id) as unique_farmers
FROM CropInfo ci
LEFT JOIN CropRecommendation cr ON ci.crop_name = cr.crop_name
LEFT JOIN SoilData s ON cr.soil_id = s.soil_id
GROUP BY ci.crop_name, ci.season, ci.soil_type;

-- Insert sample data for testing
INSERT INTO Farmer (name, email, password, location, contact_no) VALUES
('John Smith', 'john.smith@email.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4J/HSy7K2', 'Punjab, India', '+91-9876543210'),
('Maria Garcia', 'maria.garcia@email.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4J/HSy7K2', 'California, USA', '+1-555-123-4567'),
('Ahmed Hassan', 'ahmed.hassan@email.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4J/HSy7K2', 'Cairo, Egypt', '+20-123-456-7890');

INSERT INTO CropInfo (crop_name, ideal_ph_min, ideal_ph_max, ideal_temp_min, ideal_temp_max, soil_type, season, water_requirements, growth_period_days) VALUES
('Rice', 5.5, 7.0, 20, 35, 'Loamy', 'Kharif', 'High', 120),
('Wheat', 6.0, 7.5, 15, 25, 'Loamy', 'Rabi', 'Moderate', 150),
('Maize', 5.8, 7.2, 18, 30, 'Loamy', 'Kharif', 'Moderate', 90),
('Sugarcane', 6.0, 8.0, 20, 35, 'Clay', 'Kharif', 'High', 365),
('Cotton', 5.5, 8.0, 20, 35, 'Loamy', 'Kharif', 'Moderate', 180),
('Tomato', 6.0, 7.0, 15, 30, 'Loamy', 'Zaid', 'Moderate', 90),
('Potato', 4.5, 6.5, 10, 25, 'Sandy Loam', 'Rabi', 'Moderate', 120),
('Millets', 6.0, 8.0, 20, 40, 'Sandy', 'Kharif', 'Low', 90);

INSERT INTO Fertilizer (fert_name, nitrogen_ratio, phosphorus_ratio, potassium_ratio, description, application_method) VALUES
('NPK 4:2:1', 4.0, 2.0, 1.0, 'Balanced fertilizer for rice cultivation', 'Broadcast'),
('NPK 3:2:1', 3.0, 2.0, 1.0, 'Suitable for wheat and cereals', 'Broadcast'),
('NPK 2:1:1', 2.0, 1.0, 1.0, 'General purpose fertilizer', 'Broadcast'),
('NPK 3:1:2', 3.0, 1.0, 2.0, 'High potassium for sugarcane', 'Broadcast'),
('NPK 1:1:1', 1.0, 1.0, 1.0, 'Balanced for vegetables', 'Side dressing'),
('Urea', 46.0, 0.0, 0.0, 'High nitrogen fertilizer', 'Top dressing'),
('DAP', 18.0, 46.0, 0.0, 'Diammonium phosphate', 'Broadcast'),
('MOP', 0.0, 0.0, 60.0, 'Muriate of potash', 'Broadcast');

-- Insert sample soil data
INSERT INTO SoilData (farmer_id, soil_type, ph_value, temperature, humidity, rainfall, season) VALUES
(1, 'Loamy', 6.8, 28, 65, 200, 'Kharif'),
(1, 'Clay Loam', 7.2, 22, 70, 150, 'Rabi'),
(2, 'Sandy Loam', 6.5, 30, 60, 100, 'Kharif'),
(3, 'Loamy', 6.0, 25, 75, 300, 'Kharif');
