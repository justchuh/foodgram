# Как запустить сервер Foodgram и открыть доступ через Nurl

Краткая инструкция для запуска локального сервера на базе `infra/docker-compose.yml` и публикации его по временной публичной ссылке через [Nurl](https://nurl.pw).

---

## 1. Что нужно установить

1. **Docker и Docker Compose**
2. **Агент Nurl:**
   - **Linux / macOS:**
     ```bash
     curl -fsSL https://nurl.pw/install.sh | sh
     ```
   - **Windows (PowerShell):**
     ```powershell
     irm https://nurl.pw/install.ps1 | iex
     ```
   Проверка установки: `nurl --version`.

---

## 2. Настройка `.env`

В корне проекта должен находиться файл `.env`. Обязательно добавьте `.nurl.pw` в `ALLOWED_HOSTS`, иначе Django отклонит запросы по публичной ссылке с ошибкой `400 Bad Request`:

```env
SECRET_KEY=ваш-секретный-ключ
DEBUG=False
ALLOWED_HOSTS=localhost,127.0.0.1,.nurl.pw
POSTGRES_DB=db
POSTGRES_USER=foodgram_user
POSTGRES_PASSWORD=foodgram_password
DB_HOST=db
DB_PORT=5432
```

> В [infra/nginx.conf](infra/nginx.conf) уже настроена подмена `http://localhost/media/` → `/media/`, чтобы фотографии блюд корректно загружались на других устройствах и телефонах через HTTPS-туннель.

---

## 3. Запуск сервера (Docker)

Из корня проекта выполните:

```bash
sudo docker compose -f infra/docker-compose.yml up -d
```

*(Если вы изменили код фронтенда или бэкенда, добавьте флаг `--build`: `sudo docker compose -f infra/docker-compose.yml up -d --build`.)*

При первом запуске автоматически выполнятся миграции, сбор статики, импорт справочника ингредиентов и наполнение базы тестовыми рецептами (`populate_recipe_data`).

Проверьте, что сайт открывается локально: `http://localhost/`

---

## 4. Запуск публичного туннеля Nurl

После запуска контейнеров проект слушает порт **80**. Откройте туннель на этот порт:

### Вариант А — обычный запуск в открытом терминале
```bash
nurl 80
```
В терминале появится строка вида:
```text
Публичный адрес   https://xxxxxxxx.nurl.pw
```
Скопируйте эту ссылку и отправьте её другим пользователям. Ссылка работает, **пока открыт терминал с запущенным `nurl`**.

### Вариант Б — фоновый запуск (Linux / macOS)
```bash
nohup nurl 80 > .nurl.log 2>&1 &
```
Узнать полученную ссылку через пару секунд:
```bash
grep -o 'https://[^ ]*\.nurl\.pw' .nurl.log | head -n 1
```

---

## 5. Что важно знать при показе другим людям

1. **Экран предупреждения Nurl:** на бесплатном тарифе при первом переходе по ссылке браузер покажет стартовое окно Nurl — нужно нажать кнопку перехода на сайт (*Visit Site*).
2. **Вход строго по Email:** авторизация на странице `/signin` работает по **email**, а не по `username`.
   - Тестовый аккаунт из `populate_recipe_data`: `author@test.ru` / `TestPassword123` (или можно создать новый через `/signup`).
3. **Смена URL:** при каждом перезапуске туннеля без привязанного постоянного имени выдаётся новая ссылка (для постоянного поддомена требуется вход `nurl login` и тариф Pro).

---

## 6. Как всё остановить

1. **Остановить туннель Nurl:**
   - Если запущен в активном терминале — нажмите `Ctrl + C`.
   - Если запущен в фоне — выполните:
     ```bash
     pkill nurl
     ```
2. **Остановить Docker-контейнеры:**
   ```bash
   sudo docker compose -f infra/docker-compose.yml down
   ```
   *(Данные PostgreSQL и загруженные фото сохраняются в Docker-томах `pg_data` и `media`.)*
