USE kinzo_db;

-- =====================================
-- CHATBOTS
-- =====================================

CREATE TABLE IF NOT EXISTS chatbots (
    chatbot_id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    business_id BIGINT UNSIGNED NOT NULL,
    name VARCHAR(150) NOT NULL,
    description TEXT,
    status VARCHAR(20) NOT NULL DEFAULT 'draft',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_chatbots_business (business_id),
    INDEX idx_chatbots_status (business_id, status)
);


-- =====================================
-- CONVERSATIONS
-- =====================================

CREATE TABLE IF NOT EXISTS conversations (
    conversation_id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    chatbot_id BIGINT UNSIGNED NOT NULL,
    visitor_id VARCHAR(100),
    status VARCHAR(30) NOT NULL DEFAULT 'open',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_conversations_chatbot (chatbot_id),
    INDEX idx_conversations_created (created_at)
);


-- =====================================
-- MESSAGES
-- =====================================

CREATE TABLE IF NOT EXISTS messages (
    message_id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    conversation_id BIGINT UNSIGNED NOT NULL,
    sender VARCHAR(30) NOT NULL,
    message_text TEXT,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_messages_conversation (conversation_id),
    INDEX idx_messages_created (created_at)
);


-- =====================================
-- KNOWLEDGE SOURCES
-- =====================================

CREATE TABLE IF NOT EXISTS knowledge_sources (
    source_id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    chatbot_id BIGINT UNSIGNED NOT NULL,
    name VARCHAR(255) NOT NULL,
    source_type VARCHAR(50),
    status VARCHAR(30) NOT NULL DEFAULT 'pending',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_knowledge_chatbot (chatbot_id)
);


-- =====================================
-- WORKSPACE ACTIVITY
-- =====================================

CREATE TABLE IF NOT EXISTS workspace_activities (
    activity_id BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    business_id BIGINT UNSIGNED NOT NULL,
    user_id BIGINT UNSIGNED,
    activity_type VARCHAR(100) NOT NULL,
    description VARCHAR(500) NOT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_activity_business (business_id, created_at)
);