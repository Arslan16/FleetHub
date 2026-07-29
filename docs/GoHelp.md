# Go помощник

## Установка

```bash
wget https://go.dev/dl/go1.23.5.linux-amd64.tar.gz
sudo tar -C /usr/local -xzf go1.23.5.linux-amd64.tar.gz
```

В `~.bashrc` добавить: `export PATH=$PATH:/usr/local/go/bin`

## Создание проекта

```bash
go mod init github.com/fleethub/agent
```

## Особенности наименований

1. То что начинается с большой буквы - импортируется
2. То что начинается с маленькой буквы - приватно и невозможно импортировать/вызвать вне пакета