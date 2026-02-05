#!/bin/bash

# ============================================================================
# MySQL Reset Script for WSL/Docker
# ============================================================================
# This script safely resets MySQL for a fresh initialization
# Use this if MySQL containers fail or you want a clean start
# ============================================================================

set -e

echo "🛑 MySQL Reset Script"
echo "=============================="
echo ""

# Check if Docker is running
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed or not in PATH"
    exit 1
fi

# Stop MySQL container
echo "📍 Stopping MySQL container..."
if docker ps --filter "name=mysql" --format='{{.Names}}' | grep -q "^mysql$"; then
    docker stop mysql 2>/dev/null || true
    echo "✅ MySQL container stopped"
else
    echo "ℹ️  MySQL container not running"
fi

# Remove MySQL container
echo "📍 Removing MySQL container..."
if docker ps -a --filter "name=mysql" --format='{{.Names}}' | grep -q "^mysql$"; then
    docker rm mysql 2>/dev/null || true
    echo "✅ MySQL container removed"
fi

# Remove MySQL volume
echo "📍 Removing MySQL data volume..."
if docker volume ls --filter "name=mysql_data" --format='{{.Name}}' | grep -q "^mysql_data$"; then
    docker volume rm mysql_data 2>/dev/null || true
    echo "✅ MySQL data volume removed"
fi

# Remove local MySQL directory if it exists (optional - commented out to be safe)
# echo "📍 Removing local MySQL directory..."
# if [ -d "./lcVolm/mysql" ]; then
#     rm -rf ./lcVolm/mysql
#     echo "✅ Local MySQL directory removed"
# fi

echo ""
echo "✅ MySQL Reset Complete!"
echo "=============================="
echo ""
echo "Next steps:"
echo "1. Start containers: docker-compose up -d mysql"
echo "2. Wait for MySQL to initialize (check logs): docker logs mysql"
echo "3. Connect to MySQL: docker exec -it mysql mysql -u root -proot"
echo "4. Verify databases:"
echo "   - SHOW DATABASES;"
echo ""
