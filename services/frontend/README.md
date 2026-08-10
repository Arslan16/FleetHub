# Примеры переменных окружения

`.env.development` (Для `docker compose`):
```bash
VITE_AUTHORIZE_SERVICE_URL=http://localhost:8200/api
VITE_FLEET_SERVICE_URL=http://localhost:8100/api
VITE_AGENT_GATEWAY_SERVICE_URL=http://localhost:8300/api
```

`.env.production` (Для `kubernetes`):
```bash
VITE_AUTHORIZE_SERVICE_URL=/authorize/api
VITE_FLEET_SERVICE_URL=/fleet/api
VITE_AGENT_GATEWAY_SERVICE_URL=/agent-gateway/api
```