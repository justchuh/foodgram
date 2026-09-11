# Образ gateway (nginx) для продакшен-деплоя.
# Конфиг nginx и документация API запекаются в образ, чтобы на сервере
# не требовались файлы репозитория.
# ВНИМАНИЕ: контекст сборки — КОРЕНЬ репозитория:
#   docker build -f infra/Dockerfile -t foodgram_gateway:latest .
FROM nginx:1.25.4-alpine

COPY infra/nginx.conf /etc/nginx/conf.d/default.conf
COPY docs/ /usr/share/nginx/html/api/docs/