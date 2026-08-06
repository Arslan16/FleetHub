# Пример файла .env в корне проекта

```bash
# ==========================================================
# Authorize
# ==========================================================

AUTHORIZE_APP_HOST=0.0.0.0
AUTHORIZE_APP_PORT=8200

AUTHORIZE_DB_NAME=authorize
AUTHORIZE_DB_USER=postgres
AUTHORIZE_DB_PASSWORD=postgres
AUTHORIZE_DB_PORT=5432

JWT_SECRET=super-secret-key
JWT_EXP_TIME=3600


# ==========================================================
# Fleet
# ==========================================================

FLEET_APP_HOST=0.0.0.0
FLEET_APP_PORT=8100

FLEET_DB_NAME=fleet
FLEET_DB_USER=postgres
FLEET_DB_PASSWORD=postgres
FLEET_DB_PORT=5433


# ==========================================================
# Agent Gateway
# ==========================================================

AGENT_GATEWAY_APP_HOST=0.0.0.0
AGENT_GATEWAY_APP_PORT=8300

AGENT_GATEWAY_DB_NAME=agent_gateway
AGENT_GATEWAY_DB_USER=postgres
AGENT_GATEWAY_DB_PASSWORD=postgres
AGENT_GATEWAY_DB_PORT=5434


# ==========================================================
# RabbitMQ
# ==========================================================

RABBITMQ_USER=admin
RABBITMQ_PASSWORD=admin

RABBITMQ_HOST=rabbitmq
RABBITMQ_PORT=5672
RABBITMQ_WEB_PORT=15672
RABBITMQ_METRICS_QUEUE=metrics_queue

# ==========================================================
# Redis
# ==========================================================

REDIS_PORT=6379


# ==========================================================
# ELK
# ==========================================================

ELASTIC_SEARCH_PORT=9200
KIBANA_PORT=5601
LOGSTASH_PORT=5000


# ==========================================================
# Frontend (Vite)
# ==========================================================

VITE_AUTHORIZE_SERVICE_URL=http://fleethub.local/authorize
VITE_FLEET_SERVICE_URL=http://fleethub.local/fleet
VITE_AGENT_GATEWAY_SERVICE_URL=http://fleethub.local/agent-gateway


# ==========================================================
# Monitoring
# ==========================================================

MONITORING_APP_HOST=0.0.0.0
MONITORING_APP_PORT=8400

MONITORING_DB_NAME=monitoring
MONITORING_DB_USER=postgres
MONITORING_DB_PASSWORD=postgres
MONITORING_DB_PORT=5435
```