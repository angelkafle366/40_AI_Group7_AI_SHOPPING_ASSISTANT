USE kinzo_db;

CREATE TABLE IF NOT EXISTS workspace_activities (
    activity_id INT NOT NULL AUTO_INCREMENT,
    business_id INT NOT NULL,
    activity_type VARCHAR(50) NOT NULL,
    description VARCHAR(255) NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (activity_id),
    KEY idx_activities_business (business_id, created_at),
    CONSTRAINT fk_activities_business
        FOREIGN KEY (business_id)
        REFERENCES businesses (business_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;