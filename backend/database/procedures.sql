-- Smart Agriculture Database Stored Procedures and Triggers
-- Version: 2.0

-- =============================================
-- Stored Procedures
-- =============================================

-- Procedure to recommend crops based on soil conditions
DELIMITER //
CREATE PROCEDURE RecommendCrop(
    IN p_ph FLOAT,
    IN p_temp FLOAT,
    IN p_soil_type VARCHAR(50),
    IN p_season VARCHAR(50)
)
BEGIN
    SELECT 
        crop_name,
        season,
        soil_type,
        ideal_ph_min,
        ideal_ph_max,
        ideal_temp_min,
        ideal_temp_max,
        water_requirements,
        growth_period_days,
        CASE 
            WHEN p_ph BETWEEN ideal_ph_min AND ideal_ph_max 
                 AND p_temp BETWEEN ideal_temp_min AND ideal_temp_max 
                 AND soil_type = p_soil_type 
                 AND season = p_season THEN 'Perfect Match'
            WHEN p_ph BETWEEN ideal_ph_min AND ideal_ph_max 
                 AND p_temp BETWEEN ideal_temp_min AND ideal_temp_max 
                 AND soil_type = p_soil_type THEN 'Good Match'
            WHEN p_ph BETWEEN ideal_ph_min AND ideal_ph_max 
                 AND p_temp BETWEEN ideal_temp_min AND ideal_temp_max THEN 'Fair Match'
            ELSE 'Poor Match'
        END as match_quality
    FROM CropInfo
    WHERE p_ph BETWEEN ideal_ph_min AND ideal_ph_max 
      AND p_temp BETWEEN ideal_temp_min AND ideal_temp_max
      AND soil_type = p_soil_type
      AND season = p_season
    ORDER BY 
        CASE 
            WHEN p_ph BETWEEN ideal_ph_min AND ideal_ph_max 
                 AND p_temp BETWEEN ideal_temp_min AND ideal_temp_max 
                 AND soil_type = p_soil_type 
                 AND season = p_season THEN 1
            WHEN p_ph BETWEEN ideal_ph_min AND ideal_ph_max 
                 AND p_temp BETWEEN ideal_temp_min AND ideal_temp_max 
                 AND soil_type = p_soil_type THEN 2
            WHEN p_ph BETWEEN ideal_ph_min AND ideal_ph_max 
                 AND p_temp BETWEEN ideal_temp_min AND ideal_temp_max THEN 3
            ELSE 4
        END;
END //
DELIMITER ;

-- Procedure to get fertilizer recommendations based on crop
DELIMITER //
CREATE PROCEDURE GetFertilizerRecommendation(
    IN p_crop_name VARCHAR(100)
)
BEGIN
    SELECT 
        f.fert_name,
        f.nitrogen_ratio,
        f.phosphorus_ratio,
        f.potassium_ratio,
        f.description,
        f.application_method,
        CASE 
            WHEN p_crop_name = 'Rice' AND f.fert_name LIKE '%4:2:1%' THEN 'Recommended'
            WHEN p_crop_name = 'Wheat' AND f.fert_name LIKE '%3:2:1%' THEN 'Recommended'
            WHEN p_crop_name = 'Sugarcane' AND f.fert_name LIKE '%3:1:2%' THEN 'Recommended'
            WHEN p_crop_name IN ('Tomato', 'Potato') AND f.fert_name LIKE '%1:1:1%' THEN 'Recommended'
            ELSE 'Alternative'
        END as recommendation_status
    FROM Fertilizer f
    ORDER BY recommendation_status DESC, f.fert_name;
END //
DELIMITER ;

-- Procedure to calculate yield prediction
DELIMITER //
CREATE PROCEDURE CalculateYieldPrediction(
    IN p_ph FLOAT,
    IN p_temp FLOAT,
    IN p_humidity FLOAT,
    IN p_rainfall FLOAT,
    IN p_soil_type VARCHAR(50),
    OUT p_yield_prediction FLOAT
)
BEGIN
    DECLARE ph_score FLOAT DEFAULT 0;
    DECLARE temp_score FLOAT DEFAULT 0;
    DECLARE humidity_score FLOAT DEFAULT 0;
    DECLARE rainfall_score FLOAT DEFAULT 0;
    DECLARE soil_score FLOAT DEFAULT 0;
    DECLARE total_score FLOAT DEFAULT 0;
    
    -- pH scoring (optimal range 6.0-7.0)
    SET ph_score = CASE 
        WHEN p_ph BETWEEN 6.0 AND 7.0 THEN 1.0
        WHEN p_ph BETWEEN 5.5 AND 6.0 OR p_ph BETWEEN 7.0 AND 7.5 THEN 0.8
        WHEN p_ph BETWEEN 5.0 AND 5.5 OR p_ph BETWEEN 7.5 AND 8.0 THEN 0.6
        ELSE 0.4
    END;
    
    -- Temperature scoring (optimal range 20-30°C)
    SET temp_score = CASE 
        WHEN p_temp BETWEEN 20 AND 30 THEN 1.0
        WHEN p_temp BETWEEN 15 AND 20 OR p_temp BETWEEN 30 AND 35 THEN 0.8
        WHEN p_temp BETWEEN 10 AND 15 OR p_temp BETWEEN 35 AND 40 THEN 0.6
        ELSE 0.4
    END;
    
    -- Humidity scoring (optimal range 60-80%)
    SET humidity_score = CASE 
        WHEN p_humidity BETWEEN 60 AND 80 THEN 1.0
        WHEN p_humidity BETWEEN 50 AND 60 OR p_humidity BETWEEN 80 AND 90 THEN 0.8
        WHEN p_humidity BETWEEN 40 AND 50 OR p_humidity BETWEEN 90 AND 100 THEN 0.6
        ELSE 0.4
    END;
    
    -- Rainfall scoring (optimal range 100-300mm/month)
    SET rainfall_score = CASE 
        WHEN p_rainfall BETWEEN 100 AND 300 THEN 1.0
        WHEN p_rainfall BETWEEN 50 AND 100 OR p_rainfall BETWEEN 300 AND 500 THEN 0.8
        WHEN p_rainfall BETWEEN 25 AND 50 OR p_rainfall BETWEEN 500 AND 750 THEN 0.6
        ELSE 0.4
    END;
    
    -- Soil type scoring
    SET soil_score = CASE 
        WHEN p_soil_type = 'Loamy' THEN 1.0
        WHEN p_soil_type IN ('Clay Loam', 'Sandy Loam') THEN 0.9
        WHEN p_soil_type IN ('Silty Loam', 'Clay') THEN 0.8
        WHEN p_soil_type = 'Sandy' THEN 0.7
        ELSE 0.6
    END;
    
    -- Calculate total score
    SET total_score = (ph_score + temp_score + humidity_score + rainfall_score + soil_score) / 5;
    SET p_yield_prediction = ROUND(total_score * 100, 1);
    
END //
DELIMITER ;

-- Procedure to get farmer's analysis history
DELIMITER //
CREATE PROCEDURE GetFarmerAnalysisHistory(
    IN p_farmer_id INT,
    IN p_limit INT DEFAULT 10
)
BEGIN
    SELECT 
        s.soil_id,
        s.soil_type,
        s.ph_value,
        s.temperature,
        s.humidity,
        s.rainfall,
        s.season,
        s.entry_date,
        cr.crop_name,
        cr.fertilizer,
        cr.irrigation_method,
        cr.yield_prediction,
        cr.confidence_score,
        cr.created_at as recommendation_date
    FROM SoilData s
    LEFT JOIN CropRecommendation cr ON s.soil_id = cr.soil_id
    WHERE s.farmer_id = p_farmer_id
    ORDER BY s.entry_date DESC, s.created_at DESC
    LIMIT p_limit;
END //
DELIMITER ;

-- =============================================
-- Triggers
-- =============================================

-- Trigger to log farmer registrations
DELIMITER //
CREATE TRIGGER tr_farmer_insert
AFTER INSERT ON Farmer
FOR EACH ROW
BEGIN
    INSERT INTO LogTable (action, table_name, record_id, details)
    VALUES (
        'FARMER_REGISTERED',
        'Farmer',
        NEW.farmer_id,
        JSON_OBJECT(
            'farmer_name', NEW.name,
            'email', NEW.email,
            'location', NEW.location
        )
    );
END //
DELIMITER ;

-- Trigger to log soil data entries
DELIMITER //
CREATE TRIGGER tr_soil_data_insert
AFTER INSERT ON SoilData
FOR EACH ROW
BEGIN
    INSERT INTO LogTable (action, table_name, record_id, details)
    VALUES (
        'SOIL_DATA_ADDED',
        'SoilData',
        NEW.soil_id,
        JSON_OBJECT(
            'farmer_id', NEW.farmer_id,
            'soil_type', NEW.soil_type,
            'ph_value', NEW.ph_value,
            'temperature', NEW.temperature,
            'season', NEW.season
        )
    );
END //
DELIMITER ;

-- Trigger to log crop recommendations
DELIMITER //
CREATE TRIGGER tr_crop_recommendation_insert
AFTER INSERT ON CropRecommendation
FOR EACH ROW
BEGIN
    INSERT INTO LogTable (action, table_name, record_id, details)
    VALUES (
        'CROP_RECOMMENDATION_CREATED',
        'CropRecommendation',
        NEW.rec_id,
        JSON_OBJECT(
            'soil_id', NEW.soil_id,
            'crop_name', NEW.crop_name,
            'yield_prediction', NEW.yield_prediction,
            'confidence_score', NEW.confidence_score
        )
    );
END //
DELIMITER ;

-- Trigger to update farmer's last analysis date
DELIMITER //
CREATE TRIGGER tr_update_farmer_last_analysis
AFTER INSERT ON SoilData
FOR EACH ROW
BEGIN
    UPDATE Farmer 
    SET updated_at = CURRENT_TIMESTAMP 
    WHERE farmer_id = NEW.farmer_id;
END //
DELIMITER ;

-- =============================================
-- Additional Views
-- =============================================

-- View for soil analysis summary
CREATE OR REPLACE VIEW SoilAnalysisSummary AS
SELECT 
    s.soil_id,
    f.name as farmer_name,
    f.location,
    s.soil_type,
    s.ph_value,
    s.temperature,
    s.humidity,
    s.rainfall,
    s.season,
    s.entry_date,
    COUNT(cr.rec_id) as recommendation_count,
    AVG(cr.yield_prediction) as avg_yield_prediction
FROM SoilData s
JOIN Farmer f ON s.farmer_id = f.farmer_id
LEFT JOIN CropRecommendation cr ON s.soil_id = cr.soil_id
GROUP BY s.soil_id, f.name, f.location, s.soil_type, s.ph_value, s.temperature, s.humidity, s.rainfall, s.season, s.entry_date;

-- View for crop recommendation statistics
CREATE OR REPLACE VIEW CropRecommendationStats AS
SELECT 
    cr.crop_name,
    ci.season,
    ci.soil_type,
    COUNT(cr.rec_id) as total_recommendations,
    AVG(cr.yield_prediction) as avg_yield,
    AVG(cr.confidence_score) as avg_confidence,
    MIN(cr.created_at) as first_recommendation,
    MAX(cr.created_at) as last_recommendation
FROM CropRecommendation cr
JOIN CropInfo ci ON cr.crop_name = ci.crop_name
GROUP BY cr.crop_name, ci.season, ci.soil_type;
