
CREATE DATABASE IF NOT EXISTS kinzo_db
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;

USE kinzo_db;

-- =====================================
-- 1. USERS
-- =====================================

CREATE TABLE IF NOT EXISTS users (
    user_id INT NOT NULL AUTO_INCREMENT,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (user_id),
    UNIQUE KEY unique_email (email)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;


-- =====================================
-- 2. BUSINESSES
-- =====================================

CREATE TABLE IF NOT EXISTS businesses (
    business_id INT NOT NULL AUTO_INCREMENT,
    business_name VARCHAR(150) NOT NULL,
    created_at TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (business_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;


-- =====================================
-- 3. BUSINESS MEMBERS
-- =====================================

CREATE TABLE IF NOT EXISTS business_members (
    member_id INT NOT NULL AUTO_INCREMENT,
    business_id INT NOT NULL,
    user_id INT NOT NULL,
    role VARCHAR(30) DEFAULT 'owner',
    PRIMARY KEY (member_id),
    UNIQUE KEY unique_business_user (business_id, user_id),
    KEY idx_business_members_user (user_id),
    CONSTRAINT fk_business_members_business
        FOREIGN KEY (business_id)
        REFERENCES businesses (business_id),
    CONSTRAINT fk_business_members_user
        FOREIGN KEY (user_id)
        REFERENCES users (user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;


-- =====================================
-- 4. CHATBOTS
-- =====================================

CREATE TABLE IF NOT EXISTS chatbots (
    chatbot_id INT NOT NULL AUTO_INCREMENT,
    business_id INT NOT NULL,
    chatbot_name VARCHAR(100) NOT NULL,
    description TEXT,
    status ENUM('active','inactive') DEFAULT 'active',
    created_at TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP,
    is_published TINYINT(1) NOT NULL DEFAULT 0,
    public_token CHAR(36) DEFAULT NULL,
    PRIMARY KEY (chatbot_id),
    UNIQUE KEY unique_public_token (public_token),
    KEY idx_chatbots_business (business_id),
    CONSTRAINT fk_chatbots_business
        FOREIGN KEY (business_id)
        REFERENCES businesses (business_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;


-- =====================================
-- 5. CHATBOT SETTINGS
-- =====================================

CREATE TABLE IF NOT EXISTS chatbot_settings (
    setting_id INT NOT NULL AUTO_INCREMENT,
    chatbot_id INT NOT NULL,
    welcome_message TEXT,
    bot_personality VARCHAR(100) DEFAULT 'Friendly',
    primary_color VARCHAR(20) DEFAULT '#10B981',
    created_at TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP,
    bot_name VARCHAR(100) DEFAULT NULL,
    header_text VARCHAR(100) DEFAULT 'How can we help you?',
    theme VARCHAR(20) DEFAULT 'light',
    font_family VARCHAR(50) DEFAULT 'Arial',
    widget_position VARCHAR(20) DEFAULT 'right',
    widget_size VARCHAR(20) DEFAULT 'medium',
    launcher_icon VARCHAR(20) DEFAULT 'chat',
    design_id VARCHAR(50) NOT NULL DEFAULT 'general',
    PRIMARY KEY (setting_id),
    UNIQUE KEY unique_chatbot_settings (chatbot_id),
    CONSTRAINT fk_chatbot_settings_chatbot
        FOREIGN KEY (chatbot_id)
        REFERENCES chatbots (chatbot_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;


-- =====================================
-- 6. CONVERSATIONS
-- =====================================

CREATE TABLE IF NOT EXISTS conversations (
    conversation_id INT NOT NULL AUTO_INCREMENT,
    chatbot_id INT NOT NULL,
    visitor_id VARCHAR(100) DEFAULT NULL,
    started_at TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (conversation_id),
    KEY idx_conversations_chatbot (chatbot_id),
    CONSTRAINT fk_conversations_chatbot
        FOREIGN KEY (chatbot_id)
        REFERENCES chatbots (chatbot_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;


-- =====================================
-- 7. MESSAGES
-- =====================================

CREATE TABLE IF NOT EXISTS messages (
    message_id INT NOT NULL AUTO_INCREMENT,
    conversation_id INT NOT NULL,
    sender ENUM('user','bot') NOT NULL,
    message_text TEXT NOT NULL,
    created_at TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (message_id),
    KEY idx_messages_conversation (conversation_id),
    CONSTRAINT fk_messages_conversation
        FOREIGN KEY (conversation_id)
        REFERENCES conversations (conversation_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;


-- =====================================
-- 8. KNOWLEDGE SOURCES
-- =====================================

CREATE TABLE IF NOT EXISTS knowledge_sources (
    source_id INT NOT NULL AUTO_INCREMENT,
    chatbot_id INT NOT NULL,
    source_type ENUM('text','file','website') NOT NULL,
    source_name VARCHAR(255) DEFAULT NULL,
    source_content LONGTEXT,
    processing_status ENUM('pending','processed','failed')
        DEFAULT 'pending',
    created_at TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (source_id),
    KEY idx_knowledge_chatbot (chatbot_id),
    CONSTRAINT fk_knowledge_sources_chatbot
        FOREIGN KEY (chatbot_id)
        REFERENCES chatbots (chatbot_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;


-- =====================================
-- 9. USAGE RECORDS
-- =====================================

CREATE TABLE IF NOT EXISTS usage_records (
    usage_id INT NOT NULL AUTO_INCREMENT,
    chatbot_id INT NOT NULL,
    total_messages INT DEFAULT 0,
    recorded_at TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (usage_id),
    KEY idx_usage_chatbot (chatbot_id),
    CONSTRAINT fk_usage_records_chatbot
        FOREIGN KEY (chatbot_id)
        REFERENCES chatbots (chatbot_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;


CREATE TABLE IF NOT EXISTS knowledge_chunks (
    chunk_id INT NOT NULL AUTO_INCREMENT,
    source_id INT NOT NULL,
    chatbot_id INT NOT NULL,
    chunk_index INT NOT NULL,
    chunk_text LONGTEXT NOT NULL,
    embedding JSON DEFAULT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    PRIMARY KEY (chunk_id),

    UNIQUE KEY unique_source_chunk (source_id, chunk_index),
    KEY idx_chatbot_id (chatbot_id),

    CONSTRAINT fk_chunk_source
        FOREIGN KEY (source_id)
        REFERENCES knowledge_sources (source_id)
        ON DELETE CASCADE,

    CONSTRAINT fk_chunk_chatbot
        FOREIGN KEY (chatbot_id)
        REFERENCES chatbots (chatbot_id)
        ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;