#pragma once

#include <pqxx/pqxx>
#include <string>
#include <vector>
#include <iostream>
#include <unordered_set>

class DatabaseManager {
    std::string conn_str;
    std::unordered_set<std::string> cached_api_keys;

public:
    DatabaseManager() {
        const char* host = std::getenv("DB_HOST");
        const char* user = std::getenv("DB_USER");
        const char* pass = std::getenv("DB_PASS");
        const char* name = std::getenv("DB_NAME");
        const char* port = std::getenv("DB_PORT");
        
        conn_str = "host=" + std::string(host ? host : "db") +
                   " user=" + std::string(user ? user : "admin") +
                   " password=" + std::string(pass ? pass : "secretpassword") +
                   " dbname=" + std::string(name ? name : "smart_memory") +
                   " port=" + std::string(port ? port : "5432");
    }

    bool initialize() {
        try {
            pqxx::connection c(conn_str);
            pqxx::work w(c);
            
            // Enable vector extension
            w.exec("CREATE EXTENSION IF NOT EXISTS vector;");
            
            // Create API Keys table
            w.exec("CREATE TABLE IF NOT EXISTS api_keys ("
                   "id SERIAL PRIMARY KEY, "
                   "api_key VARCHAR(255) UNIQUE NOT NULL, "
                   "description TEXT, "
                   "created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP"
                   ");");

            // Create Vector Memory Nodes table
            w.exec("CREATE TABLE IF NOT EXISTS memory_nodes ("
                   "id SERIAL PRIMARY KEY, "
                   "partition_id VARCHAR(255) UNIQUE NOT NULL, "
                   "metadata JSONB, "
                   "embedding vector(384)"
                   ");");

            w.commit();
            std::cout << "Database schema initialized successfully." << std::endl;
            
            // Seed a default API key if empty
            ensure_default_api_key();
            load_api_keys();
            return true;
        } catch (const std::exception &e) {
            std::cerr << "DB Init Error: " << e.what() << std::endl;
            return false;
        }
    }

    void ensure_default_api_key() {
        try {
            pqxx::connection c(conn_str);
            pqxx::work w(c);
            pqxx::result r = w.exec("SELECT count(*) FROM api_keys;");
            if (r[0][0].as<int>() == 0) {
                w.exec("INSERT INTO api_keys (api_key, description) VALUES ('sk-test-super-secret-key', 'Default Admin Key');");
                w.commit();
                std::cout << "Created default API key: sk-test-super-secret-key" << std::endl;
            }
        } catch (const std::exception &e) {
            std::cerr << "Key Error: " << e.what() << std::endl;
        }
    }

    void load_api_keys() {
        try {
            pqxx::connection c(conn_str);
            pqxx::work w(c);
            pqxx::result r = w.exec("SELECT api_key FROM api_keys;");
            cached_api_keys.clear();
            for (auto const& row : r) {
                cached_api_keys.insert(row[0].as<std::string>());
            }
            std::cout << "Loaded " << cached_api_keys.size() << " API keys into fast memory." << std::endl;
        } catch (const std::exception &e) {
            std::cerr << "Load Keys Error: " << e.what() << std::endl;
        }
    }

    bool validate_api_key(const std::string& key) {
        return cached_api_keys.find(key) != cached_api_keys.end();
    }
    
    // Ingests node metadata into the vector DB
    bool insert_memory_node(const std::string& partition_id, const std::string& json_metadata, const std::vector<float>& embedding) {
        try {
            pqxx::connection c(conn_str);
            pqxx::work w(c);
            
            // Format vector for postgres [0.1, 0.2, ...]
            std::string vec_str = "[";
            for (size_t i = 0; i < embedding.size(); ++i) {
                vec_str += std::to_string(embedding[i]);
                if (i < embedding.size() - 1) vec_str += ",";
            }
            vec_str += "]";
            
            w.exec_params(
                "INSERT INTO memory_nodes (partition_id, metadata, embedding) VALUES ($1, $2, $3) "
                "ON CONFLICT (partition_id) DO UPDATE SET metadata = EXCLUDED.metadata, embedding = EXCLUDED.embedding;",
                partition_id,
                json_metadata,
                vec_str
            );
            w.commit();
            return true;
        } catch (const std::exception &e) {
            std::cerr << "Insert Node Error: " << e.what() << std::endl;
            return false;
        }
    }
};
