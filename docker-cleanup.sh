# Step 1. Check what’s using space
docker system df

# Step 2. Remove unused containers, images, and networks
docker system prune -a --volumes -f

# Step 3. Remove specific containers or images if needed

docker container prune -f

docker image prune -a -f

# Step 4. Clean up dangling volumes
docker volume prune -f

# Step 5. Clean up specific volumes if needed
docker volume rm <volume_name>

docker network prune

# Step 6. Clean up build cache
docker builder prune


# Step 7. Clean up everything
docker system prune