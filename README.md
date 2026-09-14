# Foodgram — «Продуктовый помощник»

## 1. Описание проекта

**Foodgram** — сайт, на котором пользователи публикуют свои рецепты, подписываются
на публикации других авторов, добавляют понравившиеся рецепты в «Избранное» и
выгружают **список покупок**: сервис сам суммирует количество одинаковых
ингредиентов из выбранных рецептов и отдаёт готовый файл к походу в магазин.

Возможности проекта:

- регистрация и авторизация пользователей (по email, токен-аутентификация)
- публикация рецептов: название, описание, время приготовления, изображение, теги и ингредиенты с указанием количества
- фильтрация рецептов по тегам и автору, поиск ингредиентов по названию
- добавление рецептов в «Избранное» и в «Список покупок»
- подписка на интересных авторов (страница «Мои подписки»)
- выгрузка списка покупок в CSV с суммированием одинаковых ингредиентов
- короткая ссылка на рецепт (`/s/<код>/`) и получение полной ссылки (`GET /api/recipes/{id}/get-link/`);
- админ-зона Django со всеми моделями проекта;
- интерактивная документация API: `/api/docs/` (Redoc).

## 2. Установка и развертывание

### Требования
Для развертывания приложения используется Docker. Его необзодимо скачать перед развертыванием


### Шаг 1. Клонировать репозиторий

```bash
git clone https://github.com/justchuh/foodgram.git
cd foodgram
```

### Шаг 2. Создать файл `.env`

Файл `.env` кладётся в ту же папку, где лежит `docker-compose.product.yml`
(в корне репозитория). Пример заполнения:

```env
DOCKER_USERNAME=docker_username
SECRET_KEY=<секретный ключ Django>
DEBUG=False
ALLOWED_HOSTS=nam-namr.ddns.net,127.0.0.1,localhost
POSTGRES_DB=foodgram
POSTGRES_USER=foodgram_user
POSTGRES_PASSWORD=<пароль от БД>
DB_HOST=db
DB_PORT=5432
```

### Шаг 3. Скачать образы и запустить

```bash
docker compose -f docker-compose.product.yml pull
docker compose -f docker-compose.product.yml up -d
```

Состав проекта (4 контейнера):

| Контейнер | Образ | Назначение |
|---|---|---|
| `foodgram-db` | `postgres:16-alpine` | база данных PostgreSQL |
| `foodgram-backend` | `justchuh/foodgram_backend:latest` | Django + Gunicorn |
| `foodgram-front` | `justchuh/foodgram_frontend:latest` | собранный SPA React-фронтенд |
| `foodgram-proxy` | `justchuh/foodgram_gateway:latest` | Nginx, порт **80** — единственная точка входа |

При старте контейнер бэкенда **автоматически** выполняет:

1. `python manage.py migrate --noinput` — миграции;
2. `python manage.py collectstatic --noinput` — сбор статики;
3. `python manage.py import_ingredients` — импорт справочника ингредиентов (~2000 позиций);
4. `python manage.py populate_recipe_data` — идемпотентное наполнение
   демо-данными (пользователь-автор, теги «Завтрак/Обед/Ужин», 2 рецепта
   со сгенерированными картинками-заглушками). Повторные запуски ничего
   не дублируют;
5. запуск Gunicorn.

### Шаг 4. Создать суперпользователя для админки

```bash
docker compose -f docker-compose.product.yml exec foodgram_backend python manage.py createsuperuser
```

Логин задаётся по email, пароль вводится интерактивно.

### Шаг 5. Проверить работу

| URL | Что там |
|---|---|
| `http://localhost/` | сайт (SPA-фронтенд) |
| `http://localhost/admin/` | админ-зона Django |
| `http://localhost/api/` | REST API |
| `http://localhost/api/docs/` | документация API (Redoc) |

Остановка: `docker compose -f docker-compose.product.yml down`
(данные в БД и медиа сохраняются в томах `pg_data` и `media`).

### Деплой на сервер (CI/CD)

Для деплоя нужно на виртуальной машине или сервере (смотря где вы развертываете) перенести файл .env со всеми необходимыми ключами, и скопировать docker=compose.product.yml. Потом в дирректории с проектом ввести команду:
```bash
# Подтягивает все изменения в docker образах
sudo docker compose -f docker-compose.product.yml pull
# Перезапускает все контейнеры
sudo docker compose -f docker-compose.product.yml down
sudo docker compose -f docker-compose.product.yml up -d
```

## 3. Технологии

**Backend**

- Python 3.11, Django 5.2, Django REST Framework 3.18
- аутентификация: Djoser + токены (TokenAuthentication)
- django-filter 26.1 (фильтрация/поиск), drf-extra-fields (Base64-изображения)
- PostgreSQL 16 + psycopg2-binary, Pillow (изображения рецептов)
- Gunicorn 25.3

**Frontend**

- React (SPA), сборка вынесена в отдельный Docker-образ

**Инфраструктура и инструменты**

- Docker, Docker Compose (прод-деплой из готовых образов)
- Nginx, для отправки статики и оратного проксирования
- GitHub Actions (CI/CD: flake8 → сборка и публикация образов → деплой → push уведомление в Telegram)
- flake8 (проверка оформления кода)

## 4. Автор

- **GitHub:** [justchuh](https://github.com/justchuh)

Больше им знать не надо

## 5. Адрес сайта

Проект задеплоен и доступен по адресу:

**http://nam-namr.ddns.net**

- сайт: http://nam-namr.ddns.net
- админ-зона: http://nam-namr.ddns.net/admin/
- API: http://nam-namr.ddns.net/api/
- документация API: http://nam-namr.ddns.net/api/docs/

## 6. Данные для входа в админку

| Параметр | Значение |
|---|---|
| Адрес | http://nam-namr.ddns.net/admin/ |
| Логин (email) | `armenbogomolov10@gmail.com` |
| Логин (username) | `chuh` |
| Пароль | `Armen.2347` |

Вход возможен и по email, и по username (поле авторизации проекта — email).

Демо-данные (создаются командой `populate_recipe_data` при запуске):

| Параметр | Значение |
|---|---|
| Email | `author@test.ru` |
| Пароль | `TestPassword123` |

> ⚠️ Учетные данные в этом README — тестовые, для проверки учебного проекта.


