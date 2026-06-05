Веб-сервис для автоматизации работы со складскими запасами
Серверная часть веб-приложения для управления складским учётом. Реализована на Django с использованием Django REST Framework. Система обеспечивает хранение данных о товарах, категориях, поставщиках и складских операциях, а также предоставляет REST API для взаимодействия с клиентской частью.

Функциональность
Регистрация и аутентификация пользователей по JWT-токенам

Разграничение прав доступа: кладовщик и администратор

Ведение справочника товаров (CRUD)

Управление категориями и поставщиками

Оформление прихода товара с автоматическим увеличением остатка

Оформление расхода товара с проверкой достаточности остатка

Просмотр журнала складских операций с фильтрацией

Поиск товаров по названию и артикулу

Цветовая индикация низких и нулевых остатков

Технологический стек
Компонент	Технология
Язык программирования	Python 3.10+
Фреймворк	Django 5.1
REST API	Django REST Framework 3.15
Аутентификация	Simple JWT
База данных	PostgreSQL 16 / SQLite
Кросс-доменные запросы	django-cors-headers
Фильтрация	django-filter
Клиентская часть	Vue.js 3 (SPA)
Структура проекта
text
warehouse_project/
│
├── config/                    # Конфигурация проекта
│   ├── settings.py            # Настройки Django
│   ├── urls.py                # Корневая маршрутизация
│   ├── wsgi.py                # Точка входа WSGI
│   └── exceptions.py          # Обработчик ошибок
│
├── users/                     # Пользователи и аутентификация
│   ├── models.py              # Модель User (AbstractUser)
│   ├── serializers.py         # RegisterSerializer, UserSerializer
│   ├── views.py               # RegisterView, MeView
│   └── urls.py                # /api/auth/*
│
├── products/                  # Товары и справочники
│   ├── models.py              # Category, Supplier, Product
│   ├── serializers.py         # Сериализаторы товаров
│   ├── views.py               # ViewSet для товаров, категорий, поставщиков
│   ├── urls.py                # /api/products/*, /api/categories/*, /api/suppliers/*
│   └── permissions.py         # IsAdminOrReadOnly
│
├── operations/                # Складские операции
│   ├── models.py              # InventoryTransaction
│   ├── serializers.py         # Сериализатор с бизнес-валидацией
│   ├── views.py               # ViewSet с фильтрацией
│   └── urls.py                # /api/operations/*
│
├── manage.py                  # Управляющий скрипт Django
└── requirements.txt           # Зависимости
Установка и запуск
1. Клонирование репозитория
bash
git clone <url-репозитория>
cd warehouse_project
2. Создание виртуального окружения
bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux / macOS
source venv/bin/activate
3. Установка зависимостей
bash
pip install -r requirements.txt
4. Настройка базы данных
По умолчанию проект использует SQLite — дополнительная настройка не требуется.

Для переключения на PostgreSQL откройте config/settings.py и замените блок DATABASES:

python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'warehouse_db',
        'USER': 'warehouse_user',
        'PASSWORD': 'secure_password',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
Предварительно создайте базу данных и пользователя в PostgreSQL.

5. Применение миграций
bash
python manage.py migrate
6. Создание суперпользователя
bash
python manage.py createsuperuser
7. Запуск сервера
bash
python manage.py runserver
Сервер запустится по адресу: http://127.0.0.1:8000/

API-эндпоинты
Аутентификация
Метод	URL	Описание
POST	/api/auth/register/	Регистрация пользователя
POST	/api/auth/login/	Вход, получение JWT-токенов
POST	/api/auth/refresh/	Обновление access-токена
GET	/api/auth/me/	Профиль текущего пользователя
Товары
Метод	URL	Описание	Доступ
GET	/api/products/	Список товаров	Авторизованные
POST	/api/products/	Создание товара	Admin
GET	/api/products/{id}/	Детали товара	Авторизованные
PUT	/api/products/{id}/	Обновление товара	Admin
DELETE	/api/products/{id}/	Удаление товара	Admin
Категории
Метод	URL	Описание	Доступ
GET	/api/categories/	Список категорий	Авторизованные
POST	/api/categories/	Создание категории	Admin
PUT	/api/categories/{id}/	Обновление категории	Admin
DELETE	/api/categories/{id}/	Удаление категории	Admin
Поставщики
Метод	URL	Описание	Доступ
GET	/api/suppliers/	Список поставщиков	Авторизованные
POST	/api/suppliers/	Создание поставщика	Admin
PUT	/api/suppliers/{id}/	Обновление поставщика	Admin
DELETE	/api/suppliers/{id}/	Удаление поставщика	Admin
Складские операции
Метод	URL	Описание	Доступ
GET	/api/operations/	Журнал операций	Авторизованные
POST	/api/operations/	Создание операции	Авторизованные
GET	/api/operations/{id}/	Детали операции	Авторизованные
Параметры фильтрации для GET /api/operations/:

transaction_type — фильтр по типу (in / out)

product — фильтр по ID товара

Роли пользователей
Роль	Права
warehouse_worker (Кладовщик)	Просмотр товаров и справочников, создание операций прихода и расхода, просмотр журнала
admin (Администратор)	Все права кладовщика + создание, редактирование и удаление товаров, категорий, поставщиков
Бизнес-логика
При создании расхода (transaction_type: "out") сервер проверяет, что product.current_stock >= quantity. Если товара недостаточно, возвращается ошибка 400.

При успешном создании операции остаток товара обновляется автоматически: приход увеличивает current_stock, расход — уменьшает.

Удаление категории, к которой привязаны товары, запрещено (ограничение PROTECT).

Удаление поставщика обнуляет ссылку на него у связанных товаров (ограничение SET_NULL).

Тестирование API
Для ручного тестирования рекомендуется использовать Postman.

Пример запроса на вход:

text
POST http://127.0.0.1:8000/api/auth/login/
Content-Type: application/json

{
    "username": "admin",
    "password": "your_password"
}
Пример запроса на расход:

text
POST http://127.0.0.1:8000/api/operations/
Authorization: Bearer <access_token>
Content-Type: application/json

{
    "product": 1,
    "transaction_type": "out",
    "quantity": 10,
    "notes": "Отгрузка клиенту"
}
Клиентская часть
Клиентская часть реализована в виде SPA на Vue.js 3 и находится в отдельной директории frontend/. Для запуска:

bash
cd frontend
npm install
npm run dev
Основные страницы интерфейса:

Страница авторизации

Страница складских запасов с таблицей товаров, фильтрацией и поиском

Журнал складских операций с фильтрацией

Справочники категорий и поставщиков

Формы создания и редактирования товаров

Форма проведения складской операции