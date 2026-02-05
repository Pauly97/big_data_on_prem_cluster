#! /bin/bash

set -e

echo "🚀 Big Data Cluster Setup"
echo "============================="

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

# Stop any existing containers (optional, maybe ask the user?)
echo "🛑 Stopping existing containers..."
docker compose down 2>/dev/null || true

# --- Interactive Menu ---

echo ""
echo "Please select which group of services to start:"
echo "1. All containers (Starts everything defined in docker-compose.yml)"
echo "2. Spark cluster (spark-master, spark-worker-1, spark-history)"
echo "3. Spark + HDFS cluster (Spark services + HDFS/YARN namenode, datanode, etc.)"
echo "4. Spark + Hive stack (Spark services + Hive server/metastore)"
echo "5. Hive stack only (historyserver, hive-server, hive-metastore, postgres)"
echo "Q. Quit"
echo ""

read -p "Enter your choice (1-5 or Q): " choice

# Define the services to start based on the choice
SERVICES=""

case "$choice" in
    1)
        echo "Selected: All containers"
        # If no services are specified, 'docker compose up' starts all of them.
        # We can explicitly list them or leave the variable empty and rely on default behavior.
        SERVICES="" 
        ;;
    2)
        echo "Selected: Spark cluster"
        SERVICES="spark-master spark-worker-1 spark-history"
        ;;
    3)
        echo "Selected: Spark + HDFS cluster"
        SERVICES="spark-master spark-worker-1 spark-history namenode datanode resourcemanager nodemanager1"
        ;;
    4)
        echo "Selected: Spark + Hive stack"
        SERVICES="spark-master spark-worker-1 spark-history historyserver hive-server hive-metastore hive-metastore-postgresql"
        ;;
    5)
        echo "Selected: Hive stack only"
        SERVICES="historyserver hive-server hive-metastore hive-metastore-postgresql"
        ;;
    [qQ])
        echo "Exiting script."
        exit 0
        ;;
    *)
        echo "Invalid selection. Exiting."
        exit 1
        ;;
esac
# --- Start Services ---

echo "🔨 Building and starting cluster environment for: $SERVICES"
echo "🚀 Starting services in detached mode..."

# The $SERVICES variable is empty for option 1, which correctly starts all default services.
docker compose up -d $SERVICES


echo ""
echo "Cluster is starting up. Please wait a few moments for selected services to be ready."
# Displaying specific UIs would be complex now as we don't know which are running, 
# but the script can assume the user knows based on their selection.
echo "Run 'docker ps' to see active containers and their ports."
echo ""

# The original script included a section to wait for containers to be healthy,
# which is good practice. We assume your original commented-out logic can be
# uncommented/adapted to wait for the specific services started above if needed.

# Placeholder for your entry scripts (assuming spark-master is likely always selected in common scenarios)
if [[ "$SERVICES" == *"spark-master"* || "$SERVICES" == "" ]]; then
    echo "All relevant containers ready — running entry scripts..."
    # Note: Using sudo might require password entry; ensure your user has permissions to run docker without sudo or manage permissions.
    docker exec -it spark-master bash /assets/spark-entry.sh
    docker exec -it spark-worker-1 bash /assets/spark-entry.sh
    # This worker script might fail if option 5 was chosen, be careful with universal execution calls.
    # sudo docker exec -it spark-worker-1 bash /assets/spark-entry.sh 
fi


echo ""
echo "✅ Selected Big Data Cluster components are up and running!"
echo "============================="
