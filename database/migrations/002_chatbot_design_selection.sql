USE kinzo_db;

ALTER TABLE chatbot_settings
    ADD COLUMN design_id VARCHAR(50) NOT NULL DEFAULT 'general';
