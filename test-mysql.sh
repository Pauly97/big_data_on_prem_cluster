#!/bin/bash

# ============================================================================
# MySQL Setup Verification Script
# ============================================================================
# Tests MySQL initialization and data persistence
# Run after: docker-compose up -d mysql
# ============================================================================

set -e

echo ""
echo "🧪 MySQL Setup Verification"
echo "=============================="
echo ""

# Color codes for output
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if MySQL container is running
echo "📍 Checking if MySQL container is running..."
if docker ps --filter "name=mysql" --filter "status=running" --format='{{.Names}}' | grep -q "^mysql$"; then
    echo -e "${GREEN}✅ MySQL container is running${NC}"
else
    echo -e "${RED}❌ MySQL container is not running${NC}"
    echo "Start it with: docker-compose up -d mysql"
    exit 1
fi

# Wait for MySQL to be ready
echo ""
echo "📍 Waiting for MySQL to be ready..."
for i in {1..30}; do
    if docker exec mysql mysqladmin ping -u root -proot &> /dev/null; then
        echo -e "${GREEN}✅ MySQL is ready${NC}"
        break
    fi
    if [ $i -eq 30 ]; then
        echo -e "${RED}❌ MySQL did not become ready in time${NC}"
        exit 1
    fi
    echo "   Attempt $i/30..."
    sleep 1
done

echo ""
echo "📍 Verifying Databases..."
DATABASES=$(docker exec mysql mysql -u root -proot -e "SHOW DATABASES;" 2>&1 | grep -E "empoffice|ordersproducts|custpayments" || true)

if echo "$DATABASES" | grep -q "empoffice"; then
    echo -e "${GREEN}✅ empoffice database exists${NC}"
else
    echo -e "${RED}❌ empoffice database NOT found${NC}"
fi

if echo "$DATABASES" | grep -q "custpayments"; then
    echo -e "${GREEN}✅ custpayments database exists${NC}"
else
    echo -e "${RED}❌ custpayments database NOT found${NC}"
fi

echo ""
echo "📍 Verifying Tables..."

# Check empoffice tables
EMPOFFICE_TABLES=$(docker exec mysql mysql -u root -proot -D empoffice -e "SHOW TABLES;" 2>&1 | grep -E "employees|offices" || true)
if echo "$EMPOFFICE_TABLES" | grep -q "employees"; then
    echo -e "${GREEN}✅ employees table exists${NC}"
else
    echo -e "${RED}❌ employees table NOT found${NC}"
fi

if echo "$EMPOFFICE_TABLES" | grep -q "offices"; then
    echo -e "${GREEN}✅ offices table exists${NC}"
else
    echo -e "${RED}❌ offices table NOT found${NC}"
fi

# Check custpayments tables
CUSTPAYMENTS_TABLES=$(docker exec mysql mysql -u root -proot -D custpayments -e "SHOW TABLES;" 2>&1 | grep -E "customers|payments" || true)
if echo "$CUSTPAYMENTS_TABLES" | grep -q "customers"; then
    echo -e "${GREEN}✅ customers table exists${NC}"
else
    echo -e "${RED}❌ customers table NOT found${NC}"
fi

if echo "$CUSTPAYMENTS_TABLES" | grep -q "payments"; then
    echo -e "${GREEN}✅ payments table exists${NC}"
else
    echo -e "${RED}❌ payments table NOT found${NC}"
fi

echo ""
echo "📍 Checking Data..."

# Count employees
EMP_COUNT=$(docker exec mysql mysql -u root -proot -D empoffice -e "SELECT COUNT(*) FROM employees;" 2>&1 | tail -1)
echo -e "   Employees: ${GREEN}$EMP_COUNT records${NC}"

# Count customers
CUST_COUNT=$(docker exec mysql mysql -u root -proot -D custpayments -e "SELECT COUNT(*) FROM customers;" 2>&1 | tail -1)
echo -e "   Customers: ${GREEN}$CUST_COUNT records${NC}"

# Count payments
PAY_COUNT=$(docker exec mysql mysql -u root -proot -D custpayments -e "SELECT COUNT(*) FROM payments;" 2>&1 | tail -1)
echo -e "   Payments: ${GREEN}$PAY_COUNT records${NC}"

echo ""
echo "📍 Verifying User Access..."

# Test retail user connection
if docker exec mysql mysql -u retail -pRoot123$ -e "SHOW DATABASES;" &> /dev/null; then
    echo -e "${GREEN}✅ retail user can connect${NC}"
else
    echo -e "${RED}❌ retail user connection failed${NC}"
fi

echo ""
echo "📍 Checking Volume..."

# Check if mysql_data volume exists
if docker volume ls --filter "name=mysql_data" --format='{{.Name}}' | grep -q "^mysql_data$"; then
    VOLUME_SIZE=$(docker volume inspect mysql_data --format='{{.Mountpoint}}' 2>/dev/null | xargs du -sh 2>/dev/null | awk '{print $1}' || echo "unknown")
    echo -e "${GREEN}✅ mysql_data volume exists${NC}"
    echo -e "   Volume size: ${YELLOW}$VOLUME_SIZE${NC}"
else
    echo -e "${YELLOW}⚠️  mysql_data volume NOT found${NC}"
fi

echo ""
echo "=============================="
echo -e "${GREEN}✅ MySQL Setup Verification Complete!${NC}"
echo "=============================="
echo ""
echo "Next steps:"
echo "1. Connect to MySQL: docker exec -it mysql mysql -u root -proot"
echo "2. Test queries:"
echo "   - USE empoffice; SELECT * FROM employees LIMIT 5;"
echo "   - USE custpayments; SELECT * FROM customers LIMIT 5;"
echo "3. Test data persistence:"
echo "   - Stop: docker stop mysql"
echo "   - Start: docker start mysql"
echo "   - Verify data still exists (run this script again)"
echo ""
