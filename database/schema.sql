
CREATE DATABASE IF NOT EXISTS kinzo_db;

USE kinzo_db;


-- 1. Users
CREATE TABLE IF NOT EXISTS users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);


-- 2. Businesses
CREATE TABLE IF NOT EXISTS businesses (
    business_id INT AUTO_INCREMENT PRIMARY KEY,
    business_name VARCHAR(150) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);


-- 3. Business Members
CREATE TABLE IF NOT EXISTS business_members (
    member_id INT AUTO_INCREMENT PRIMARY KEY,
    business_id INT NOT NULL,
    user_id INT NOT NULL,
    role VARCHAR(30) DEFAULT 'owner',

    FOREIGN KEY (business_id) REFERENCES businesses(business_id),
    FOREIGN KEY (user_id) REFERENCES users(user_id),

    UNIQUE (business_id, user_id)
);


-- 4. Chatbots
CREATE TABLE IF NOT EXISTS chatbots (
    chatbot_id INT AUTO_INCREMENT PRIMARY KEY,
    business_id INT NOT NULL,
    chatbot_name VARCHAR(100) NOT NULL,
    description TEXT,
    status ENUM('active', 'inactive') DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (business_id) REFERENCES businesses(business_id)
);


-- 5. Chatbot Settings
CREATE TABLE IF NOT EXISTS chatbot_settings (
    setting_id INT AUTO_INCREMENT PRIMARY KEY,
    chatbot_id INT NOT NULL UNIQUE,
    welcome_message TEXT,
    bot_personality VARCHAR(100) DEFAULT 'Friendly',
    primary_color VARCHAR(20) DEFAULT '#10B981',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (chatbot_id) REFERENCES chatbots(chatbot_id)
);


-- 6. Knowledge Sources
CREATE TABLE IF NOT EXISTS knowledge_sources (
    source_id INT AUTO_INCREMENT PRIMARY KEY,
    chatbot_id INT NOT NULL,
    source_type ENUM('text', 'file', 'website') NOT NULL,
    source_name VARCHAR(255),
    source_content LONGTEXT,
    processing_status ENUM('pending', 'processed', 'failed') DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (chatbot_id) REFERENCES chatbots(chatbot_id)
);


-- 7. Conversations
CREATE TABLE IF NOT EXISTS conversations (
    conversation_id INT AUTO_INCREMENT PRIMARY KEY,
    chatbot_id INT NOT NULL,
    visitor_id VARCHAR(100),
    started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (chatbot_id) REFERENCES chatbots(chatbot_id)
);


-- 8. Messages
CREATE TABLE IF NOT EXISTS messages (
    message_id INT AUTO_INCREMENT PRIMARY KEY,
    conversation_id INT NOT NULL,
    sender ENUM('user', 'bot') NOT NULL,
    message_text TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (conversation_id) REFERENCES conversations(conversation_id)
);


-- 9. Usage Records
CREATE TABLE IF NOT EXISTS usage_records (
    usage_id INT AUTO_INCREMENT PRIMARY KEY,
    chatbot_id INT NOT NULL,
    total_messages INT DEFAULT 0,
    recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (chatbot_id) REFERENCES chatbots(chatbot_id)
);
