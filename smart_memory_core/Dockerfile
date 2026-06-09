FROM ubuntu:24.04

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y \
    build-essential \
    g++ \
    make \
    wget \
    libpq-dev \
    libpqxx-dev \
    libasio-dev \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Download Crow (header-only)
RUN wget https://github.com/CrowCpp/Crow/releases/download/v1.0+5/crow_all.h -O /usr/include/crow.h

# Download JSON for Modern C++ (nlohmann/json)
RUN wget https://github.com/nlohmann/json/releases/download/v3.11.2/json.hpp -O /usr/include/nlohmann_json.hpp

COPY src/ ./src/
COPY Makefile .

RUN make

EXPOSE 8080

CMD ["./smart_memory_api"]
