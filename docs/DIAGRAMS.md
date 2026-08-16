# Диаграммы FleetHub

## Содержание

1. [Диаграмма компонентов](#диаграмма-компонентов)
2. [UseCase Диаграмма](#usecase-диаграмма)
3. [Диаграмма развертывания](#диаграмма-развертывания)
4. [Диаграмма C4](#c4-container-layer)
5. [ER Диаграммы](#er-диаграммы)

**Примечание:** Диаграммы описаны с помощью `Mermaid` так что возможны несоответствия с `UML`, но описаны с максимально возможным соответствием

### Диаграмма компонентов

```mermaid
flowchart TB

User((Пользователь))

Frontend[Frontend<br/>React + TypeScript]

Agent((Агент))


subgraph Services["Backend Services"]

    Authorize[Authorize<br/>FastAPI]

    Fleet[Fleet<br/>FastAPI]

    Gateway[Agent Gateway<br/>FastAPI]

    Monitoring[Monitoring<br/>FastAPI]

end


subgraph Databases["Database per Service"]

    AuthDB[(Authorize<br/>PostgreSQL)]

    FleetDB[(Fleet<br/>PostgreSQL)]

    GatewayDB[(Agent Gateway<br/>PostgreSQL)]

    MonitoringDB[(Monitoring<br/>TimescaleDB)]

end


subgraph Infrastructure["Infrastructure Components"]

    Redis[(Redis<br/>Agent Tokens)]

    RabbitMQ[[RabbitMQ<br/>Message Broker]]

end


subgraph ELK["Logging Infrastructure"]

    Logstash[Logstash]

    Elasticsearch[(Elasticsearch)]

    Kibana[Kibana]

    Logstash --> Elasticsearch
    Kibana --> Elasticsearch

end


User --> Frontend

Frontend --> Authorize
Frontend --> Fleet
Frontend --> Gateway
Frontend --> Monitoring


Fleet -->|JWT validation| Authorize

Gateway -->|JWT validation| Authorize

Monitoring -->|JWT validation| Authorize


Agent <--> Gateway


Authorize --> AuthDB

Fleet --> FleetDB

Gateway --> GatewayDB

Monitoring --> MonitoringDB


Gateway -->|Registration tokens| Redis

Gateway -->|Metrics publish| RabbitMQ


Authorize -->|Logs| Logstash
Fleet -->|Logs| Logstash
Gateway -->|Logs| Logstash
Monitoring -->|Logs| Logstash
Monitoring -->|Metrics Observe| RabbitMQ

linkStyle 7 stroke:#f97316,stroke-width:2px
linkStyle 8 stroke:#f97316,stroke-width:2px
linkStyle 9 stroke:#f97316,stroke-width:2px

linkStyle 11 stroke:#16a34a,stroke-width:2px
linkStyle 12 stroke:#16a34a,stroke-width:2px
linkStyle 13 stroke:#16a34a,stroke-width:2px
linkStyle 14 stroke:#16a34a,stroke-width:2px

linkStyle 15 stroke:#2563eb,stroke-width:2px
linkStyle 16 stroke:#2563eb,stroke-width:2px
linkStyle 21 stroke:#2563eb,stroke-width:2px

linkStyle 17 stroke:#9333ea,stroke-width:2px
linkStyle 18 stroke:#9333ea,stroke-width:2px
linkStyle 19 stroke:#9333ea,stroke-width:2px
linkStyle 20 stroke:#9333ea,stroke-width:2px

```

### UseCase Диаграмма

```mermaid
flowchart LR

    User((Пользователь))
    Agent((FleetHub Agent))

    subgraph FleetHub["FleetHub System"]

        direction TB

        UC2([Авторизация])

        UC3([Просмотр списка серверов])
        UC4([Просмотр информации о сервере])

        UC5([Добавление сервера])
        UC11([Просмотр метрик сервера в процентах])
        UC12([Просмотр метрик сервера в фактических значениях])

        UC6([Изменение информации о сервере])
        UC7([Удаление информации о сервере])

        UC8([Создание авторизационного токена для агента])
        UC9([ Отзыв авторизационного токена агента ])

        Registration([Регистрация])
        UC10([Передача heartbeat])

    end


    User --- UC2
    User --- UC3
    User --- UC4
    User --- UC5
    User --- UC6
    User --- UC7
    User --- UC8
    User --- UC9
    User --- Registration
    User --- UC11
    User --- UC12

    Agent --- Registration
    Agent --- UC10

    User ~~~ Agent
```

### Диаграмма развертывания

**Примечание:** Маршрутизируется всё через `Ingress(Nginx)`. Пользователь напрямую взаимодействует только с `Frontend`

```mermaid
flowchart TB

subgraph Client["[Device] Клиентский компьютер"]

    User((Пользователь))
    Browser[Веб-браузер]

    User --> Browser

end

subgraph Server["[Device] Сервер Linux"]

    subgraph Kubernetes["[Environment] Kubernetes Cluster"]

        subgraph FrontendPod["[Pod] Frontend"]
            Frontend[React SPA]
        end

        subgraph Backend["Backend Services"]

            direction LR

            subgraph AuthorizePod["[Pod] Authorize"]
                direction TB
                Authorize[FastAPI]
                AuthDB[(PostgreSQL)]
                Authorize --> AuthDB
            end

            subgraph FleetPod["[Pod] Fleet"]
                direction TB
                Fleet[FastAPI]
                FleetDB[(PostgreSQL)]
                Fleet --> FleetDB
            end

            subgraph GatewayPod["[Pod] Agent Gateway"]
                direction TB
                Gateway[FastAPI]
                GatewayDB[(PostgreSQL)]
                Gateway --> GatewayDB
            end

            subgraph MonitoringPod["[Pod] Monitoring"]
                direction TB
                Monitoring[FastAPI]
                MonitoringDB[(TimescaleDB)]
                Monitoring --> MonitoringDB
            end

        end

        subgraph RedisPod["[Pod] Redis"]
            Redis[(Redis)]
        end

        subgraph RabbitMQPod["[Pod] RabbitMQ"]
            RabbitMQ[(RabbitMQ)]
        end

        subgraph ELKStack["[Environment] ELK Stack"]

            direction LR

            subgraph ElasticsearchPod["[Pod] Elasticsearch"]
                Elasticsearch[(Elasticsearch)]
            end

            subgraph LogstashPod["[Pod] Logstash"]
                Logstash[Logstash]
            end

            subgraph KibanaPod["[Pod] Kibana"]
                Kibana[Kibana]
            end

            Logstash --> Elasticsearch
            Kibana --> Elasticsearch

        end

    end

end

subgraph AgentHost["[Device] Удалённый сервер"]
    Agent((FleetHub Agent))
end

Browser --> Frontend

Frontend -->|/authorize/api| Authorize
Frontend -->|/fleet/api| Fleet
Frontend -->|/agent-gateway/api| Gateway
Frontend -->|/monitoring/api| Monitoring

Fleet -.->|JWT Check| Authorize
Gateway -.->|JWT Check| Authorize
Monitoring -.->|JWT Check| Authorize

Gateway --> Redis
Gateway --> RabbitMQ
Monitoring --> RabbitMQ

Agent <--> Gateway

Authorize -->|Logs| Logstash
Fleet -->|Logs| Logstash
Gateway -->|Logs| Logstash
Monitoring -->|Logs| Logstash

%% Зеленый
linkStyle 1 stroke:#16a34a,stroke-width:2px
linkStyle 2 stroke:#16a34a,stroke-width:2px
linkStyle 3 stroke:#16a34a,stroke-width:2px
linkStyle 4 stroke:#16a34a,stroke-width:2px

%% Оранжевый
linkStyle 12 stroke:#f97316,stroke-width:2px
linkStyle 13 stroke:#f97316,stroke-width:2px
linkStyle 14 stroke:#f97316,stroke-width:2px

%% Фиолетовый
linkStyle 19 stroke:#9333ea,stroke-width:2px
linkStyle 20 stroke:#9333ea,stroke-width:2px
linkStyle 21 stroke:#9333ea,stroke-width:2px
linkStyle 22 stroke:#9333ea,stroke-width:2px
```

### C4 (Container Layer)

```mermaid
flowchart LR

User(("Пользователь"))

subgraph FleetHub["FleetHub System"]

    Frontend["Container<br/>Frontend<br/>React + TypeScript"]

    Authorize["Container<br/>Authorize<br/>FastAPI"]

    Fleet["Container<br/>Fleet<br/>FastAPI"]

    Gateway["Container<br/>Agent Gateway<br/>FastAPI"]

    Monitoring["Container<br/>Monitoring<br/>FastAPI"]


    AuthDB[("Container<br/>Authorize Database<br/>PostgreSQL")]

    FleetDB[("Container<br/>Fleet Database<br/>PostgreSQL")]

    GatewayDB[("Container<br/>Agent Gateway Database<br/>PostgreSQL")]

    MetricsDB[("Container<br/>Monitoring Database<br/>TimescaleDB")]


    Redis["Container<br/>Redis<br/>Agent registration tokens"]

    RabbitMQ["Container<br/>RabbitMQ<br/>Message Broker"]


    ELK["Container<br/>Logging Platform<br/>Elasticsearch + Logstash + Kibana"]

end


Agent["External System<br/>FleetHub Agent"]


User -->|"HTTPS"| Frontend


Frontend -->|"REST API"| Authorize
Frontend -->|"REST API"| Fleet
Frontend -->|"REST API"| Gateway
Frontend -->|"REST API"| Monitoring


Fleet -->|"JWT validation"| Authorize
Gateway -->|"JWT validation"| Authorize
Monitoring -->|"JWT validation"| Authorize


Authorize --> AuthDB

Fleet --> FleetDB

Gateway --> GatewayDB
Gateway --> Redis
Gateway --> RabbitMQ


RabbitMQ --> Monitoring

Monitoring --> MetricsDB


Authorize -->|"Application logs"| ELK
Fleet -->|"Application logs"| ELK
Gateway -->|"Application logs"| ELK
Monitoring -->|"Application logs"| ELK


Agent -->|"Heartbeat / Metrics"| Gateway
```

### ER Диаграммы

---

#### Agent-Gateway

```mermaid
erDiagram

    t_users {
        bigint id PK
        varchar role
    }


    t_agents {
        bigint id PK
        uuid token UK
        bigint server_id UK
        bigint user_id
        timestamp created_at
    }


    t_outbox {
        uuid id PK
        bigint agent_id
        jsonb payload
        varchar queue
        timestamp created_at
    }


    t_agents ||--o{ t_outbox : "t_agents.id = t_outbox.agent_id"
```

---

#### Authorize

```mermaid
erDiagram

    t_users {
        bigint id PK
        varchar login
        varchar password
        varchar role
    }
```

---

#### Fleet

```mermaid
erDiagram

    t_users {
        bigint id PK
        varchar role
    }


    t_servers {
        bigint id PK
        bigint user_id
        varchar domain UK
        varchar ipv4 UK
        varchar ipv6 UK
        varchar os
        varchar agent_id
        varchar status
        timestamp created_at
    }


    t_users ||--o{ t_servers : "t_users.id = t_servers.user_id"
```

---

#### Monitoring

```mermaid
erDiagram

    t_users {
        bigint id PK
        varchar role
    }


    t_metrics {
        timestamp created_at PK
        bigint agent_id PK
        varchar code PK
        double value
    }
```
