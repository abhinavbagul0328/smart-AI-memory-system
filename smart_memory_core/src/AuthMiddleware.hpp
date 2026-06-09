#pragma once

#include <crow.h>
#include "DatabaseManager.hpp"

// Global pointer to DB manager so middleware can access it
extern DatabaseManager* g_db;

struct AuthMiddleware {
    struct context {};

    void before_handle(crow::request& req, crow::response& res, context& ctx) {
        std::string auth_header = req.get_header_value("Authorization");
        
        // Fast path rejection
        if (auth_header.empty() || auth_header.substr(0, 7) != "Bearer ") {
            res.code = 401;
            res.write("{\"error\": \"Unauthorized - Missing or invalid Authorization header\"}");
            res.end();
            return;
        }

        std::string api_key = auth_header.substr(7);
        
        // O(1) fast memory lookup
        if (g_db && !g_db->validate_api_key(api_key)) {
            res.code = 401;
            res.write("{\"error\": \"Unauthorized - Invalid API Key\"}");
            res.end();
            return;
        }
    }

    void after_handle(crow::request& req, crow::response& res, context& ctx) {}
};
