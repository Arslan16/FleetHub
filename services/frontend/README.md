# Примеры переменных окружения

`.env.development`:
```bash
VITE_AUTHORIZE_SERVICE_URL=http://localhost:8200/api
VITE_FLEET_SERVICE_URL=http://localhost:8100/api
```

`.env.production`:
```bash
VITE_AUTHORIZE_SERVICE_URL=/api/authorize
VITE_FLEET_SERVICE_URL=/api/fleet
```