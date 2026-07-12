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
