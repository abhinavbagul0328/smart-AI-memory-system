CXX = g++
CXXFLAGS = -O3 -mavx2 -mfma -fopenmp -std=c++17 -Wall -Wextra -I/usr/include
LDFLAGS = -lpqxx -lpq -lpthread

SRCS = src/main.cpp
TARGET = smart_memory_api

all: $(TARGET)

$(TARGET): $(SRCS)
	$(CXX) $(CXXFLAGS) -o $(TARGET) $(SRCS) $(LDFLAGS)

clean:
	rm -f $(TARGET)
