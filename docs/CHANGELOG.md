# Fleet Hub

## 0.0.1 - 2026-07-12 (00:29)

### Added

1. Первичный `compose.yml` и рабочий `ELK Stack`
2. Описание проекта первичное в `docs/README.md`
3. Начал сервис `fleet`, запускается пустой `FastAPI` с логером `ELK`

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
