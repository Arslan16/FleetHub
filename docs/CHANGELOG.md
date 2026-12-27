# FleetHub ChangeLog
---

## 1.0.3 - 2026-12-28 (00:36)

## Changed

1. Полностью перевел настройку и конфигурацию python сервисов проекта на библиотеку `pydantic-settings` вместо `os.getenv`

(Изменены `pyproject.toml` всех python сервисов, все `config.py` и импорты переменных без изменения остальной логики)

---

## 1.0.2 - 2026-12-27 (22:17)

### Added

1. Добавил коллекцию запросов к API в новой папке `postman`
2. В `Makefile` добавил таргеты `k8s-gen-secrets-yaml` для автоматического создания секретов `k8s` по их примерам (`example_secrets`)
3. В `Makefile` добавил раздельные таргеты `tls-docker` и `tls-k8s` для генерации сертификатов под домены `fleethub.docker` и `fleethub.k8s` соответственно
4. В `k8s/rabbitmq` добавил файл `example_secrets`
5. Файл `uv.lock` добавлен к отслеживанию `git`

### Changed

1. В сервисе `authorize` в `utils` в функции `create_access_token` сделал передачу аргумента `expires_delta` обязательным
2. Во всех `pyproject.toml` зафиксировал версии библиотек (Установил `==` вместо `>=`)
3. В `skaffold.yaml` путь к сертификатам `fleethub.k8s` изменен с `conf/` на `conf/nginx/certs/`

### Fixed

1. В сервисе `authorize` в `api` в эндпоинте POST `/register` исправил назначение времени жизни jwt токена с минут на секунды
2. В `docs/README.md` и `docs/SYSTEM_REQUIREMENTS.md` устранил расхождение версий `go` (Зафиксирована версия `1.24` как в `servies/agent/go.mod`)
3. В `docker/elk.yaml` для `kibana` добавил переменные окружения `SERVER_BASEPATH: "/elk"` и `SERVER_REWRITEBASEPATH: "false"` для корректного открытия kibana при запуске через `docker`

### Deleted

1. В `docker/services/frontend.yaml` удалил проброс портов 5173 и 80. (Доступ к сервису стал регулировать только nginx)

---

## 1.0.1 - 2026-08-26 (18:06)

### Added

1. В `skaffold.yaml` добавил хук на добавление tls сертификата в namespace
2. В `k8s/ingress.yaml` добавил секцию `tls` - теперь все сервисы работают на `https` с локально созданным сертификатом через `mkcert`
3. В `k8s/services/ssh/01-config.yaml` добавил переменную окружения `FLEET_SERVICE_URL`
4. В сервисе `ssh` добавлен эндпоинт `/public-key`, который отдает публичный ключ для шифрования данных для подключения
5. В сервисе `ssh` в `htt_client` добавил функцию `check_server_ownership`
6. В сервисе `ssh` в `ssh_manager` добавлены функции `load_or_generate_encryption_keys`, `encrypt_credentials`, `decrypt_credentials` для работы с шифрованием/дешифрованием авторизационных данных для подключения по ssh
7. В сервисе `ssh` в `schemas` создана модель `SSHCredentials`

### Changed

1. В `k8s/migration_jobs` переименовал контейнеры с `migration` на имя джобы 
2. В сервисе `ssh` в `api` зависимость `authenticate_user` теперь распространяется на все роуты, а не только на `/files/`
3. В сервисе `ssh` эндпоинт `/connect` теперь дешифрует авторизационные данные, проверяет авторизацию пользователя, проверяет доступ пользователя к серверу, и только после всех проверок реализует подключение
4. В сервисе `frontend` в `src.pages.servers.single.tabs.terminal` декомпозирован компонент `Connection` - выделены отдельные функции - `createTerminal` в `XTerm.ts` и `createSocket` в `Socket.ts`
5. В сервисе `frontend` в `src.pages.servers.single.tabs.terminal.Socket` в  `createSocket` теперь `credentails` шифруются публичным ключом от бекенда (сервис `ssh`)
6. В сервисе `frontend` в `src.pages.servers.single.tabs.terminal` в `Authorize` теперь подставляется `ipv4` вместо `domain`
7. В папке `docker/` актуализированы файлы `frontend.yaml`(Добавлен проброс порта `80`) и `ssh.yaml`(Добавлена переменная окружения `FLEET_SERVICE_URL`) 
8. В папке `conf/` актуализирован `nginx/nginx.conf` для работы по `https` с сертификатами от `mkcert` на порту `443 ssl` вместо `80`
9. В `docs/SYSTEM_REQUIREMENTS.md` добавлен блок про создание собственных сертификатов через `mkcert`

### Fixed

1. В сервисе `frontned` в `src.pages.servers.single.tabs.terminal` в компоненте `Connection` переписал логику определения размера терминала.

### Deleted

1. В сервисе `frontend` удален файл `Dockerfile.development`

---

## 1.0.0 - 2026-08-21 (23:30)

### Added

1. Добавлен сервис `ssh` с эндпоинтом `/connect` для открытия ssh соединения для терминала
2. В сервисе `frontend` в `src.pages.servers.single.tabs` добавлена папка `terminal` с компонентами `Authorize`, `Connection`, `Terminal`
3. В `k8s` и `docker` добавил конфигурационные `yaml` для сервиса `ssh`
4. В сервисе `fleet` в `schemas` добавил `overview_server_model_json`
5. В сервисе `fleet` добавил эндпоинт на `GET` `/get-full-info` чтобы возвращать поля для Overview  - `overview_server_model_json`
6. В сервисе `frontend` в `src.api.fleet` добавил функцию `getOverviewServerFileds` для получения полей для `Overview`
7. В сервисе `frontend` в `src.pages.servers.single.tabs` добавлена папка `files` с компонентами `Files`, `Header`, `StatusBar`, `ToolBar`
8. В сервисе `frontend` в `src.types` и `src.api` добавил `files.tsx` для работы с файлами от сервиса `ssh`
9. В сервисе `ssh` добавил группу путей `/api/files` специально под работу с файлами (Позже добавлю `/rename`, `/create` и тд)
10. В сервисе `ssh` в `schemas` добавил модели `FileEntry`, `FileResponse`, `GetFiles`
11. В сервисе `ssh` создал `ssh_manager` для хранения соединений по `session_id`
12. В сервисе `ssh` создал эндпоинт `/files/download` который отправляет `FileResponse` на фронтенд для скачивания
13. В сервисе `ssh` в `utils` добавил массу функций для рекурсивного создания zip архива директории котрую необходимо скачать
14. В сервисе `ssh` создал эндпоинт `/files/delete` для удаления файлов и директорий
15. В сервисе `ssh` в `utils` добавил функцию `delete_remote_entry`
16. В сервисе `frontend` добавил в `src.pages.servers.single.tabs.files` добавил возможность обновить список и удалить файл или директорию
17. В сервисе `ssh` добавил эндпоинт `/files/upload` и в `utils` функцию `upload_file`
18. В сервисе `frontend` в `pages.servers.single.tabs.ToolBar` реализовал функцию `handleUpload`
19. В сервисе `agent-gateway` создал папку `artifacts` с файлом `fleethub-agent` (Собранный агент `Go`)
20. В сервисе `agent-gateway` добавил эндпоинт `/download` который отдает файл `fleethub-agent`
21. В сервисе `frontend` в `src.pages.servers.single.overview` в `AgentInfo` добавил кнопку "Скачать агент" которая загружает файл `fleethub-agent`
22. В сервисе `ssh` добавил эндпоинты `/create` и `/rename` для создания, переименования файлов и каталогов соответственно
23. В сервисе `ssh` в `utils` добавил функции `rename_remote_entry`
24. В сервисе `ssh` в `schemas` добавил `CreateFileRequest`, `RenameFileRequest`
25. В сервисе `frontend` в `src.pages.servers.singe.tabs.files` в `FilesToolBar` реализовал функции `onClickCreateFile` и `onClickcreateFolder`
26. В сервисе `ssh` добавил проверку авторизации у сервиса `authorize`
27. Написал тесты для `monitoring` с `coverage 90+%`
28. Написаны (Откровенно говоря сгенерированы) тесты для сервиса `ssh` с `coverage: 90%`

### Changed

1. В сервисе `fleet` в `schemas` переименовал `server_model_json` в `create_server_model_json`
2. В сервисе `frontend` компонент `src.components.DefaultButton` перенес в `src.components.AccentButton` а у `DefaultButton` поменял стили чтоб выглядела как обычная темная кнопка
3. В сервисе `fleet` в `overview_server_model_json` добвил опциональное поле `unit` которое обозначает единицу измерения
4. В сервисе `frontend` в `src.types.field` соответственно добавлен `unit?`
5. В сервисе `fronted` в `src.pages.servers.single.monitoring` для графика `LineChart` изменил domain оси Y: максимальное значение теперь определяется через total, полученный от сервера.
6. Актуализировал `yaml` файлы в `docker/` - добавил сервис `ssh`, в `services/fleet.yaml` добавил `AGENT_GATEWAY_SERVICE_URL` 
7. Актуализировал `conf/nginx/nginx.conf` под новый `docker` с `ssh` сервисом
8. Актуализировал `docs/env.example` под новый `docker`
9. В сервисе `frontend` в `src.context` в `DialogContext` добавил возможность создания диалога с полем ввода (`showInputDialog`)
10. Во всех `Makefile` python сервисов написан таргет `stop-containers` который завершает работу контейнеров перед тестами и после них
11. Актуализирована документация (`README.md`, `SRS.md`, `DIAGRAMS.md`)

### Deleted

1. В сервисе `fleet` в `schemas` из `server_model_json` удалены все поля, кроме изначальных `domain`, `ipv4`, `ipv6`
2. В сервисе `frontend` в `src.pages.servers.single` удалил `ServersActions`. Кнопку "Удалить сервер" переместил в `SingleServersPage`

### Fixed

1. В сервисе `frontend` в `src.pages.servers.single.tabs.overview` в `ServerInfoField` добавил перевод байт в мегабайты через функцию `normalizeStatic`

---

## 0.9.0 - 2026-08-16 (23:28)

### Added

1. Добавлена возможность просмотра графиков в режиме фактических значений, помимо процентного представления
2. В сервисе `agent` добавил возможность указывать свой `url` ресурса, куда отправлять метрики при `init`
3. В сервисе `frontend` добавлены поля с информацией о сервере - ОС, Количество ядер, частота ЦП, Объем ОЗУ, Объем диска

### Changed

1. В сервисе `monitoring` в таблице `t_metrics` поле `value: float` заменено на `data: JSONB` для хранения как процентного, так и фактического значения метрики
2. В сервисе `monitoring` в `schemas` модель `RabbitMQQueueData` переработана: поля `cpu_percent`, `ram_percent` и `disk_percent` заменены на объекты `ResourceMetric`, содержащие процент использования и фактическое значение ресурса
3. Во всех Python-сервисах в `migrations.env` механизм выполнения миграций дополнен ожиданием подключения к БД через `wait_for_engine_connect`
4. Во всех Python-сервисах в `utils.wait_for_engine_connect` добавлена обработка `asyncpg.ConnectionDoesNotExistError`
5. В сервисе `fleet` расширена таблица `t_servers`: добавлены поля конфигурационных характеристик сервера — максимальный объём диска, максимальный объём ОЗУ, частота и количество ядер ЦП
6. В сервисе `agent` переработан сбор системных метрик: теперь отправляются как процент использования ресурса, так и его фактическое значение
7. В сервисе `frontend` компоненты `Monitoring`, `MonitoringSection` и `LineChart` адаптированы для переключения между процентным и фактическим представлением метрик
8. В сервисе `fleet` эндпоинт `/update-os-info` переименован в `/update-system-info`
9. В сервисе `fleet` эндпоинты `/list` и `/get-full-info` отправляют `json` данных сервера с разделением на `static` и `editable`
10. В сервисе `frontend` компонент `src.pages.servers.single.tabs.Overview` декомпозирован на составные части - `AgentInfo`, `EditableField`, `ServerInfo`, `ServerInfoField`
11. В сервисе `frontend` изменены `src.types.field` и `src.types.server` под разделение полей сервера на `static` и `editable`

### Deleted

1. В сервисе `fleet` из таблицы `t_servers` удалено поле `agent_id` тк оно логически пермещено в сервис `agent-gateway` и в `fleet` нигде не задействовано

### Fixed

1. В сервисе `monitoring` в `Makefile` образ `postgresql:17` заменён на `timescale/timescaledb:2.28.3-pg17`
2. В сервисе `authorize` в `utils` убрал логирование "token"
3. Исправил опечатки `enternal` на `internal`

### Refactored

1. Пересобран сервис `agent` под стандарт Go проекта (https://github.com/golang-standards/project-layout)

---

## 0.8.0 - 2026-08-16 (04:18)

### Added

1. В каждый сервис добавил `.dockerignore`
2. В `Makefile` добавил тагет `docker-prune` который очищает неиспользуемый кэш докера, чтоб не копить мусорные данные после каждого перезапуска

### Changed

1. С помощью `Claude` и `GPT` пересобрал весь визуал фронтенда разом. Полностью изменились стили, добавились эффекты. Палитра стала синевато-золотистая (Изменились стили, логика не тронута)
2. В каждом python сервисе изменил порядок слоев в `Dockerfile` - Переместил `uv sync` до `COPY . .`

### Fixed

1. В `docker.services.monitoring` и `docker.services.agent-gateway` добавил переменную `RABBITMQ_METRICS_QUEUE`

---

## 0.7.1 - 2026-08-15 (20:32)

### Added

1. В `docs/README.md` добавлен раздел "Паттерны проектирования"

### Changed

1. Актуализирован `docs/SRS.md`
2. Изменен порядок разделов в `docs/README.md` (`Makefile` вниз, технологии, паттеры и тестирование вверх)

---

## 0.7.0 - 2026-08-15 (18:53)

### Added

1. В сервисе `agent` добавил определение ОС и отправку при регистрации 
2. В сервисе `fleet` добавил эндпоинт `/update-os-info` для обновления ОС на сервере от `agent-gateway` и тесты для него в `tests`
3. В сервисе `fleet` добавил новый `APIRouter` с `prefix` - `/enternal`
4. В сервисе `fleet` добавил `dependency` `authorize_service` с проверкой общего секрета
5. В сервисе `fleet` в `config` и секреты добавил `AGENT_GATEWAY_SHARED_SECRET`
6. В сервисе `agent-gateway` в `config` и секреты добавил `FLEET_SHARED_SECRET`

### Changed

1. Файл `docs/LICENSE` перемещен в корень проекта
2. В сервисе `monitoring` в `migrations.versions` в `init` миграции добавил `SELECT create_hypertable`
3. В сервисе `agent-gateway` в эндпоинте `/register` в необходимые данные добавил `os`
4. Во всех python сервисах переименовал папку `database_utils` в `database`
5. В сервисе `authorize` файл `database_utils.py` заменил на папку `database` с файлом `users.py` для единого стиля между сервисами
6. В сервисах `agent-gateway` и `fleet` добавил файл `http_client.py` с экземпляром `HTTP` и в `dependencies.py` в `authorize_user` `check_server_ownership` использовал его вместо `httpx.AsyncClient`
7. В сервисах `agent-gateway` и `fleet` в `tests` соответственно изменил `Mock` под новый `HTTP`

### Fixed

1. Исправил везде опечатку "enternal" на "internal"
2. В сервисе `authorize` в `utils` убрал логирование токена

---

## 0.6.3 - 2026-08-14 (14:04)

### Changed

1. Отразил по вертикали весь файл `docs/CHANGELOG.md` - новые версии перемещены наверх, старые версии вниз для более точного соответствия стандарту `Keep a changelog`

---

## 0.6.2 - 2026-08-14 (02:13)

### Changed

1. В сервисе `authorize` перевел шифрование паролей с алгоритма `SHA256` на алгоритм `argon2`
2. В сервисе `authorize` в таблице `t_users` сделал поле `login` уникальным

---

## 0.6.1 - 2026-08-14 (00:22)

### Added

1. В `docs/README.md` добавил блок про теститрование и `CI/CD`
2. В `docs/DIAGRAMS.md` добавил `UseCase` - `Просмотр метрик сервера`

---

## 0.6.0 - 2026-08-13 (23:42)

### Added

1. Добавил исполнение миграций в `k8s` через `k8s/migration_jobs`
2. Добавил механизм `CI` в папку `.gitverse`
3. В сервисе `agent` добавил обработку ответа от сервера при отправке метрик - прекращение отправки при `401`, `404`, `403`, ожидание при `503`
4. Добавил тесты для сервисов `agent-gateway`, `authorize`, `fleet` - `coverage` для каждого сервиса составил `90%` и более 
5. Подписал себе приговор - Добавил `--cov-fail-under=90` (Минимальный порог `coverage`) для `pytest`
6. В `skaffold.yaml` добавил `before hooks` - удаление `jobs`

### Changed

1. В сервисах `agent-gatway` и `fleet` функциях с `exists()` переместил `where()` во внутрь `select()` 
2. Во всех python сервисах изменил механизм создания миграций `alembic` - стал использовать составные части `DB_URL` вместо готовой перемнной по аналогии из `config`
3. В `docker` соответственно для `init` контейнеров изменил переменные окружения под изменения из `пункта 2`
4. В `Makefile` всех `python` сервисов соответственно изменились параметры запуска миграций под изменения из `пункта 2`
5. Во всех python сервисах вынес ожидание подключения к бд в функцию в модуле `utils` - `wait_for_engine_connect`
6. В `skaffold.yaml` изменил порядок `rawYaml` - `ELK` стал подниматься до сервисов. После сервисов стали подниматься `jobs`

### Deleted

1. В сервисе `agent-gateway` в `rmq_manager` удалил функции `drop_queue` и `register_callback_on_queue` тк они нигде не используются в сервисе
2. В сервисе `monitoring` в `rmq_manager` удалил функции `drop_queue`

### Fixed

1. В сервисе `frontend` изменил hook `useAgent` - теперь допустим объект с полями null вместо того чтобы весь объект AgentInfo был null
2. В `Makefile` сервисов `agent-gateway`, `authorize`, `fleet` стал использовать `docker rm -f` вместо `docker stop && docker rm` - запуск `rabbitmq` стал стабильным 
3. За счет функции `wait_for_engine_connect` из пункта 5 `Changed` стабилизировались тесты - стали ожидать подключения к контейнером вместо выдачи ошибки соединения

---

## 0.5.0 - 2026-08-12 (11:59)

### Added

1. В сервисе `monitoring` добавл эндпоинт `/get-metrics` который возвращает массив метрик из БД
2. В сервисе `monitoring` перенес `dependencies` и `tests` из `agent-gateway` 
3. В сервисе `monitoring` в `shemas` добавил модели `ServerId` и `AgentMetricsRequest`
4. В сервисе `monitoring` в `config` добавил `FLEET_SERVICE_URL` (Соответсвтенно добавил её в `/docker/services/monitoring` и `/k8s/services/monitoring`)
6. В сервисе `monitoring` в `database_utils.metrics` добавил функцию `get_dict_metrics`
7. В сервисе `frontend` добавлен `AgentContext`
8. В сервисе `frontend` добавлена папка и одноименный компонент `src.pages.servers.single.tabs.monitoring`
9. В сервисе `frontend` в `src.pages.servers.single.tabs.monitoring` добавлен компонент `LineChart` - Линейный график из библиотеки `recharts`
10. В сервисе `frontend` добавлена библиотека `recharts`
11. В сервисе `frontend` в `src.types` добавлены `agentInfo.tsx` и `metrics.tsx` 
12. В сервисе `frontend` в `src.api` добавлен `monitoring.tsx`

### Changed

1. В сервисе `frontend` в `src` декомпозирована `components` - большинство элементов перемещено в `pages`
2. В сервисе `frontend` в `src` пересобрана папка `pages` - Добавлены подпапки `auth` и `servers`, в последней подпапки `list`, `new`, `single`
3. В сервисе `frontend` в `src` компонент `ProtectedRoute` перемещен в новую папку `routes`
4. В сервисе `frontend` в `src.pages.servers.single_server` создана подпапка `tabs` куда перемещен компонент `Overview` из бывш. `src.components.workframe.single_server.overview`
5. В сервисе `frontend` в `src` компоненты которые имели постфикс `Frame` переименованы аналогично на постфикс `Page`
6. В сервисе `frontend` в `src` компонент из бывш. `workframe.WorkFrameBase` перемещен в новую папку `src.layouts` и переименован в `WorkLayout`
7. В сервисе `frontend` в `src` в `api` файл `server.tsx` переименован в `fleet.tsx` по названию сервиса к которому обращается

### Deleted

1. В сервисе `frontend` в `src` удален компонент `RootWorkFrame`

### Fixed

1. В сервисе `frontend` файл `src.contenx.ServerContex.tsx` переименован в `src.contenx.ServerContext.tsx`

---

## 0.4.0 - 2026-08-12 (00:20)

### Added

1. Во всех python сервисах появилась папка `migrations` и файл `alembic.ini`
2. Во всех python сервисах в `Makefile` добавил таргет `migration` для созданий миграций для конкретной бд
3. Добавлена папка `docker` где написаны `yaml` для каждого сервиса и инфраструктуры
4. Для каждого python сервиса добавлен `init` контейнер который запускает `alembic upgrade head`
5. Добавил папку `conf/nginx` с файлом `nginx.conf`
6. Добавил сервис `nginx` в `docker` (Файл `docker/nginx.yaml`)

### Changed

1. Полностью пересобран `compose.yaml` на составные `yaml` и перемещен в папку `docker`
2. В `k8s/ingress.yaml` поменял `fleethub.local` на `fleethub.k8s`
3. В сервисе `frontend` универсализировал файл `.env` (Обновлен `services/frontend/README.md`)
4. Обновлен `docs/README.md` и `docs/SYSTEM_REQUIREMENTS.md` (Уточнены хосты и dns имена)

### Deleted

1. Во всех python сервисах в `main` в `lifespan` удалил строку `await conn.run_sync(Table.metadata.create_all)`

---

## 0.3.0 - 2026-08-11 (21:25)

Заработала запись метрик в `TimescaleDB` из `rmq`. Проект переведен с `PostgreSQL 15` на `PostgreSQL 17`

### Added

1. В `k8s/services` добавил файлы `example_secrets`
2. В сервисе `agent-gateway` в `main` `lifespan` после `yield` добавил `RABBITMQ_MANAGER.close()`
3. В сервисе `monitoring` в `utils` создал функцию `accept_metrics` (Обработка метрик из `rabbitmq`) и `register_callback_on_metrics_queue`
4. В сервисе `monitoring` создал `database_utils.metrics` и в нем `MetricsManager`
5. В сервисе `monitoring` в `schemas` создал модели `HeartbeatPercentage` и `RabbitMQQueueData`

### Changed

1. В `compose.yaml` и `k8s` перевел `image` `postgresql:15.17` на `postgresql:17`
2. В `skaffold.yaml` в `rawYaml` уточнил применение `/*.yaml` вместо `/*`
3. В сервисе `agent-gateway` в эндпоинте `/heartbeat` изменил контракт `json` который отправляется в `rabbitmq` - добавил `agent_id` а метрики поместил под ключ `metrics`
4. В сервисе `monitoring` в `models` `MetricsTable` столбец `code` сделан `Primary Key`
5. В сервисе `monitoring` в `config` испр. `OUTBOX_ASYNC_SESSIONMAKER` на `RABBITMQ_ASYNC_SESSIONMAKER`
6. В сервисах `monitoring` и `agent-gateway` в `rmq_manager` полностью переписана функция `register_callback_on_queue`

### Deleted

1. В сервисе `monitoring` в `models` `MetricsTable` удален столбец `labels`

---

## 0.2.12 - 2026-08-11 (17:26)

### Added

1. Для сервиса `agent-gateway` дописал тесты для функции `authenticate_agent` в `dependencies` и для `run_outbox_polling` в `utils` (`coverage`: `82%`)
2. В сервисе `agent-gateway` в `Makefile` добавил таргет `tests-debug` для запуска дебагера во время тестов

### Changed

1. В сервисе `agent-gateway` в `dependencies` в `authenticate_agent` убрал проверку `agent is not None`, если токен существует. Изменил код ошибки с `401` на `404` если токен не обнаружен

---

## 0.2.11 - 2026-08-11 (02:10)

Написал тесты для `agent-gateway`. Добавил проверку владения пользователем сервера для agent-gateway

### Added

1. В `Makefile` добавил таргет `test-all` для запуска тестов для всех python сервисов
2. В сервисе `agent-gateway` добавил тесты в папке `services.agent-gateway.tests` и `Makefile` для их запуска
3. В сервисе `agent-gateway` добавил зависимость `check_server_ownership` для проверки владения пользователем сервера
4. В сервисе `agent-gateway` в `config` добавил переменную `FLEET_SERVICE_URL`
5. В сервисе `fleet` добавил эндпоинт `/check-ownership` для проверки владения пользователем сервера

### Changed

1. Во всех python сервисах в `tests` убрал тестовый `engine` и `test_async_sessionmaker`. В место них начал использовать движок и sessionmaker из `config` 

### Fixed

1. В сервисе `monitoring` в `models` в `__all__` исправил `MetricTable` на `MetricsTable`

---

## 0.2.10 - 2026-08-10 (13:24)

### Added

1. В `docs/SYSTEM_REQUIREMENTS.md` добавил блок `Ubuntu Quick Install` с описанием команд для установки зависимостей

---

## 0.2.9 - 2026-08-09 (00:54)

Для сервиса `fleet` довел `coverage` тестов до 83%
В сервисах `agent-gateway` и `monitoring` вынес ожидание подключения к rabbitmq в отдельный task не блокирующий lifespan

### Added

1. В сервисе `fleet` в `tests` добавил `test_dependencies.py`
2. В сервисе `fleet` в `tests.test_api` добавил тест `test_update_server_post_handler`
3. В сервисах `agent-gateway` и `monitoring` в `utils` создал функцию `cancel_async_task` (отмена и await асинхронной `Task`)

### Changed

1. В сервисах `agent-gateway` и `monitoring` вынес ожидание подключения к rabbitmq в отдельную функцию `run_try_rabbitmq_connection_loop` и в `lifespan` стал запускать через `asyncio.create_task`

### Fixed

1. В сервисе `fleet` в `database_utils.users` у функции `get_user_ids_by_status` исправил анотацию `-> list[str]` на `-> list[int]`

---

## 0.2.8 - 2026-08-08 (21:16)

### Changed

1. В `Makefile` в таргете `count` добавил подсчет `md` файлов

---

## 0.2.7 - 2026-08-08 (20:58)

Реализовал возможность отзыва токена агента

### Added

1. В сервисе `agent-gateway` в `database_utils.agents` добавил функции `get_agent_by_server_id`, `is_user_agent_owner`, `revoke_agent_by_server_id`
2. В сервисе `agent-gateway` в `api` добавил эндпоинты `/get-token` и `/revoke-token` для получения и отзыва существующего токена
3. В сервисе `frontend` в `src.api.agent-gateway` соответственно добавил функции `sendGetTokenRequest` и `sendRevokeTokenRequest` для получения и отзыва существующего токена
4. В сервисе `frontend` в `src.components.workframe.single_server.overview` добавил boolean `state` `agentHasToken`
5. В сервисе `frontend` в `src.components.workframe.single_server.overview` добавил функцию `onRevokeAgentToken` и `useEffect` с запросом на получение существующего токена агента
6. В `Makefile` добавил таргет `k8s-exec` для возможности быстро открывать терминал внутри пода
7. В `docs/DIAGRAMS.md` в `UseCase` диаграмме добавил "Отзыв авторизационного токена агента"

### Changed

1. В сервисе `agent-gateway` в `database_utils.agents` в `create_agent` добавил входящий аргумент `user_id`
2. В сервисе `agent-gateway` в `models` таблице `t_agents` добавил поле `user_id` (Изм. таблица и в `docs/DIAGRAMS.md`)
3. В сервисе `frontend` в `src.components.workframe.single_server.overview` сделал условным появление кнопки "Сгенерировать авторизационный токен агента" от `state` `agentHasToken`

---

## 0.2.6 - 2026-08-07 (23:00)

### Added

1. Добавил лицензию `PolyForm Noncommercial License 1.0.0` в `docs/LICENSE`

---

## 0.2.5 - 2026-08-07 (22:10)

### Added

1. В `docs/README.md` добавлен раздел `Объяснение Makefile` с описанием действий таргетов из корневого Makefile

---

## 0.2.4 - 2026-08-07 (21:31)

### Fixed

1. В `docs/DIAGRAMS.md` переименовал `Mermaid` в `mermaid` тк не работало корректное отображение на `gitverse.ru`

---

## 0.2.3 - 2026-08-07 (21:05)

Добавил ER Диаграммы в документацию

### Added

1. В `docs/DIAGRAMS.md` добавлены `ER-Диаграммы` базы данных каждого сервиса

---

## 0.2.2 - 2026-08-07 (20:41)

Полностью переработана документация по проекту

### Added

1. Добавлен файл `docs/DIAGRAMS.md` с описанием диаграмм
2. Добавлен файл `docs/SYSTEM_REQUIREMENTS.md` с описанием системных требований к проекту

### Changed

1. Полностью переписан `docs/README.md`
2. Полностью переписан `docs/SRS.md`
3. Переделал `docs/env_example.md` в `docs/env.example`

### Deleted

1. Удален файл `docs/DevelopmentPlan.md`

---

## 0.2.1 - 2026-08-06 (05:15)

Добавлен пустой сервис мониторинга. На фронтенде изменен стиль на темный

### Added

1. Добавлен пустой сервис мониторинга и его `timescale` БД (Папки `services/monitoring` и `k8s/services/monitoring` + `compose.yaml`)
2. В сервисе `frontend` в `src/styles/index.css` добавлены общие стили: `.default-accent`, `.default-background`, `.default-border` `.default-text-accent`

### Changed

1. В сервисе `agent-gateway` в `main` добавил `try` `except` для цикла `while` подключения `RabbitMQ`
2. В сервисе `frontend` полностью переписан внешний вид для `src.pages.LoginPage` и `src.pages.Register`
3. В сервисе `frontend` в `src.components` в компонентах `Overview`,`ServersFrame`,`SingleServerFrame`,`WorkFrameBase`,`DefaultButton`,`NavigateBar` применил общие `default` стили (См. пункт 2 в `Added`)
4. В сервисе `frontend` изменил общий стиль на темный с сиреневым вместо белого с голубым

---

## 0.2.0 - 2026-08-04 (22:16)

Заработала отправка метрик с сервера в очередь `RabbitMQ`

### Added

1. В сервисе `agent-gateway` в `database_utils.agents` создал метод `get_agent_by_token`
2. В сервисе `agent-gateway` в `database_utils` создал модуль `outbox` для управления данными из таблицы `t_outbox`
3. В сервисе `agent-gateway` в `models` создал таблицу `t_outbox`
4. В сервисе `agent-gateway` в `utils` создал метод `run_outbox_polling` для проверки таблицы `t_outbox` и отправки сообщений в `rmq` оттуда
5. В сервисе `agent-gateway` создал файл `rmq_manager.py` где описал `RabbitMQCredentials` и `RabbitMQManager` (Перенесено из проекта `ufanet_autum_practice`)
6. В сервисе `agent-gateway` в `api` создал эндпоинт `/heartbeat` для приема метрик от агента и отправки в очередь rabbitmq
7. В сервисе `agent-gateway` в `dependencies` создал `authenticate_agent` для авторизации агента по токену из заголовка запроса и `get_outbox_manager`, `get_rabbitmq_manager`
8. В сервисе `agent-gateway` Добавил переменную окружения `RABBITMQ_METRICS_QUEUE` - Имя очереди куда отправлять метрики
9. В сервисе `agent-gateway` в `main` в `lifespan` сделал еще один цикл `while` для ожидания подключения `rabbitmq` и запуск асинхронной `task` - `run_outbox_polling`
10. В `k8s/ingress.yaml` добавил эндпоинт `/rmq` для открытия `webui` от `RabbitMQ`
11. В `k8s/rabbitmq` добавил файл `04-config` для установки префикса `/rmq` для `RabbitMQ`

### Changed

1. В сервисе `agent` в `sender` добавил метод `NewRequest` для добавления заголовка `Authorization` и использовал его в `SendMetrics`
2. В сервисе `agent` в `sender` в `SendMetrics` поменял входящий аргумент `apiUrl` на цельный `config`
3. В сервисе `agent-gateway` в `models` в таблице `t_agents` переименовал поле `uuid` на `token`
4. Переименовал переменные окружения `RABBITMQ_DEFAULT_USER` на `RABBITMQ_USER` и `RABBITMQ_DEFAULT_PASS` на `RABBITMQ_PASS`
5. В `k8s/rabbitmq` файл `04-statefulset.yaml` переименован в `05-statefulset.yaml` к добавлен `04-config.yaml`

---

## 0.1.11 - 2026-08-04 (00:22)

### Changed

1. Во всех python сервисах в `main.py` в `lifespan` добавил в `except` исключения `OSError` и `asyncpg.CannotConnectNowError` тк они тоже появляются при неудачной попытке подключения к бд

### Refactored

1. Во всех python сервисах добавил `docstrings` для всего - модули, отдельные функции, классы, модели
2. Во всех python сервисах для каждого файла кроме `main.py` добавил список импортируемых объектов (`__all__: list[str]`)
3. Во всех python сервисах заменил захардкоженые коды ошибок на аналогичные из `fastapi.status`

### Deleted

1. Во всех python сервисах из `config.py` удалил переменную `SUCCESSFUL_CODE` из-за неиспользуемости

---

## 0.1.10 - 2026-08-03 (22:08)

### Added

1. Добавил документ `env_examle.md` в `docs/` (Пример файла `.env`)

### Changed

1. Актуализировал `compose.yaml`, добавил туда сервисы `redis`, `rmq`, `agent-gateway`, `agent-gateway-postgres`
2. В `compose.yaml` переименовал все сервисы баз данных из X_database в `X-postgres` где `X` имя сервиса  для соответствия названиям контейнеров из `k8s/`

### Deleted

1. Удалил `docs/GoHelp.md`
2. Удалил `docs/ReactHelp.md`

---

## 0.1.9 - 2026-08-03 (14:32)

Реорганизовал структуру папки `k8s/`

### Added

1. В `k8s/` добавил сервис `rabbitmq`
2. В `k8s/ingress.yaml` добавил `/rmq` прокси на `webui` 15672 от `rabbitmq`

### Changed

В `k8s/`:

1. Все сервисы выделил в папку `services`
2. Расформировал папки `database` и `config`, все секреты и конфигурации баз переместил в папки к отдельным сервисам
3. В папке `elk/` сделал подпапки: `elasticsearch/`, `kibana/`, `logstash/`
4. Все `yaml` файлы кроме `ingress.yaml`, `namespace.yaml` пронумеровал с перфиксом `0X-` где `X` это порядковый номер
5. Во всех `yaml` файлах убрал префикс имен сервисов по типу `fleet-` или `authorize-` и тд. 
6. В `Makefile` пересобран таргет `k8s-apply` под новую структуру папки `k8s/`

### Deleted

1. Удалены папки `k8s/databases` и `k8s/config`

---

## 0.1.8 - 2026-08-03 (00:12)

Завершен механизм регистрации агента

## Added

1. В сервисе `agent` реализовал механизм регистрации и создания `config.yaml` через команду `./fleethub-agent init <token>`
2. В сервисе `agent` реализовал работу с `config.yaml` для хранения url api и token в файле `yaml_config.yaml`
3. В сервисе `agent` в функции `main` сделал `switch case` для регистрации и основного цикла работы

## Changed

1. В сервисе `agent-gateway` в эндпоинте `/register` реализовал проверку наличия агента перед созданием нового
2. В сервисе `agent-gateway` убрал общую зависмость `authenticate_user`, оставил её только для эндпоинта `/gen-token`
3. В сервисе `agent-gateway` в `database_utils.agents` добавил метод `is_agent_exists`
3. Во всех python сервисах в `logger.py` в `exception` добавил уровень `EXCEPTION`
4. Во всех python сервисах в `logger.py` значительно расширено логирование исключений — теперь сохраняются тип, модуль, причина, контекст и исходная ошибка.
5. В сервисе `agent` полностью переписан `Makefile` для работы с исключительно `docker`

---

## 0.1.7 - 2026-08-01 (23:30)

### Added

1. В `k8s/` добавил сервис(папку) `redis` где описал `yaml` для сервиса и деплоя `redis`
2. В `k8s/` в `ingress.yaml` добавил сервис `agent-gateway`
3. В сервисе `frontend` в `src.api` добавил `agent-gateway.ts` где описал метод для получения регистрационного токена `sendGenTokenRequest`
4. В сервисе `frontend` в `src.components.workframe.single_server.overview` для кнопки "Сгенерировать токен агента" создал метод `onGenAgentTokenClick` который получает токен от сервиса `agent-gateway` и записывает в `State` `agentToken`
5. В сервисе `agent-gateway` сделал эндпоинт `/gen-token` для генерации токена агента и `/register` для регистрации агента по токену
6. В сервисе `agent-gateway` в `database_utils.agents` создал функции `is_token_exists` и `create_agent` для проверки существования токена и создания записи в бд об агенте соответственно
7. В сервисе `agent-gateway` создал файл `utils.py` где описал методы `generate_token_redis_key` и `generate_agent_uuid` для генерации ключа редис по id пользователя и сервера и создания `uuid` 
8. В сервисе `agent-gateway` в `config.py` добавил переменные `REDIS_HOST`, `REDIS_PORT`, `REDIS`
9. В `Makefile` добавил таргет `k8s-apply` который последователно применяет все `yaml` в `k8s/`
10. В `skaffold.yaml` добавил `statusCheck: false`

### Changed

1. В `k8s/` в файлах `deployment.yaml` добавил настройку `progressDeadlineSeconds: 600`
2. В `k8s/` в `ingress.yaml` перенес сервис `frontend` в самый низ файла
3. В `k8s/elk` в `logstash-config.yaml` сделал конфиг аналогичный из `conf/logstash.conf`
4. В `k8s/elk` в `kibana.yaml` добавил в `env` переменные `SERVER_BASEPATH`, `SERVER_REWRITEBASEPATH`, `SERVER_PUBLICBASEURL` для возможности открыть `elk` в режиме `k8s`
5. В сервисах `fleet`, `authorize`, `agent-gateway` в `main.py` в `lifespan` сделал цикл `while` который ожидает через `asyncio.sleep` когда контейнер с бд станет доступен (Для автоматического деплоя через `k8s`)

### Refactored

1. Во всех python сервисах добавил `docstring` в файлах `dependencies.py` и `schemas.py`
2. Во всех python сервисах поменял `schemas.UserContext.UserStatuses` на `schemas.UserContext.UserRoles`
3. Во всех сервисах в `database_utils.users` для функции `get_user_ids_by_status` добавил `docstrings`
4. Во всех сервисах сделал наследование `schemas.UserContext.UserStatuses` от `enum.StrEnum` вместо `Enum`
5. Прочий рефакторинг для соответствия проверкам `ruff`

---

## 0.1.6 - 2026-07-31 (17:10)

Подготовка сервиса `agent-gateway`. Создана пустая болванка

### Added

1. Добавил каркас сервиса `agent-gateway` в `services` и `yaml` для запуска в `k8s/` (Сейчас запускается пустой FastAPI)

### Changed

1. В сервисе `frontend` в `src.components.workframe.single_server.overview` в `Overview` сделал раздел "Информация об агенте" с кнопкой "Сгенерировать токен агента"
2. В сервисе `fleet` в `schemas` убрал поле `agent_id` из `server_model_json`

---

## 0.1.5 - 2026-07-31 (02:15)

### Changed

1. В `.gitignore` добавил файл `uv.lock`
2. В `skaffold.yaml` в `rawYaml` явно добавил в начало `k8s/namespace.yaml` и `k8s/ingress.yaml`
3. В `services.frontend` в `README.md` поменял описание `.env.production`

### Deleted

1. Удалил `uv.lock`

---

## 0.1.4 - 2026-07-30 (00:35)

Первые `Go` потуги. Написал простейшего Go агента

### Added

1. Создал папку `services.agent` в котором инициализировал `go` проект
2. В сервисе `agent` создал папку `collector` где описал файлы `cpu.go`, `disk.go` `ram.go` и функции для получения CPU DISKUsage и RAM соответственно
3. В сервисе `agent` в `main.go` описал цикл сбора и отправки метрик на `API_URL`
4. В сервисе `agent` в `sender.go` сделал функицю по отправке данных о метриках по http 
5. В сервисе `agent` создал `Makefile` и `Dockerfile`

---

## 0.1.3 - 2026-07-29 (22:08)

Написал 2 теста для сервиса `fleet`. Актуализировал тесты `authorize`

### Added

1. Добавил тесты для сервиса `fleet` (Папка `services.fleet.tests`) - добился `coverage`: `76%`
2. Добавил `Makefile` в `services.fleet` аналогичный `Makefile` из `services.authorize`

### Changed

1. В `services.authorize` актуализировал `tests` под новую версию `pytest-asyncio` (Поменял фикстуры на `pytest_asyncio`) и подключение сделал через импорт `DB_URL` (`coverage`: `87%`)
2. В `services.authorize` в `Makefile` добавил переменные окружения нужные для сбора `DB_URL`

---

## 0.1.2 - 2026-07-29 (15:22)

Внедрил возможность развертки сервисов в `kubernetis`

### Added

1. В `Makefile` добавил таргеты для работы с `kubernetis`
2. Создал папку `k8s` где описал все манифесты для сервисов для полной развертки в `kubernetis`
3. В `services.frontend` добавил `nginx.conf`

### Changed

1. Все сервисы перенес в новую папку `services`
2. В сервисах `fleet_app` и `authorize_app` в `config.py` заменил получение переменной окружения `DB_URL` на получение отдельных её составляющих(`DB_USER`, `DB_PASSWORD` `DB_NAME` `DB_PORT` ) и сбор внутри программы
3. Переименовал `compose.yml` в `compose.yaml` для соответствия современному стандарту
4. Соответственно в `compose.yaml` для приложений `fleet_app` и `authorize_app` в `environment` добавил переменные `DB_USER`, `DB_PASSWORD` `DB_NAME` `DB_PORT` вместо `DB_URL`
5. У всех приложений в `compose.yaml` поменял `context` с `.` на `./services`
6. В `Makefile` таргетам для работы с `docker` добавил префикс `docker-`

---

## 0.1.1 - 2026-07-26 (23:29)

Добавил возможность поиска сервера (Строка поиска на фрейме списка серверов)

### Added

1. В сервисе `frontned` в `src.components.workframe.ServersFrame` добавил состояние `search`
2. В сервисе `frontned` в `src.components.workframe.ServersFrame` в `div` с кнопкой "Добавить сервер" добавил `input`

### Changed

1. В сервисе `frontned` в `src.components.workframe.ServersFrame` заменил список `servers` на `filteredServers` который формируется через функицю `.filter` от `search`

---

## 0.1.0 - 2026-07-26 (21:37)

Доделал CRUD с серверами - добавил возможность удалить сервер

### Added

1. В сервисе `fleet` в `api` добавил эндпоинт `/delete` для возможности удаления сервера по `id`
2. В сервисе `fleet` в `database_utils.server` добавил функцию `delete_server` для удаления сервера по `id` и `user_id`
3. В сервисе `frontend` в `src.context` добавил `DialogContext.tsx` для возможности показа универсального диалогового окна
4. В сервисе `frontend` в `src.api.server` добавил функцию `deleteServerInfo` для запроса к `fleet` на удаление сервера
5. В сервисе `frontend` в `src.components.workframe.single_server.ServerActions` добавил функцию `onDeleteClick` которая показывает диалог подтверждения удаления сервера

### Changed

1. В сервисе `fleet` в `api` в `create_server_post_handler`, `get_server_post_handler`, `update_server_post_handler` добавил логирование во всех ветках кода, и вынес логируемые данные в переменную `log_data`

---

## 0.0.8 - 2026-07-26 (02:09)

Удалена боковая панель. В окне просмотра одного сервера добавлены вкладки 'Обзор' 'Мониторинг' 'Консоль' 'Файлы'
Добавлена возможность изменить информацию о сервере

### Added

1. Добавил папки-заглушки для будущих сервисов: `agent-gateway`, `monitoring`, `task`
2. В сервисе `fleet` в `database_utils.servers` добавил функцию `is_user_server_owner` и `update_server`
3. В сервисе `fleet` в `api` создал эндпоинт `/update` для возможности обновления сервера
4. В сервисе `fleet` в функциях `get_server_post_handler` добавил проверку на владение сервером (`is_user_server_owner`)
5. В сервисе `fleet` в `schemas` добавил модель `UpdateServer`
6. В сервисе `frontend` в `src` добавил папку `api` где создал файл `server.ts` и описал функции для запросов к сервису `fleet`
7. В сервисе `frontend` создал папку `src.components.workframe.single_server` для описания компонентов окна текущего выбранного сервера
8. В сервисе `frontend` создал папку `src.components.workframe.single_server.overview` где сделал компонент для отображения общей информации о сервере
9. В сервисе `frontend` в `src.components.workframe.single_server` создал компонент `ServerActions` (Кнопки удаления, паузы и перезагрузки сервера)
10. В сервисе `frontend` в `src.components.workframe.single_server` создал компонент `ServerHeader` (Вкладки "Обзор" "Мониторинг" "Консоль" "Файлы")
11. В сервисе `frontend` в `src.types` добавил `serverTab` - тип для описания текущей вкладки в `SingleServerFrame`
12. В сервисе `frontend` добавлена библиотека `react-query`

### Changed

1. В сервисе `authorize` сделал отдельный `pyproject.toml` и в `Dockerfile` сделал полное копирование из папки authorize и синхронизацию uv с новым pyproject (удалил копирование pyproject из корня проекта)
2. В сервисе `frontend` в `src.context.PageContext` изменил стартовую страницу с `empty` на `servers`
3. В сервисе `frontend` в `src.context.ServerContext` вместо одного `ServerId` сделал хранение всего `Server` (Изм. методы на `setServer` соответственно и `serverId` на `server`)
4. В сервисе `frontend` в `src.pages.AuthorizedMain` поменял `ml-20 mr-20` на `mr-10 h-[75vh]`
5. В сервисе `frontend` в `src.components.NavigateBar` поменял `mx-20` на `mx-10`

### Deleted

1. В сервисе `frontend` удалены компоненты `SideOptionsList` и `SideOptionListSingleOption` (Боковая панель с кнопками "Серверы" и "Мониторинг")
2. В сервисе `frontend` упразнена папка `src.components.workframe.servers_page`. Её компоненты перенесены в `src.components.workframe`
3. В сервисе `frontend` в `src.context.PageContext` удалил состояние `monitoring` и `empty` из `type Page`

---

## 0.0.7 - 2026-07-24 (23:20)

Добавил экран для одного сервера после выбора его из списка

### Added

1. В сервисе `frontend` добавил `src.context.ServerContext` для хранения `ID` выбранного сервера
2. В сервисе `frontend` в `src.context.PageContext` добавил значение `single_server` в тип `Page`
3. В сервисе `frontend` создал папку `src.types` в которых описал интерфейсы `Field` и `Server`
4. В сервисе `frontend` в `src.components.workframe.RootWorkFrame` добавил компонент `SingleServerFrame`
5. В сервисе `frontend` в `src.components.workframe.servers_page` добавил папку `single_server` в котором описал компоненты для экрана одного сервера
6. В `docs` добавил `DevelopmentPlan.md` и `SRS.md`
7. В сервисе `fleet` в `database_utils.servers` добавил функцию `get_server_by_id`
8. В сервисе `fleet` в `api` добавил эндпоинт `get-full-info` для получения полной информации о сервере

### Changed

1. В сервисе `frontend` в `src.components.SideOptionsList` поменял `h-100` на `h-[75vh]` 
2. В сервисе `frontend` в `src.components.workframe.WorkFrameBase` заменил `ml-20` на `ml-10`

---

## 0.0.6 - 2026-07-16 (00:19)

Сделал запрос и отображение списка серверов на фронтенде

### Added

1. В сервисе `fleet` в `api` добавил эндпоинт `/list` на `GET` для отправки списка серверов
2. В сервисе `fleet` в `database_utils.servers` создал функцию `get_dict_list` для извлечения списка серверов в формате `dict`
3. В сервисе `frontend` создал компонент `SingleServerCard` для отражения информации об одном сервере
4. В сервисе `frontend` в `components.workframe.servers_page.ServersPage` добавил запрос к сервису `fleet` для получения списка серверов
5. В сервисе `frontend` в `components.workframe.servers_page.ServersPage` сделал формирование списка серверов ниже кнопки "Добавить сервер"
6. В сервсие `frontend` в `components.workframe.servers_page.NewServerFrame` сделал запрос к сервису `fleet` на создание сервера и обработку ответа от него

### Changed

1. В сервисе `frontend` в папке `src.components.workframe` создал подпапку `servers_page` куда поместил `ServersFrame` и `NewServerFrame`

---

## 0.0.5 - 2026-07-14 (18:58)

Сделал кнопку "Добавить сервер" и экран для введения данных и переход от него обратно к списку

### Added

1. В сервисе `fleet` в `api` добавил эндпоинт `/create` на `GET` для отправки данных, необходимых для заполнения
2. В сервисе `fleet` в `schemas` добавил словарь `server_model_json` который содержит описание полей необходимых для заполнения
3. В сервисе `fleet` в `main` добавил `CORSMiddleware`
4. В сервисе `frontend` добавил компонент `DefaultButton` для обычной синей кнопки
5. В сервисе `frontend` на экране `ServersFrame` добавил кнопку "Добавить сервер" и создал экран `NewServerFrame` для заполнения данных на новом сервре

### Changed

1. В сервисе `fleet` поменял тип поля `agent_id` с `int` на `str` везде
2. В сервисе `frontend` выделил компонент `WorkFrameBase` который показывает бекграунд основной рабочей области
3. В сервисе `frontend` сделал `context.PageContext` и функцию `usePage` для управления отображения элементов внутри `RootWorkFrame` вместо каскадной передачи функции

---

## 0.0.4 - 2026-07-14 (03:29)

### Added

1. В сервисе `frontend` добавил компоненты: `NavigateBar`, `SideOptionsList`, `SideOptionsListSingleOption` и 3 заготовки рабочей области в `components.workframe`
2. В сервисе `frontend` добавил контекст пользователя `context.UserContext` (Хранение авторизационных данных)
3. В сервисе `frontend` реализовал изменение `workframe` в зависимости от выбора опции `pages.AuthorizedMain`

### Changed

1. В сервисе `authorize` в `api` для шифрования данных в `jwt` добавил поле `login`
2. В cервисе `authorize` в `api` добавил возврат поля `login` в эндпоинте `/check`
3. В cервисе `authorize` в `dependencies` в `get_current_user` добавил проверку наличия поля `login`
4. В сервисе `authorize` в `schemas` в `UserContext` добавил поле `login`

---

## 0.0.3 - 2026-07-13 (23:49)

### Added

1. Добавил файл `docs/ReacHelp.md` для пометок о react
2. Создал `React-приложение` - сервис `frontend` и запаковал его в `Docker` (Работает регистрация и авторизация)
3. В `compose.yml` добавил `frontend_app` сервис
4. В `compose.yml` добавил в сервис `authorize_app` переменные окружения `JWT_EXP_TIME` и `JWT_SECRET`

### Changed

1. В `authorize.config` вынес срок выдачи `jwt` в переменную `JWT_EXP_TIME`
2. В `authorize.utils` в `decode_access_token` сделал логирование исключений
3. В `authorize.api` использовал переменную `JWT_EXP_TIME` вместо хардкода
4. В `authorize.api` в `register_post_handler` сделал payload для ширфования jwt с полями `id` и `role` вместо `sub` тк они ожидались при дешифровке

---

## 0.0.2 - 2026-07-12 (23:28)

Работает сервис авторизации и сервис серверов в связке

### Added

1. В сервис `fleet` механизм авторизации через сервис авторизации
2. В сервис `fleet` менеджер серверов и в нем функции `create` и `exists_by_ipv4`
3. В сервис `fleet` добавил хранение и управления пользователями (`UsersManager`) из практики уфанета (`ufanet_spring_practice`)
4. Перенес без изменений сервис авторизации (`authorize`) из практики уфанета (`ufanet_spring_practice`)
5. В `Makefile` директива `ruff-fix`

### Changed

1. Структура таблицы `t_servers` (`hostname` -> `domain`, `ipv4_adress` -> `ipv4`, `ipv6_adress` -> `ipv6`, добавил столбец `user_id`)

---

## 0.0.1 - 2026-07-12 (00:29)

### Added

1. Первичный `compose.yml` и рабочий `ELK Stack`
2. Описание проекта первичное в `docs/README.md`
3. Начал сервис `fleet`, запускается пустой `FastAPI` с логером `ELK`


