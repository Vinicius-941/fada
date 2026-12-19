-- FADA 2.0 | MySQL 8.0.16+
SET NAMES utf8mb4;
CREATE DATABASE IF NOT EXISTS fada CHARACTER SET utf8mb4;
USE fada;

-- A data de nascimento desconhecida fica nula.
CREATE TABLE IF NOT EXISTS clients (
    client_id INT NOT NULL AUTO_INCREMENT PRIMARY KEY,
    client_name VARCHAR(100) NOT NULL,
    client_dob DATE NULL,
    client_city VARCHAR(70) NOT NULL,
    client_fu VARCHAR(2) NOT NULL,
    client_nationality VARCHAR(50) NOT NULL DEFAULT 'Brasil',
    client_monthly_income DECIMAL(10,2) NOT NULL DEFAULT 0.00,
    client_job VARCHAR(70) NOT NULL,
    CHECK (client_monthly_income >= 0),
    CHECK (CHAR_LENGTH(client_fu) = 2)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS categories (
    category_id INT AUTO_INCREMENT PRIMARY KEY,
    category_name VARCHAR(80) NOT NULL UNIQUE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS payment_methods (
    payment_method_id INT AUTO_INCREMENT PRIMARY KEY,
    payment_method_name VARCHAR(60) NOT NULL UNIQUE
) ENGINE=InnoDB;

-- Uma conta tem um titular neste modelo.
CREATE TABLE IF NOT EXISTS accounts (
    account_id INT AUTO_INCREMENT PRIMARY KEY,
    client_id INT NOT NULL,
    account_type VARCHAR(40) NOT NULL,
    balance DECIMAL(15,2) NOT NULL DEFAULT 0,
    credit_limit DECIMAL(15,2) NOT NULL DEFAULT 0,
    opened_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    account_status ENUM('ACTIVE','BLOCKED','CLOSED') NOT NULL DEFAULT 'ACTIVE',
    CHECK (credit_limit >= 0),
    FOREIGN KEY (client_id) REFERENCES clients(client_id)
) ENGINE=InnoDB;

-- Cada linha representa uma compra.
CREATE TABLE IF NOT EXISTS transactions (
    transaction_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    account_id INT NOT NULL,
    category_id INT NOT NULL,
    payment_method_id INT NOT NULL,
    transaction_at DATETIME NOT NULL,
    amount DECIMAL(15,2) NOT NULL,
    city VARCHAR(70) NOT NULL,
    state_code CHAR(2) NOT NULL,
    transaction_status ENUM('PENDING','APPROVED','DECLINED','REVERSED') NOT NULL,
    CHECK (amount > 0),
    INDEX ix_account_time (account_id, transaction_at),
    INDEX ix_transaction_time (transaction_at),
    FOREIGN KEY (account_id) REFERENCES accounts(account_id),
    FOREIGN KEY (category_id) REFERENCES categories(category_id),
    FOREIGN KEY (payment_method_id) REFERENCES payment_methods(payment_method_id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS risk_analyses (
    analysis_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    transaction_id BIGINT NOT NULL,
    analyzed_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
    model_version VARCHAR(40) NOT NULL,
    risk_score SMALLINT UNSIGNED NOT NULL,
    risk_level ENUM('LOW','MEDIUM','HIGH','CRITICAL') NOT NULL,
    customer_avg_amount DECIMAL(15,2),
    amount_vs_customer_avg DECIMAL(20,4),
    INDEX ix_transaction_analysis (transaction_id, analyzed_at),
    FOREIGN KEY (transaction_id) REFERENCES transactions(transaction_id)
) ENGINE=InnoDB;

-- Uma regra pode disparar em varias analises.
CREATE TABLE IF NOT EXISTS risk_rules (
    rule_id INT AUTO_INCREMENT PRIMARY KEY,
    rule_code VARCHAR(80) NOT NULL UNIQUE,
    rule_description VARCHAR(255) NOT NULL
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS investigations (
    investigation_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    transaction_id BIGINT NOT NULL UNIQUE,
    investigation_status ENUM('OPEN','IN_REVIEW','CLOSED') NOT NULL DEFAULT 'OPEN',
    fraud_confirmed BOOLEAN NULL,
    loss_amount DECIMAL(15,2) NULL,
    opened_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    closed_at DATETIME NULL,
    CHECK (fraud_confirmed IN (0,1)),
    CHECK (loss_amount >= 0),
    CHECK (closed_at IS NULL OR closed_at >= opened_at),
    FOREIGN KEY (transaction_id) REFERENCES transactions(transaction_id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS alerts (
    rule_id INT NOT NULL,
    analysis_id BIGINT NOT NULL,
    points_added INT NOT NULL,
    alert_description VARCHAR(70) NOT NULL,
    CONSTRAINT fk_alert_rules FOREIGN KEY (rule_id) REFERENCES risk_rules(rule_id) ON DELETE RESTRICT,
    CONSTRAINT fk_alert_analysis FOREIGN KEY (analysis_id) REFERENCES risk_analyses(analysis_id) ON DELETE RESTRICT,
    PRIMARY KEY (rule_id, analysis_id)
) ENGINE=InnoDB;
