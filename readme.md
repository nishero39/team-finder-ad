# TeamFinder — вариант 1

Django-приложение для поиска команды: пользователи, проекты, участие,
избранные проекты и четыре фильтра пользователей.

## Запуск

Нужны Python 3.10 и работающий Docker Compose. Django запускается локально,
PostgreSQL 16 — в Docker. Все команды ниже выполняются в Git Bash в Windows
из корня проекта.

Команды `python` и `pip` ниже выполняются в активированном виртуальном окружении.

1. При первом запуске создайте виртуальное окружение:

   ```bash
   python -m venv venv
   ```

2. Активируйте окружение в Git Bash:

   ```bash
   source venv/Scripts/activate
   ```
   После активации установите зависимости:

   ```bash
   pip install -r requirements.txt
   ```

3. При первой настройке скопируйте пример `.env` и сгенерируйте секретный ключ:

   ```bash
   cp .env_example .env
   python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
   ```

   Сгенерированным ключом замените `DJANGO_SECRET_KEY` в новом `.env`.
   При повторном запуске существующий `.env` копировать заново не нужно.
   Параметры `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD` использует и Django,
   и контейнер базы. `POSTGRES_PORT=5436` задаёт внешний порт контейнера;
   внутри PostgreSQL работает на 5432. Если 5436 занят, поменяйте его в `.env`.

4. Запустите Docker Desktop и базу данных:

   ```bash
   docker compose up -d
   docker compose ps
   ```

   Дождитесь состояния `healthy` у сервиса `db`.
   Если команда `docker` не найдена, сначала потребуется установить Docker с Compose.
   Если база не запускается, посмотрите `docker compose logs db`.

5. Примените миграции и создайте администратора:

   ```bash
   python manage.py migrate
   python manage.py createsuperuser
   python manage.py check
   python manage.py runserver
   ```

   При создании администратора введите email, имя, фамилию и пароль.
   Откройте http://127.0.0.1:8000/ — произойдёт переход на список проектов.
   Админ-панель: http://127.0.0.1:8000/admin/.

## Проверка

Для начала зарегистрируйте через сайт трёх пользователей и создайте по одному
проекту от имени каждого. Постоянные тестовые аккаунты создаем вручную.

После остановки Django через Ctrl+C база продолжает работать. Остановка базы:

```bash
docker compose down
```

Для повторного запуска в новом терминале:

```bash
source venv/Scripts/activate
docker compose up -d
python manage.py runserver
```

Данные PostgreSQL сохраняются в именованном томе `postgres_data`.
Аватары сохраняются локально в `media/avatars/`.
Для проверки сохранности данных не используйте `docker compose down -v`:
параметр `-v` удаляет том базы.
