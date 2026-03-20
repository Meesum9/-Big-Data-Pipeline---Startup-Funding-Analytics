-- Startup Funding Database Schema
-- Big Data Pipeline Project

-- Drop tables if they exist (for clean restart)
DROP TABLE IF EXISTS funding_rounds CASCADE;
DROP TABLE IF EXISTS startups CASCADE;
DROP TABLE IF EXISTS investors CASCADE;
DROP TABLE IF EXISTS industries CASCADE;
DROP TABLE IF EXISTS startup_industries CASCADE;
DROP TABLE IF EXISTS funding_investors CASCADE;

-- Create Industries table
CREATE TABLE industries (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) UNIQUE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create Startups table
CREATE TABLE startups (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    website VARCHAR(500),
    founded_year INTEGER,
    headquarters_location VARCHAR(255),
    description TEXT,
    employee_count INTEGER,
    status VARCHAR(50) DEFAULT 'active', -- active, acquired, closed, ipo
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create Investors table
CREATE TABLE investors (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    type VARCHAR(50), -- VC, Angel, Corporate, etc.
    website VARCHAR(500),
    headquarters_location VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create Funding Rounds table
CREATE TABLE funding_rounds (
    id SERIAL PRIMARY KEY,
    startup_id INTEGER REFERENCES startups(id),
    deal_stage VARCHAR(50) NOT NULL, -- Seed, Series A, Series B, etc.
    announced_date DATE,
    raised_amount_usd NUMERIC(20, 2),
    raised_amount_currency VARCHAR(10) DEFAULT 'USD',
    valuation_usd NUMERIC(20, 2),
    valuation_currency VARCHAR(10) DEFAULT 'USD',
    investors_count INTEGER,
    lead_investor_id INTEGER REFERENCES investors(id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create junction tables for many-to-many relationships

-- Startup-Industries relationship
CREATE TABLE startup_industries (
    startup_id INTEGER REFERENCES startups(id) ON DELETE CASCADE,
    industry_id INTEGER REFERENCES industries(id) ON DELETE CASCADE,
    PRIMARY KEY (startup_id, industry_id)
);

-- Funding-Investors relationship
CREATE TABLE funding_investors (
    funding_round_id INTEGER REFERENCES funding_rounds(id) ON DELETE CASCADE,
    investor_id INTEGER REFERENCES investors(id) ON DELETE CASCADE,
    investment_amount_usd NUMERIC(20, 2),
    PRIMARY KEY (funding_round_id, investor_id)
);

-- Create indexes for better performance
CREATE INDEX idx_startups_name ON startups(name);
CREATE INDEX idx_startups_founded_year ON startups(founded_year);
CREATE INDEX idx_funding_rounds_startup_id ON funding_rounds(startup_id);
CREATE INDEX idx_funding_rounds_deal_stage ON funding_rounds(deal_stage);
CREATE INDEX idx_funding_rounds_announced_date ON funding_rounds(announced_date);
CREATE INDEX idx_funding_rounds_raised_amount ON funding_rounds(raised_amount_usd);
CREATE INDEX idx_investors_name ON investors(name);
CREATE INDEX idx_industries_name ON industries(name);

-- Create updated_at trigger function
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Create trigger for startups table
CREATE TRIGGER update_startups_updated_at 
    BEFORE UPDATE ON startups 
    FOR EACH ROW 
    EXECUTE FUNCTION update_updated_at_column();

-- Insert some common industries
INSERT INTO industries (name) VALUES 
('Software'),
('FinTech'),
('HealthTech'),
('E-commerce'),
('AI/Machine Learning'),
('Biotechnology'),
('CleanTech'),
('Education'),
('Gaming'),
('Real Estate'),
('Transportation'),
('Food Tech'),
('Fashion'),
('Social Media'),
('Cybersecurity'),
('IoT'),
('Blockchain'),
('Agriculture Tech'),
('HR Tech'),
('Marketing Tech');

-- Grant permissions (adjust for your setup)
-- GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO your_user;
-- GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO your_user;
