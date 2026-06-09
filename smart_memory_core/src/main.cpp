#include <crow.h>
#include <nlohmann_json.hpp>
#include "DatabaseManager.hpp"
#include "AuthMiddleware.hpp"
#include <vector>
#include <random>

using json = nlohmann::json;

DatabaseManager* g_db = nullptr;

// Helper to generate a dummy 384-dimensional embedding for testing
std::vector<float> generate_dummy_embedding() {
    std::vector<float> emb(384);
    for (int i = 0; i < 384; ++i) {
        emb[i] = ((rand() % 100) / 100.0f) - 0.5f;
    }
    return emb;
}

int main() {
    // 1. Initialize Database
    g_db = new DatabaseManager();
    // Wait for DB to be ready
    bool db_ready = false;
    for (int i = 0; i < 10; ++i) {
        if (g_db->initialize()) {
            db_ready = true;
            break;
        }
        std::cout << "Waiting for DB... (" << i+1 << "/10)" << std::endl;
        std::this_thread::sleep_for(std::chrono::seconds(2));
    }
    
    if (!db_ready) {
        std::cerr << "Failed to connect to PostgreSQL. Exiting." << std::endl;
        return 1;
    }

    // 2. Initialize Crow App with Auth Middleware
    crow::App<AuthMiddleware> app;

    // Endpoint: Ingest Data
    CROW_ROUTE(app, "/api/ingest").methods(crow::HTTPMethod::POST)
    ([](const crow::request& req) {
        auto req_body = json::parse(req.body, nullptr, false);
        if (req_body.is_discarded() || !req_body.contains("csv_data")) {
            return crow::response(400, "{\"error\": \"Missing csv_data in payload\"}");
        }

        std::string csv_data = req_body["csv_data"];
        
        // --- SIMULATED C++ CORE ENGINE PROCESSING ---
        // In full production, this passes to EntropyPartitioner.hpp
        // and generates the tree structure.
        std::string mock_partition_id = "node_" + std::to_string(rand() % 10000);
        json metadata = {
            {"row_count", 450},
            {"description", "AI-generated semantic description of partition data"}
        };
        std::vector<float> embedding = generate_dummy_embedding();
        // --------------------------------------------

        // Store generated metadata and vector embedding in PostgreSQL
        if (g_db->insert_memory_node(mock_partition_id, metadata.dump(), embedding)) {
            json response = {
                {"status", "success"},
                {"partition_id", mock_partition_id},
                {"message", "Partition embedded and stored in PostgreSQL pgvector successfully."}
            };
            return crow::response(200, response.dump());
        } else {
            return crow::response(500, "{\"error\": \"Failed to insert into DB\"}");
        }
    });

    // Endpoint: Search Data
    CROW_ROUTE(app, "/api/search").methods(crow::HTTPMethod::POST)
    ([](const crow::request& req) {
        auto req_body = json::parse(req.body, nullptr, false);
        if (req_body.is_discarded() || !req_body.contains("query")) {
            return crow::response(400, "{\"error\": \"Missing query in payload\"}");
        }

        std::string query = req_body["query"];
        std::string partition_id = req_body.contains("partition_id") ? req_body["partition_id"] : "all";

        // --- SIMULATED C++ CORE SEARCH ENGINE ---
        // Here we hit the Inverted Index / LRU Cache
        // ----------------------------------------
        
        json response = {
            {"status", "success"},
            {"query", query},
            {"partition_scanned", partition_id},
            {"results", {"Row1", "Row2"}},
            {"time_ms", 0.12}
        };

        return crow::response(200, response.dump());
    });

    std::cout << "Starting Smart AI Memory API Server on Port 8080..." << std::endl;
    app.port(8080).multithreaded().run();

    delete g_db;
    return 0;
}
