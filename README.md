# Интернет-магазин Megano

Django REST API для интернет-магазина электроники.

## Описание

Проект представляет собой backend для интернет-магазина с полным функционалом: каталог товаров, корзина, оформление заказов, система отзывов с рейтингом, авторизация и профиль пользователя.

## Технологии

- Backend: Django 5.0 + Django REST Framework
- Database: SQLite
- Authentication: Django Session Authentication
- Frontend: HTML/CSS/JS (готовый шаблон Megano)

## Установка

1. Клонирование репозитория:
git clone <URL_РЕПОЗИТОРИЯ>
cd python_django_diploma/diploma-backend

2. Создание виртуального окружения:
Windows: python -m venv venv && venv\Scripts\activate
Linux/Mac: python3 -m venv venv && source venv/bin/activate

3. Установка зависимостей:
pip install -r requirements.txt

4. Применение миграций:
python manage.py migrate

5. Создание суперпользователя (опционально):
python manage.py createsuperuser

6. Запуск сервера:
python manage.py runserver

Сервер доступен по адресу: <http://127.0.0.1:8000/>

## 📸 Скриншоты

### Главная страница магазина

![Главная страница](screenshots/home_page.png)

### Популярные товары

![Популярные товары](screenshots/popular.png)

### Страница покупки

![Покупка](screenshots/buy.png)

### Оформление заказа

![Оформление заказа](screenshots/order_placing.png)

### Панель администратора

![Админ панель](screenshots/admin_panel.png)

## API Endpoints

### КАТАЛОГ ТОВАРОВ

- GET /api/catalog/ - Список товаров (с фильтрами и сортировкой)
- GET /api/product/{id}/ - Детальная информация о товаре
- GET /api/categories/ - Список категорий
- GET /api/tags/ - Список тегов
- GET /api/products/popular/ - Популярные товары (рейтинг >= 4.0)
- GET /api/products/limited/ - Товары с бесплатной доставкой
- GET /api/banners/ - Баннеры

Параметры фильтрации для /api/catalog/:

- filter[name] - поиск по названию
- filter[minPrice] - минимальная цена
- filter[maxPrice] - максимальная цена
- filter[available] - только в наличии (true/false)
- filter[freeDelivery] - бесплатная доставка (true/false)
- sort - поле для сортировки (price, date, rating, title)
- sortType - направление (inc/dec)

### КОРЗИНА

- GET /api/basket/ - Получить содержимое корзины
- POST /api/basket/ - Добавить товар в корзину
- DELETE /api/basket/ - Очистить корзину

### ЗАКАЗЫ

- GET /api/orders/ - Список заказов пользователя
- POST /api/orders/ - Создать новый заказ
- GET /api/orders/{id}/ - Детали заказа
- POST /api/order/{id}/ - Подтвердить заказ

### ОПЛАТА

- POST /api/payment/{order_id}/
- Обработка оплаты заказа

### АВТОРИЗАЦИЯ И ПРОФИЛЬ

- POST /sign-in/ - Вход (username, password)
- POST /sign-up/ - Регистрация (name, username, password)
- POST /sign-out/ - Выход
- GET /profile/ - Получить данные профиля
- POST /profile/ - Обновить профиль (fullName, email, phone)
- POST /profile/avatar/ - Загрузить аватар
- POST /profile/password/ - Сменить пароль

### ОТЗЫВЫ

- POST /product/{id}/review/ - Добавить отзыв (author, email, text, rate)

После добавления отзыва автоматически пересчитывается:

- Средний рейтинг товара (rating)
- Количество отзывов (reviews_count)

## Административная панель

Доступна по адресу: <http://127.0.0.1:8000/admin/>

### В админке можно управлять

- Товарами (Product)
- Категориями (Category)
- Тегами (Tag)
- Отзывами (Review)
- Заказами (Orders)
- Пользователями (Users)

## Тестирование API

Через браузер: просто откройте endpoint в браузере для GET-запросов.

Через Insomnia/Postman:

1. Регистрация: POST /sign-up/?name=Test&username=testuser&password=123456
2. Вход: POST /sign-in/?username=testuser&password=123456
3. Получить профиль: GET /profile/ (требуется авторизация)
4. Добавить отзыв: POST /product/1/review/ с JSON body

## Структура проекта

```diploma-backend/
├── accounts/           # Приложение авторизации и профиля
├── basket/             # Корзина покупок
├── orders/             # Заказы и оплата
├── products/           # Каталог товаров, отзывы
├── frontend/           # Шаблоны и статика
├── megano/             # Основные настройки проекта
├── manage.py
├── requirements.txt
└── README.md
```

## Основные возможности

- Полноценный REST API
- Фильтрация и сортировка товаров
- Сессионная аутентификация
- Автоматический пересчёт рейтинга товаров
- Корзина с сохранением в сессии
- Оформление заказов с оплатой
- Административная панель Django
- Готовый frontend-шаблон

## Примечания

- API протестирован через Insomnia
- Все endpoints соответствуют спецификации Swagger
- Для работы с профилем требуется авторизация
- Рейтинг товара пересчитывается автоматически после каждого отзыва

## Автор

Михаил Стариков
