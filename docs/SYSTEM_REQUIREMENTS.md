## Системные требования

1. **Аппаратные требования**

    **1.1 Минимальные:**

    * `CPU`: 4 ядра
    * `RAM`: 8 ГБ
    * `Disk`: 20 ГБ

    **1.2 Рекомендуемые:**

    * `CPU`: 8 ядер
    * `RAM`: 16 ГБ
    * `Disk`: 50 ГБ

    *Примечание*: В простое весь minikube потребляет около 6.4ГБ, основную нагрузку несет `ELK`(Elasticsearch,Logstash,Kibana) стек - около 4ГБ
 
2. **Поддерживаемые операционные системы**

    * Ubuntu 26.04 LTS (Вся разработка и тестирование проводилось на данной ОС)

3. **Обязательное программное обеспечение (Версии используемые при разработке)**
    
    **3.1** Docker `29.7.2, build a7dcaa6`

    **3.2** Docker Compose `v5.4.0`

    **3.3** Minikube `v1.38.1` (Использовался драйвер - `docker`) (При запуске через kubernetes)

    **3.4** kubectl `Client Version: v1.36.3`, `Kustomize Version: v5.8.1` `Server Version: v1.35.1` (При запуске через kubernetes)

    **3.5** skaffold `v2.24.0`

    **3.6** Make `GNU Make 4.4.1`

4. **Используемые внешние Docker образы**

    | Образ | Назначение |
    |---|---|
    | docker.elastic.co/elasticsearch/elasticsearch:8.13.4 | Хранение и поиск логов |
    | docker.elastic.co/logstash/logstash:8.13.4 | Обработка логов |
    | docker.elastic.co/kibana/kibana:8.13.4 | Визуализация логов |
    | postgres:15.17 | Реляционные базы данных |
    | timescale/timescaledb:2.28.3-pg17 | Временные ряды и метрики |
    | rabbitmq:4-management | Брокер сообщений |
    | redis:8-alpine | Кэширование |
    | golang:1.24-alpine | Среда сборки Go-компонентов |
    | python:3.14-slim | Среда выполнения и сборки Python-сервисов |
    | node:22 | Среда выполненрия и сборки React frontend |
    | nginx:alpine | Маршрутизация и раздача статики во Frontend |

5. **Средства разработки**

    **5.1** Python (`3.14`) (Пакетный менеджер - `uv` от `astral.sh`) (Зависимости см. в `/pyproject.toml`)

    **5.2** Node.js (`v22.22.1`) (Пакетный менеджер - `npm`) (Зависимости см. в `/services/frontend/package.json`)
    
    **5.3** Go (`go1.26.0`) (Зависимости см в `/services/agent/go.mod`)

6. **Используемые сетевые порты**

    * `80`, `443` - основные сетевые порты
    * `5000`, `5601`, `9200` - Порты для `ELK`
    * `5432`, `5433`, `5434`, `5435` - Порты баз данных `postgresql` (Настраивается через `.env` и `yaml`)
    * `8100+` - Порты для приложений (Настраивается через `.env` и `yaml`)

7. **Требование к сети**

    **7.1 Доступ в Интернет**

    Для эксплуатации FleetHub постоянное подключение к сети Интернет не требуется.

    Доступ в Интернет необходим только на этапе подготовки окружения:

    - загрузка Docker-образов;
    - установка зависимостей Python через `uv`;
    - установка зависимостей frontend через `npm`;
    - загрузка зависимостей Go;
    - получение образов Kubernetes-компонентов через Minikube.

    После завершения установки система может работать в локальной сети или изолированном окружении.

    **7.2 DNS и локальный TLS**

    Для доступа к веб-интерфейсу требуется разрешение доменных имен.

    В локальной среде может использоваться:

    - запись в `/etc/hosts`;
    - локальный DNS-сервер;
    - Kubernetes Ingress.

    Для работы HTTPS в локальной среде рекомендуется использовать `mkcert`, позволяющий создать локальный доверенный CA и сертификат для домена FleetHub без использования внешнего центра сертификации.

    **Установка mkcert**

    В Ubuntu:

    ```bash
    sudo apt install mkcert
    ```

    После установки необходимо установить локальный корневой сертификат:

    ```bash
    mkcert -install
    ```

    **Создание сертификата**

    ---

    **Для локального домена FleetHub при работе из kubernetes:**

    ```bash
    mkcert fleethub.k8s
    ```

    Будут созданы два файла:

    - `fleethub.k8s.pem` — сертификат;
    - `fleethub.k8s-key.pem` — приватный ключ.

    Данные файлы необходимо поместить в папку `conf`. Они автоматически подхватятся `k8s` через `skaffold`

    Для разрешения домена в локальной среде необходимо добавить запись в `/etc/hosts`:
    
    **Примечание:** `192.168.49.2` адрес от `minikube ip` используйте другой адрес от `minikube` в случае необходимости

    ```text
    192.168.49.2 fleethub.k8s
    ```

    В зависимости от конфигурации Minikube и Ingress Controller адрес может отличаться. В этом случае в `/etc/hosts` необходимо указать IP-адрес, по которому доступен Ingress Controller.

    После настройки `mkcert`, DNS и Ingress веб-интерфейс FleetHub будет доступен по адресу:

    ```text
    https://fleethub.k8s
    ```

    Браузер будет доверять сертификату, поскольку корневой CA `mkcert` установлен в локальное хранилище доверенных сертификатов.

    ---

    **Для локального домена FleetHub при работе из docker:**

    ```bash
    mkcert fleethub.docker
    ```

    Будут созданы два файла:

    - `fleethub.docker.pem` — сертификат;
    - `fleethub.docker-key.pem` — приватный ключ.

    Данные файлы необходимо поместить в папку `conf/nginx/certs`(Если нет папки `certs` - создать)

    Для разрешения домена в локальной среде необходимо добавить запись в `/etc/hosts`:

    ```text
    127.0.0.1 fleethub.docker
    ```

    В зависимости от конфигурации Minikube и Ingress Controller адрес может отличаться. В этом случае в `/etc/hosts` необходимо указать IP-адрес, по которому доступен Ingress Controller.

    После настройки `mkcert`, DNS и Ingress веб-интерфейс FleetHub будет доступен по адресу:

    ```text
    https://fleethub.docker
    ```

    **7.3 Локальная сеть**

    Для взаимодействия компонентов FleetHub требуется доступ между сервисами внутри Kubernetes-кластера.

    Требования:

    - разрешено внутреннее сетевое взаимодействие Kubernetes Pod Network;
    - открыт доступ к Ingress Controller;
    - для внешнего доступа к веб-интерфейсу разрешен HTTPS-трафик;
    - WebSocket-соединения должны поддерживать защищенный протокол WSS при использовании HTTPS.


## Ubuntu Quick Install

### Curl

```sh
sudo apt install curl
```

### Make

```sh
sudo apt install make
```

### Minikube

```sh
curl -Lo minikube https://storage.googleapis.com/minikube/releases/latest/minikube-linux-amd64 \
&& chmod +x minikube

sudo mv minikube /usr/local/bin

minikube start --driver=docker
```

### Docker (Copied from docs.docker.com)

```sh
# Add Docker's official GPG key:
sudo apt update
sudo apt install ca-certificates curl
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc

# Add the repository to Apt sources:
sudo tee /etc/apt/sources.list.d/docker.sources <<EOF
Types: deb
URIs: https://download.docker.com/linux/ubuntu
Suites: $(. /etc/os-release && echo "${UBUNTU_CODENAME:-$VERSION_CODENAME}")
Components: stable
Architectures: $(dpkg --print-architecture)
Signed-By: /etc/apt/keyrings/docker.asc
EOF

sudo apt update
sudo apt install docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
```

### Skaffold

```sh
curl -Lo skaffold https://storage.googleapis.com/skaffold/releases/latest/skaffold-linux-amd64 && sudo install skaffold /usr/local/bin/
```

### Ingress

```sh
minikube addons enable ingress
```

### DNS Resolve

**Примечание:** `192.168.49.2` адрес от `minikube ip` используйте другой адрес от `minikube` в случае необходимости

```
192.168.49.2 fleethub.k8s
127.0.0.1 fleethub.docker
```

### Development

**Uv Manager**

```sh
curl -LsSf https://astral.sh/uv/install.sh | sh
```

В корне проекта(Установка python зависимостей):
```sh
uv sync
```

```sh
sudo apt install npm
```

В папке `services/frontend` (Установка nodejs зависимостей):

```sh
npm install
```
