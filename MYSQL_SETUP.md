# MySQL Setup & Data Persistence Guide

This document explains the MySQL setup for the Big Data Cluster, including automatic initialization and data persistence for WSL environments.

## Quick Start

### 1. Start MySQL Container

```bash
# Start only MySQL
docker-compose up -d mysql

# Or start entire cluster with dev menu
./dev-start.sh
# Select option 4 or 5 to include MySQL
```

### 2. Verify Initialization

```bash
# Run comprehensive verification
chmod +x test-mysql.sh
./test-mysql.sh

# Or check manually
docker logs mysql | tail -50
```

### 3. Connect and Query

```bash
# As root user
docker exec -it mysql mysql -u root -proot

# As retail user
docker exec -it mysql mysql -u retail -pRoot123$

# Single query
docker exec mysql mysql -u root -proot -e "SHOW DATABASES;"
```

## What Gets Initialized

### Databases Created

| Database | Purpose | Tables |
|----------|---------|--------|
| `empoffice` | Employee and office data | employees, offices |
| `custpayments` | Customer and payment data | customers, payments |
| `ordersproducts` | Reserved for future use | (empty) |

### Users Created

| User | Password | Privileges |
|------|----------|-----------|
| `root` | `root` | All (`*.*`) |
| `retail` | `Root123$` | All three databases |

### Data Inserted

- **Employees**: 23 sample records with organizational hierarchy
- **Offices**: 7 office locations across different countries
- **Customers**: 10 sample customer records
- **Payments**: 10 sample payment transactions

## How Initialization Works

### Execution Flow

1. **Container Start**: MySQL 8.0 container starts
2. **Scripts Executed**: Files in `/docker-entrypoint-initdb.d` run alphabetically
3. **Order of Execution**:
   - `01-init-databases.sql` - Creates databases and users
   - `02-empoffice-tables.sql` - Creates employee/office data
   - `03-custpayments-tables.sql` - Creates customer/payment data

### Configuration Applied

```bash
# MySQL starts with these options (from docker-compose.yml):
--default-authentication-plugin=mysql_native_password
--character-set-server=utf8mb4
--collation-server=utf8mb4_unicode_ci
--sql-mode=STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION
```

## Data Persistence

### Volume Management

**Before Fix (Problematic):**
```yaml
volumes:
  - ./lcVolm/mysql:/var/lib/mysql  # ❌ Bind mount causes permission issues in WSL
```

**After Fix (Recommended):**
```yaml
volumes:
  - mysql_data:/var/lib/mysql  # ✅ Docker-managed volume for WSL compatibility
```

### How Persistence Works

1. **Docker Volume**: `mysql_data` is a Docker-managed volume
2. **Location**: Data stored in Docker's volume directory (managed by Docker)
3. **Durability**: Data persists across container restarts
4. **Access**: Only accessible via `docker exec` or database clients

### Test Persistence

```bash
# 1. Insert test data
docker exec mysql mysql -u root -proot -D custpayments -e \
  "INSERT INTO customers VALUES (999, 'Test Co', 'Test', 'User', '555-1234', '123 Main', NULL, 'TestCity', 'TX', '12345', 'USA', NULL, 0);"

# 2. Stop container
docker stop mysql

# 3. Start container again
docker start mysql

# 4. Verify data still exists
docker exec mysql mysql -u root -proot -D custpayments -e \
  "SELECT * FROM customers WHERE customerNumber = 999;"

# Should show your test record!
```

## Troubleshooting

### MySQL Won't Start

```bash
# Check logs
docker logs mysql | tail -100

# Common WSL Issues:
# - "World-writable config file" - Use docker volume instead of bind mount
# - "Table 'mysql.plugin' doesn't exist" - Container didn't initialize properly
# - "Could not set file permission" - Permission issue with volume

# Solution: Reset MySQL
./mysql-reset.sh
docker-compose up -d mysql
./test-mysql.sh
```

### Data Not Persisting

```bash
# Check if volume exists
docker volume ls | grep mysql_data

# Check volume mount path
docker inspect mysql | grep -A 10 "Mounts"

# If using bind mount instead of volume:
# Update docker-compose.yml to use 'mysql_data:' instead of './lcVolm/mysql:'
```

### Permission Denied Errors

```bash
# Root cause: WSL bind mounts have permission issues
# Solution: Already fixed in docker-compose.yml (uses Docker volume)

# If you still see errors:
docker volume rm mysql_data
./mysql-reset.sh
docker-compose up -d mysql
```

### Can't Connect to MySQL

```bash
# From host machine (Windows/WSL):
# Use docker exec (not direct connection)
docker exec -it mysql mysql -u root -proot

# From other containers:
# Use service name: mysql:3306
docker exec -it spark-master mysql -h mysql -u root -proot

# From Python/PySpark:
import pymysql
conn = pymysql.connect(
    host='mysql',  # Use service name
    user='retail',
    password='Root123$',
    database='custpayments'
)
```

## Advanced Operations

### Backup Database

```bash
# Backup single database
docker exec mysql mysqldump -u root -proot empoffice > empoffice_backup.sql

# Backup all databases
docker exec mysql mysqldump -u root -proot --all-databases > full_backup.sql

# With compression
docker exec mysql mysqldump -u root -proot empoffice | gzip > empoffice_backup.sql.gz
```

### Restore Database

```bash
# Restore from file
docker exec -i mysql mysql -u root -proot < empoffice_backup.sql

# From compressed file
gunzip < empoffice_backup.sql.gz | docker exec -i mysql mysql -u root -proot
```

### Modify Initialization Scripts

To add more tables or data:

1. Create new SQL file in `project-bucket/mysql/init/`
   - Name it with numeric prefix: `04-*.sql`, `05-*.sql`, etc.
   - Files execute alphabetically

2. Reset MySQL:
   ```bash
   ./mysql-reset.sh
   docker-compose up -d mysql
   ./test-mysql.sh
   ```

3. Verify new tables:
   ```bash
   docker exec mysql mysql -u root -proot -D database_name -e "SHOW TABLES;"
   ```

## Health Checks

MySQL includes a health check in docker-compose.yml:

```bash
# Check health status
docker ps | grep mysql

# Should show: "healthy" in STATUS column

# Manual health check
docker exec mysql mysqladmin ping -u root -proot
# Returns: mysqld is alive
```

## Security Notes

⚠️ **This setup is for development only!**

For production:
- Change default passwords
- Use strong, unique passwords
- Implement proper user roles and permissions
- Enable SSL/TLS for connections
- Use network isolation
- Implement backup and disaster recovery
- Monitor and log database access

## Performance Tips

For local development in WSL:

1. **Use Docker volumes** (not bind mounts) - Better I/O performance
2. **Allocate sufficient memory** to Docker Desktop
3. **Monitor container resource usage**:
   ```bash
   docker stats mysql
   ```
4. **Optimize MySQL for development**:
   - Disable sync-on-commit for faster writes (not for production!)
   - Increase buffer pool size if you have spare RAM

## References

- [MySQL Docker Official Image](https://hub.docker.com/_/mysql)
- [Docker Volumes Documentation](https://docs.docker.com/storage/volumes/)
- [WSL Docker Integration](https://docs.docker.com/desktop/windows/wsl/)
- [MySQL 8.0 Reference Manual](https://dev.mysql.com/doc/refman/8.0/en/)

## Support

For issues:

1. Check `CLAUDE.md` for cluster-wide setup
2. Review logs: `docker logs mysql`
3. Run verification: `./test-mysql.sh`
4. Reset if necessary: `./mysql-reset.sh`
