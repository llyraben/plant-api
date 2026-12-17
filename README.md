## Запуск сервера в виртуальной машине Ubuntu

### 1. Скачивание Docker-образа

```bash
sudo docker pull ghcr.io/llyraben/plant-api:latest
```

### 2. Запуск контейнера

```bash
sudo docker run -d --name plant-server -p 5000:5000 -v rostok-data:/data ghcr.io/llyraben/plant-api:latest
```

### 3. Определение IP-адреса виртуальной машины

```bash
hostname -I
```

### 4. Подключение к серверу из Windows

Откройте браузер на основном компьютере и перейдите по адресу:

http://IP-АДРЕС-ВМ:5000

Например:

http://192.168.1.105:5000

Для подключения виртуальная машина должна быть доступна
по сети с основного компьютера.

## Документация API

https://llyraben.github.io/plant-api/