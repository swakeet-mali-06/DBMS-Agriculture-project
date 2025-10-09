# 🌾 Enhanced Smart Agriculture Database System

## Overview

This enhanced version of the Smart Agriculture Web Application implements a comprehensive database system that demonstrates advanced DBMS principles including normalization, entity relationships, stored procedures, triggers, views, and transactions.

## 🗂️ Database Architecture

### Database Schema (3NF Normalized)

The application uses a fully normalized database schema with the following entities:

#### 1. **Farmer Table**
```sql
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
```

#### 2. **SoilData Table**
```sql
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
```

#### 3. **CropInfo Table**
```sql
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
```

#### 4. **Fertilizer Table**
```sql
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
```

#### 5. **CropRecommendation Table**
```sql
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
```

#### 6. **LogTable (for Triggers)**
```sql
CREATE TABLE LogTable (
  log_id INT AUTO_INCREMENT PRIMARY KEY,
  action VARCHAR(255) NOT NULL,
  table_name VARCHAR(50),
  record_id INT,
  log_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  details JSON
);
```

## 🧩 Entity Relationship Diagram

```
Farmer (1) ───< SoilData (M)
SoilData (1) ───< CropRecommendation (M)
CropRecommendation (M) ───> CropInfo (1)
CropRecommendation (M) ───> Fertilizer (1)
```

## ⚙️ DBMS Concepts Implemented

### 1. **Normalization (3NF)**
- **First Normal Form (1NF)**: All attributes contain atomic values
- **Second Normal Form (2NF)**: No partial dependencies on composite keys
- **Third Normal Form (3NF)**: No transitive dependencies

### 2. **Entity Relationships**
- **One-to-Many**: Farmer → SoilData
- **One-to-Many**: SoilData → CropRecommendation
- **Many-to-One**: CropRecommendation → CropInfo
- **Many-to-One**: CropRecommendation → Fertilizer

### 3. **Stored Procedures**
```sql
-- Crop Recommendation Procedure
DELIMITER //
CREATE PROCEDURE RecommendCrop(
    IN p_ph FLOAT,
    IN p_temp FLOAT,
    IN p_soil_type VARCHAR(50),
    IN p_season VARCHAR(50)
)
BEGIN
    SELECT crop_name, season, soil_type, ideal_ph_min, ideal_ph_max,
           ideal_temp_min, ideal_temp_max, water_requirements,
           CASE 
               WHEN p_ph BETWEEN ideal_ph_min AND ideal_ph_max 
                    AND p_temp BETWEEN ideal_temp_min AND ideal_temp_max 
                    AND soil_type = p_soil_type 
                    AND season = p_season THEN 'Perfect Match'
               WHEN p_ph BETWEEN ideal_ph_min AND ideal_ph_max 
                    AND p_temp BETWEEN ideal_temp_min AND ideal_temp_max 
                    AND soil_type = p_soil_type THEN 'Good Match'
               ELSE 'Fair Match'
           END as match_quality
    FROM CropInfo
    WHERE p_ph BETWEEN ideal_ph_min AND ideal_ph_max 
      AND p_temp BETWEEN ideal_temp_min AND ideal_temp_max
      AND soil_type = p_soil_type
      AND season = p_season
    ORDER BY match_quality;
END //
DELIMITER ;
```

### 4. **Triggers**
```sql
-- Log farmer registrations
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
        JSON_OBJECT('farmer_name', NEW.name, 'email', NEW.email)
    );
END //
DELIMITER ;

-- Log soil data entries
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
        JSON_OBJECT('farmer_id', NEW.farmer_id, 'soil_type', NEW.soil_type)
    );
END //
DELIMITER ;
```

### 5. **Views**
```sql
-- Farmer Crop Summary View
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

-- Crop Performance Analysis View
CREATE VIEW CropPerformanceAnalysis AS
SELECT 
    ci.crop_name,
    ci.season,
    ci.soil_type,
    COUNT(cr.rec_id) as recommendation_count,
    AVG(cr.yield_prediction) as avg_yield,
    AVG(cr.confidence_score) as avg_confidence
FROM CropInfo ci
LEFT JOIN CropRecommendation cr ON ci.crop_name = cr.crop_name
GROUP BY ci.crop_name, ci.season, ci.soil_type;
```

### 6. **Indexes for Performance**
```sql
-- Primary indexes
CREATE INDEX idx_farmer_email ON Farmer(email);
CREATE INDEX idx_soil_farmer_id ON SoilData(farmer_id);
CREATE INDEX idx_crop_name ON CropInfo(crop_name);
CREATE INDEX idx_fertilizer_name ON Fertilizer(fert_name);
CREATE INDEX idx_recommendation_soil_id ON CropRecommendation(soil_id);

-- Composite indexes
CREATE INDEX idx_crop_soil_season ON CropInfo(soil_type, season);
CREATE INDEX idx_soil_entry_date ON SoilData(entry_date);
```

### 7. **Transactions**
```python
# Multi-table transaction example
def create_analysis_with_recommendations(db: Session, soil_data: dict, recommendations: list):
    try:
        # Start transaction
        db.begin()
        
        # Insert soil data
        soil_entry = SoilData(**soil_data)
        db.add(soil_entry)
        db.flush()  # Get the ID without committing
        
        # Insert recommendations
        for rec in recommendations:
            rec['soil_id'] = soil_entry.soil_id
            recommendation = CropRecommendation(**rec)
            db.add(recommendation)
        
        # Commit transaction
        db.commit()
        return True
        
    except Exception as e:
        db.rollback()
        raise e
```

## 🚀 Setup Instructions

### 1. **Database Setup**

#### Option A: MySQL (Recommended)
```bash
# Install MySQL
sudo apt-get install mysql-server  # Ubuntu/Debian
# or
brew install mysql  # macOS

# Create database
mysql -u root -p
CREATE DATABASE smart_agriculture_db;
GRANT ALL PRIVILEGES ON smart_agriculture_db.* TO 'agri_user'@'localhost' IDENTIFIED BY 'agri_password';
FLUSH PRIVILEGES;
```

#### Option B: PostgreSQL
```bash
# Install PostgreSQL
sudo apt-get install postgresql postgresql-contrib  # Ubuntu/Debian
# or
brew install postgresql  # macOS

# Create database
sudo -u postgres psql
CREATE DATABASE smart_agriculture_db;
CREATE USER agri_user WITH PASSWORD 'agri_password';
GRANT ALL PRIVILEGES ON DATABASE smart_agriculture_db TO agri_user;
```

#### Option C: SQLite (Development)
```bash
# SQLite is included by default
# No additional setup required
```

### 2. **Backend Setup**

```bash
cd backend

# Install dependencies
pip install -r requirements.txt

# Set environment variables
export DATABASE_TYPE=mysql  # or postgresql or sqlite
export MYSQL_USER=agri_user
export MYSQL_PASSWORD=agri_password
export MYSQL_HOST=localhost
export MYSQL_DATABASE=smart_agriculture_db

# Initialize database
python init_database.py

# Start the server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 3. **Frontend Setup**

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

## 📊 API Endpoints

### Farmer Management
- `POST /api/farmers/register` - Register new farmer
- `POST /api/farmers/login` - Authenticate farmer
- `GET /api/farmers/me` - Get current farmer info
- `GET /api/farmers/{farmer_id}/dashboard` - Get farmer dashboard
- `GET /api/farmers/{farmer_id}/history` - Get analysis history

### Soil Data Management
- `POST /api/soil/add` - Add soil data
- `GET /api/soil/{farmer_id}` - Get farmer's soil data
- `GET /api/soil/entry/{soil_id}` - Get specific soil entry

### Crop Recommendations
- `GET /api/crops/all` - Get all crops
- `GET /api/crops/recommendations` - Get all recommendations
- `POST /api/crops/analyze-and-recommend` - Analyze and recommend crops
- `GET /api/crops/fertilizers` - Get all fertilizers

## 🧮 Advanced Queries

### 1. **Complex Joins**
```sql
-- Get farmer with their soil data and recommendations
SELECT 
    f.name as farmer_name,
    f.location,
    s.soil_type,
    s.ph_value,
    s.temperature,
    cr.crop_name,
    cr.yield_prediction,
    cr.confidence_score
FROM Farmer f
JOIN SoilData s ON f.farmer_id = s.farmer_id
LEFT JOIN CropRecommendation cr ON s.soil_id = cr.soil_id
WHERE f.farmer_id = ?;
```

### 2. **Aggregate Functions**
```sql
-- Get crop performance statistics
SELECT 
    crop_name,
    COUNT(*) as recommendation_count,
    AVG(yield_prediction) as avg_yield,
    MAX(yield_prediction) as max_yield,
    MIN(yield_prediction) as min_yield
FROM CropRecommendation
GROUP BY crop_name
ORDER BY avg_yield DESC;
```

### 3. **Window Functions**
```sql
-- Rank farmers by average yield
SELECT 
    f.name,
    AVG(cr.yield_prediction) as avg_yield,
    RANK() OVER (ORDER BY AVG(cr.yield_prediction) DESC) as farmer_rank
FROM Farmer f
JOIN SoilData s ON f.farmer_id = s.farmer_id
JOIN CropRecommendation cr ON s.soil_id = cr.soil_id
GROUP BY f.farmer_id, f.name
ORDER BY avg_yield DESC;
```

## 🔍 Database Analytics

### 1. **Performance Monitoring**
- Query execution time analysis
- Index usage statistics
- Connection pool monitoring

### 2. **Data Analytics**
- Crop recommendation accuracy
- Farmer engagement metrics
- Soil condition trends

### 3. **Business Intelligence**
- Yield prediction accuracy
- Popular crop recommendations
- Seasonal farming patterns

## 🛡️ Security Features

### 1. **Authentication**
- JWT token-based authentication
- Password hashing with bcrypt
- Session management

### 2. **Data Validation**
- Input validation with Pydantic
- SQL injection prevention
- XSS protection

### 3. **Access Control**
- Role-based access control
- API rate limiting
- CORS configuration

## 📈 Performance Optimization

### 1. **Database Optimization**
- Proper indexing strategy
- Query optimization
- Connection pooling

### 2. **Caching**
- Redis for session storage
- Query result caching
- Static asset caching

### 3. **Monitoring**
- Database performance metrics
- API response time monitoring
- Error tracking and logging

## 🧪 Testing

### 1. **Unit Tests**
```bash
# Run backend tests
cd backend
python -m pytest tests/

# Run frontend tests
cd frontend
npm test
```

### 2. **Integration Tests**
```bash
# Test database operations
python -m pytest tests/test_database.py

# Test API endpoints
python -m pytest tests/test_api.py
```

### 3. **Performance Tests**
```bash
# Load testing
python -m pytest tests/test_performance.py
```

## 📚 Documentation

### 1. **API Documentation**
- Interactive API docs at `/docs`
- ReDoc documentation at `/redoc`
- OpenAPI specification

### 2. **Database Documentation**
- ER diagram
- Schema documentation
- Query examples

### 3. **User Guide**
- Farmer onboarding
- System usage guide
- Troubleshooting guide

## 🚀 Deployment

### 1. **Production Setup**
```bash
# Docker deployment
docker-compose up -d

# Kubernetes deployment
kubectl apply -f k8s/

# Cloud deployment
# AWS, GCP, Azure configurations
```

### 2. **Monitoring**
- Application monitoring with Prometheus
- Database monitoring with Grafana
- Log aggregation with ELK stack

## 🎯 Future Enhancements

### 1. **Machine Learning Integration**
- Predictive analytics
- Crop disease detection
- Weather pattern analysis

### 2. **IoT Integration**
- Sensor data collection
- Real-time monitoring
- Automated irrigation

### 3. **Mobile Application**
- React Native app
- Offline capabilities
- Push notifications

This enhanced database system demonstrates comprehensive DBMS principles and provides a solid foundation for a production-ready smart agriculture platform.

## ⚡ Quick Start: Setup, Seed, Verify (Windows PowerShell friendly)

### A) Choose your database
- MySQL (recommended) or SQLite (dev fallback). PostgreSQL works similarly to MySQL.

### B) MySQL setup and schema
1) Create DB and user (MySQL shell):
```sql
CREATE DATABASE smart_agriculture_db;
CREATE USER 'agri_user'@'localhost' IDENTIFIED BY 'agri_password';
GRANT ALL PRIVILEGES ON smart_agriculture_db.* TO 'agri_user'@'localhost';
FLUSH PRIVILEGES;
```
2) Load schema and procedures (Windows PowerShell):
```powershell
# From repo root
cd backend
# Apply normalized schema
mysql -u agri_user -p smart_agriculture_db < .\database\schema.sql
# Create stored procedures, triggers, and views
mysql -u agri_user -p smart_agriculture_db < .\database\procedures.sql
```

### C) SQLite fallback (no server needed)
- Skip MySQL steps. The backend will auto-create `smart_agri.db` and use SQLAlchemy fallbacks if stored procedures aren’t supported.

### D) Environment variables (PowerShell)
```powershell
# MySQL (recommended)
$env:DATABASE_TYPE="mysql"
$env:MYSQL_HOST="localhost"
$env:MYSQL_USER="agri_user"
$env:MYSQL_PASSWORD="agri_password"
$env:MYSQL_DATABASE="smart_agriculture_db"

# OR SQLite (development)
# $env:DATABASE_TYPE="sqlite"
```

### E) Install backend deps, initialize data, run server
```powershell
cd backend
python -m pip install -r requirements.txt
# Seed valid sample data (farmers, crops, fertilizers, soil entries, recommendations)
python .\init_database.py
# Run API
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### F) Verify data (MySQL examples)
- Check tables populated:
```sql
SELECT COUNT(*) AS farmers FROM Farmer;
SELECT COUNT(*) AS crops FROM CropInfo;
SELECT COUNT(*) AS fertilizers FROM Fertilizer;
SELECT COUNT(*) AS soils FROM SoilData;
SELECT COUNT(*) AS recommendations FROM CropRecommendation;
```
- Try stored procedure directly:
```sql
CALL RecommendCrop(6.8, 28, 'Loamy', 'Kharif');
```
- View summaries:
```sql
SELECT * FROM FarmerCropSummary;
SELECT * FROM CropPerformanceAnalysis;
```

### G) Minimal API smoke tests (PowerShell + curl)
```powershell
# Health
curl http://localhost:8000/health

# Register a farmer
curl -X POST http://localhost:8000/api/farmers/register -H "Content-Type: application/json" -d '{
  "name": "Demo Farmer", "email": "demo@example.com", "password": "secret123",
  "location": "Pune", "contact_no": "+91-9999999999"
}'

# Add soil data (replace farmer_id with actual id from register response)
curl -X POST http://localhost:8000/api/soil/add -H "Content-Type: application/json" -d '{
  "farmer_id": 1, "soil_type": "Loamy", "ph_value": 6.8, "temperature": 28,
  "humidity": 65, "rainfall": 200, "season": "Kharif"
}'

# Analyze & recommend (DB-backed path)
curl -X POST "http://localhost:8000/api/crops/analyze-and-recommend?farmer_id=1" -H "Content-Type: application/json" -d '{
  "soil_type": "Loamy", "soil_ph": 6.8, "temperature_c": 28, "humidity_percent": 65,
  "rainfall_mm_per_month": 200, "season": "Kharif"
}'

# List recommendations
curl http://localhost:8000/api/crops/recommendations?limit=20

# Farmer dashboard
curl http://localhost:8000/api/farmers/1/dashboard
```

### H) Troubleshooting
- If MySQL client isn’t in PATH, use full path to `mysql.exe`.
- If procedures fail on SQLite, that’s expected; the API falls back to ORM queries.
- If init_database.py says data exists, it skips reseeding (by design). Delete rows or DB if you need a clean seed.
