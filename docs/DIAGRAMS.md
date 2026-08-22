# Диаграммы FleetHub

## Содержание

1. [Диаграмма компонентов](#диаграмма-компонентов)
2. [UseCase Диаграмма](#usecase-диаграмма)
3. [Диаграмма развертывания](#диаграмма-развертывания)
4. [Диаграмма C4](#c4-container-layer)
5. [ER Диаграммы](#er-диаграммы)

**Примечание:** диаграммы представлены с использованием Mermaid. Возможны небольшие отличия от формального UML, однако структура и основные взаимодействия системы отражены максимально близко к фактической реализации.

---

# Диаграмма компонентов

```mermaid
flowchart TB

User((Пользователь))
Browser[Web Browser]
Agent((FleetHub Agent))

subgraph Frontend["Frontend"]

    UI[React + TypeScript]
    Terminal[xterm.js<br/>Web Terminal]
    Files[File Manager]

end

subgraph Services["Backend Services"]

    Authorize[Authorize<br/>FastAPI]

    Fleet[Fleet<br/>FastAPI]

    Gateway[Agent Gateway<br/>FastAPI]

    Monitoring[Monitoring<br/>FastAPI]

    SSH[SSH<br/>FastAPI<br/>SSH / SFTP / WebSocket]

end

subgraph Databases["Database per Service"]

    AuthDB[(Authorize<br/>PostgreSQL)]

    FleetDB[(Fleet<br/>PostgreSQL)]

    GatewayDB[(Agent Gateway<br/>PostgreSQL)]

    MonitoringDB[(Monitoring<br/>TimescaleDB)]

end

subgraph Infrastructure["Infrastructure"]

    Redis[(Redis<br/>Registration Tokens)]

    RabbitMQ[[RabbitMQ<br/>Message Broker]]

end

subgraph Logging["Logging Infrastructure"]

    Logstash[Logstash]
    Elasticsearch[(Elasticsearch)]
    Kibana[Kibana]

    Logstash --> Elasticsearch
    Kibana --> Elasticsearch

end

subgraph RemoteServer["Managed Server"]

    SSHD[OpenSSH]
    SFTP[SFTP]
    Shell[Remote Shell]

    SSHD --> Shell
    SSHD --> SFTP

    Agent
end


User --> Browser
Browser --> UI

UI --> Authorize
UI --> Fleet
UI --> Gateway
UI --> Monitoring

UI --> Terminal
UI --> Files

Terminal <-->|WebSocket| SSH
Files <-->|HTTP| SSH

SSH <-->|SSH| SSHD
SSH <-->|SFTP| SFTP

Fleet -->|JWT validation| Authorize
Gateway -->|JWT validation| Authorize
Monitoring -->|JWT validation| Authorize

Authorize --> AuthDB
Fleet --> FleetDB
Gateway --> GatewayDB
Monitoring --> MonitoringDB

Gateway --> Redis
Gateway --> RabbitMQ

RabbitMQ --> Monitoring

Agent -->|Registration / Heartbeat| Gateway

Authorize -->|Logs| Logstash
Fleet -->|Logs| Logstash
Gateway -->|Logs| Logstash
Monitoring -->|Logs| Logstash
SSH -->|Logs| Logstash
```

---

# UseCase Диаграмма

```mermaid
flowchart LR

User((Пользователь))
Agent((FleetHub Agent))

subgraph FleetHub["FleetHub System"]

    direction TB

    Registration([Регистрация])
    Login([Авторизация])

    Servers([Управление серверами])
    ServerInfo([Просмотр информации о сервере])

    AgentToken([Создание токена агента])
    AgentRevoke([Отзыв агента / токена])
    AgentDownload([Скачивание FleetHub Agent])

    Metrics([Просмотр метрик])
    Terminal([Подключение к удаленному терминалу])

    BrowseFiles([Просмотр файлов])
    UploadFile([Загрузка файла на сервер])
    DownloadFile([Скачивание файла с сервера])
    CreateFile([Создание файла / директории на сервере])
    RenameFile([Переименование файла/директории на сервере])
    DeleteFile([Удаление файла/директории на сервере])
    DownloadDirectory([Скачивание директории с сервера в формате ZIP])

    Heartbeat([Передача heartbeat])
    RegistrationAgent([Регистрация агента])

end

User --- Registration
User --- Login

User --- Servers
User --- ServerInfo

User --- AgentToken
User --- AgentRevoke
User --- AgentDownload

User --- Metrics

User --- Terminal

User --- BrowseFiles
User --- UploadFile
User --- DownloadFile
User --- CreateFile
User --- RenameFile
User --- DeleteFile
User --- DownloadDirectory

Agent --- RegistrationAgent
Agent --- Heartbeat
```

---

# Диаграмма развертывания

```mermaid
flowchart TB

subgraph Client["[Device] Клиентский компьютер"]

    User((Пользователь))
    Browser[Web Browser]

    User --> Browser

end


subgraph Server["[Device] Linux Server"]

    subgraph Kubernetes["[Environment] Kubernetes Cluster"]

        subgraph FrontendPod["[Pod] Frontend"]

            Frontend[React SPA]
            XTerm[xterm.js]

            Frontend --> XTerm

        end


        subgraph AuthorizePod["[Pod] Authorize"]

            Authorize[FastAPI]
            AuthDB[(PostgreSQL)]

            Authorize --> AuthDB

        end


        subgraph FleetPod["[Pod] Fleet"]

            Fleet[FastAPI]
            FleetDB[(PostgreSQL)]

            Fleet --> FleetDB

        end


        subgraph GatewayPod["[Pod] Agent Gateway"]

            Gateway[FastAPI]
            GatewayDB[(PostgreSQL)]

            Gateway --> GatewayDB

        end


        subgraph MonitoringPod["[Pod] Monitoring"]

            Monitoring[FastAPI]
            MetricsDB[(TimescaleDB)]

            Monitoring --> MetricsDB

        end


        subgraph SSHPod["[Pod] SSH"]

            SSH[FastAPI]
            SSHManager[SSH Manager]

            SSH --> SSHManager

        end


        subgraph RedisPod["[Pod] Redis"]

            Redis[(Redis)]

        end


        subgraph RabbitMQPod["[Pod] RabbitMQ"]

            RabbitMQ[(RabbitMQ)]

        end


        subgraph ELK["[Environment] ELK"]

            Logstash[Logstash]
            Elasticsearch[(Elasticsearch)]
            Kibana[Kibana]

            Logstash --> Elasticsearch
            Kibana --> Elasticsearch

        end

    end

end


subgraph ManagedServer["[Device] Managed Linux Server"]

    OpenSSH[OpenSSH Server]
    Shell[Remote Shell]
    SFTP[SFTP]

    OpenSSH --> Shell
    OpenSSH --> SFTP

    Agent((FleetHub Agent))

end


Browser --> Frontend

Frontend -->|REST API| Authorize
Frontend -->|REST API| Fleet
Frontend -->|REST API| Gateway
Frontend -->|REST API| Monitoring

Frontend <-->|WebSocket| SSH

Fleet -.->|JWT validation| Authorize
Gateway -.->|JWT validation| Authorize
Monitoring -.->|JWT validation| Authorize

Gateway --> Redis
Gateway --> RabbitMQ

RabbitMQ --> Monitoring

SSH <-->|SSH| OpenSSH
SSH <-->|SFTP| SFTP

Agent -->|Registration / Heartbeat| Gateway

Authorize -->|Logs| Logstash
Fleet -->|Logs| Logstash
Gateway -->|Logs| Logstash
Monitoring -->|Logs| Logstash
SSH -->|Logs| Logstash
```

---

# C4 (Container Layer)

```mermaid
flowchart LR

User(("Пользователь"))
Agent(("FleetHub Agent"))

subgraph FleetHub["FleetHub System"]

    Frontend["Container<br/>Frontend<br/>React + TypeScript"]

    Authorize["Container<br/>Authorize<br/>FastAPI"]

    Fleet["Container<br/>Fleet<br/>FastAPI"]

    Gateway["Container<br/>Agent Gateway<br/>FastAPI"]

    Monitoring["Container<br/>Monitoring<br/>FastAPI"]

    SSH["Container<br/>SSH<br/>FastAPI + SSH/SFTP"]

    AuthDB[("Container<br/>Authorize DB<br/>PostgreSQL")]

    FleetDB[("Container<br/>Fleet DB<br/>PostgreSQL")]

    GatewayDB[("Container<br/>Agent Gateway DB<br/>PostgreSQL")]

    MetricsDB[("Container<br/>Monitoring DB<br/>TimescaleDB")]

    Redis["Container<br/>Redis<br/>Registration Tokens"]

    RabbitMQ["Container<br/>RabbitMQ<br/>Message Broker"]

    ELK["Container<br/>ELK<br/>Elasticsearch + Logstash + Kibana"]

end


User -->|"HTTPS"| Frontend

Frontend -->|"REST API"| Authorize
Frontend -->|"REST API"| Fleet
Frontend -->|"REST API"| Gateway
Frontend -->|"REST API"| Monitoring

Frontend <-->|"WebSocket"| SSH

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
SSH -->|"Application logs"| ELK


Agent -->|"Registration / Heartbeat"| Gateway

SSH -->|"SSH / SFTP"| Agent
```

> Последняя связь концептуально означает подключение SSH-сервиса к **удаленному серверу, на котором работает Agent**. Сам Agent не является SSH-сервером.

---

# ER Диаграммы

## Authorize

```mermaid
erDiagram

    t_users {
        bigint id PK
        varchar login UK
        varchar password
        varchar role
    }
```

---

## Fleet

```mermaid
erDiagram

    t_users {
        bigint id PK
        varchar role
    }

    t_servers {
        bigint id PK
        bigint user_id FK
        varchar domain UK
        varchar ipv4 UK
        varchar ipv6 UK
        varchar os
        varchar status
        bigint cpu_cores
        float cpu_max_frequency_ghz
        bigint ram_total_bytes
        bigint disk_total_bytes
        timestamp created_at
    }

    t_users ||--o{ t_servers : "owns"
```

---

## Agent Gateway

```mermaid
erDiagram

    t_users {
        bigint id PK
        varchar role
    }

    t_agents {
        bigint id PK
        uuid token UK
        bigint user_id
        bigint server_id UK
        timestamp created_at
    }

    t_outbox {
        uuid id PK
        bigint agent_id
        jsonb payload
        varchar queue
        timestamp created_at
    }

    t_agents ||--o{ t_outbox : "produces"
```

---

## Monitoring

```mermaid
erDiagram

    t_metrics {
        timestamp created_at PK
        bigint agent_id PK
        varchar code PK
        jsonb data
    }
```

---

## SSH

SSH-сервис не имеет собственной бизнес-базы данных. Состояние активных SSH-сессий управляется приложением в памяти.

```mermaid
flowchart LR

    User((User))

    SSH[SSH Service]

    Session[In-Memory<br/>SSH Session]

    Remote[Remote Linux Server]

    User --> SSH
    SSH --> Session

    Session <-->|SSH| Remote
    Session <-->|SFTP| Remote
```

---

# Общая архитектурная схема

```mermaid
flowchart TB

    User((User))
    Agent((FleetHub Agent))

    Frontend[Frontend]

    Authorize[Authorize]
    Fleet[Fleet]
    Gateway[Agent Gateway]
    Monitoring[Monitoring]
    SSH[SSH]

    AuthDB[(PostgreSQL)]
    FleetDB[(PostgreSQL)]
    GatewayDB[(PostgreSQL)]
    MetricsDB[(TimescaleDB)]

    Redis[(Redis)]
    RabbitMQ[[RabbitMQ]]

    ELK[(ELK)]

    Remote[Remote Linux Server<br/>SSH + SFTP + Agent]


    User --> Frontend

    Frontend --> Authorize
    Frontend --> Fleet
    Frontend --> Gateway
    Frontend --> Monitoring
    Frontend <-->|WebSocket| SSH

    Authorize --> AuthDB
    Fleet --> FleetDB
    Gateway --> GatewayDB
    Monitoring --> MetricsDB

    Gateway --> Redis
    Gateway --> RabbitMQ
    RabbitMQ --> Monitoring

    Agent --> Gateway

    SSH --> Remote

    Authorize --> ELK
    Fleet --> ELK
    Gateway --> ELK
    Monitoring --> ELK
    SSH --> ELK
```
