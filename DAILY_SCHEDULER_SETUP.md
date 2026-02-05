# Daily Retail Pipeline Scheduler Setup

This document provides instructions for setting up the retail pipeline to run daily.

## Option 1: Using Cron (Recommended for Linux/macOS)

### Setup Steps:

1. Make sure the `test.sh` script is executable:
   ```bash
   chmod +x /path/to/project-bucket/test.sh
   ```

2. Edit your crontab:
   ```bash
   crontab -e
   ```

3. Add one of the following cron job entries:

   **Run daily at 2 AM:**
   ```cron
   0 2 * * * /path/to/project-bucket/test.sh >> /var/log/retail_pipeline.log 2>&1
   ```

   **Run daily at 3 AM:**
   ```cron
   0 3 * * * /path/to/project-bucket/test.sh >> /var/log/retail_pipeline.log 2>&1
   ```

   **Run every 6 hours:**
   ```cron
   0 */6 * * * /path/to/project-bucket/test.sh >> /var/log/retail_pipeline.log 2>&1
   ```

   **Run every day at multiple times (2 AM, 8 AM, 2 PM, 8 PM):**
   ```cron
   0 2,8,14,20 * * * /path/to/project-bucket/test.sh >> /var/log/retail_pipeline.log 2>&1
   ```

4. Verify the cron job is added:
   ```bash
   crontab -l
   ```

5. Create the log directory if it doesn't exist:
   ```bash
   sudo mkdir -p /var/log
   sudo touch /var/log/retail_pipeline.log
   sudo chmod 666 /var/log/retail_pipeline.log
   ```

### To Remove Cron Job:
```bash
crontab -e
# Remove the line with the pipeline command
```

## Option 2: Using Python Scheduler

### Setup Steps:

1. Install required package:
   ```bash
   pip install schedule
   ```

2. Run the scheduler in the background:
   ```bash
   nohup python3 /path/to/project-bucket/daily_scheduler.py > /var/log/scheduler.log 2>&1 &
   ```

3. Test the scheduler immediately:
   ```bash
   python3 /path/to/project-bucket/daily_scheduler.py --now
   ```

4. To kill the scheduler:
   ```bash
   pkill -f daily_scheduler.py
   ```

### Running Scheduler as a Service (systemd):

1. Create a service file:
   ```bash
   sudo nano /etc/systemd/system/retail-pipeline-scheduler.service
   ```

2. Add the following content:
   ```ini
   [Unit]
   Description=Retail Pipeline Daily Scheduler
   After=network.target docker.service
   Wants=docker.service

   [Service]
   Type=simple
   User=root
   WorkingDirectory=/path/to/Data_Cluster/project-bucket
   ExecStart=/usr/bin/python3 daily_scheduler.py
   Restart=always
   RestartSec=10
   StandardOutput=journal
   StandardError=journal

   [Install]
   WantedBy=multi-user.target
   ```

3. Enable and start the service:
   ```bash
   sudo systemctl daemon-reload
   sudo systemctl enable retail-pipeline-scheduler
   sudo systemctl start retail-pipeline-scheduler
   ```

4. Check the service status:
   ```bash
   sudo systemctl status retail-pipeline-scheduler
   ```

5. View logs:
   ```bash
   sudo journalctl -u retail-pipeline-scheduler -f
   ```

## Option 3: Using Windows Task Scheduler (Windows Only)

1. Open Task Scheduler (taskschd.msc)

2. Create a new basic task:
   - Name: "Retail Pipeline Daily"
   - Trigger: Daily, set time (e.g., 2:00 AM)

3. Action:
   - Program: `C:\Windows\System32\bash.exe` (if using WSL)
   - Arguments: `-c "cd /path/to/project-bucket && ./test.sh"`

4. Click OK and finish

## Option 4: Using Apache Airflow (If Already Installed)

Create an Airflow DAG file in the dags directory:

```python
from airflow import DAG
from airflow.operators.bash_operator import BashOperator
from datetime import datetime, timedelta

default_args = {
    'owner': 'retail',
    'depends_on_past': False,
    'start_date': datetime(2025, 12, 15),
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

dag = DAG(
    'retail_pipeline_daily',
    default_args=default_args,
    description='Daily Retail Pipeline Execution',
    schedule_interval='0 2 * * *',  # Run at 2 AM daily
)

run_pipeline = BashOperator(
    task_id='run_retail_pipeline',
    bash_command='/path/to/project-bucket/test.sh',
    dag=dag,
)
```

## Monitoring and Logging

### Check logs (cron):
```bash
tail -f /var/log/retail_pipeline.log
```

### Check logs (systemd service):
```bash
sudo journalctl -u retail-pipeline-scheduler -f
```

### Check Docker logs (if pipeline fails):
```bash
docker logs spark-master | tail -100
docker logs mysql | tail -50
```

## Troubleshooting

### Pipeline fails to run:
1. Check Docker containers are running:
   ```bash
   docker ps | grep -E "spark-master|mysql|namenode"
   ```

2. Start containers if stopped:
   ```bash
   docker-compose up -d
   ```

3. Check test.sh is executable:
   ```bash
   chmod +x /path/to/project-bucket/test.sh
   ```

### Connection errors:
1. Verify MySQL is running:
   ```bash
   docker exec mysql mysql -u root -proot -e "SELECT 1"
   ```

2. Verify Spark master is accessible:
   ```bash
   docker exec spark-master /spark/bin/spark-shell --master spark://spark-master:7077 --version
   ```

### Permissions errors:
1. Ensure log directory is writable:
   ```bash
   sudo chmod 777 /var/log
   sudo chmod 666 /var/log/retail_pipeline.log
   ```

2. Ensure test.sh is executable by the scheduler user:
   ```bash
   chmod +x /path/to/project-bucket/test.sh
   ```

## Default Schedule

The default schedule for the pipeline is **2:00 AM daily**.

To change the schedule time, modify the `schedule_pipeline("02:00")` call in `daily_scheduler.py` or adjust the cron expression.

## Verification

To verify the scheduler is working:

1. **Cron:** Check `/var/log/retail_pipeline.log` for execution logs
2. **Python Scheduler:** Check `/var/log/scheduler.log` or systemd journal
3. **Airflow:** Check Airflow UI for DAG execution

## Support

For issues or questions, check:
- Docker container logs: `docker logs <container_name>`
- Pipeline logs: Check log files specified above
- Spark history: http://localhost:18080 (if Spark history server is running)
