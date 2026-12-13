# Импорт настроек проекта (для MEDIA_URL и MEDIA_ROOT)
from django.conf import settings
# Импорт функции для отдачи загруженных файлов (картинок, аватаров)
from django.conf.urls.static import static
# Импорт админки Django
from django.contrib import admin
# Импорт системы маршрутов
from django.urls import path, include
# Импорт перенаправления (редиректа)
from django.views.generic import RedirectView

# ==================== ГЛАВНЫЕ МАРШРУТЫ ПРОЕКТА ====================

urlpatterns = [
    # Админ-панель Django
    # URL: /admin/
    # Доступ: только суперпользователи (is_staff=True)
    path("admin/", admin.site.urls),

    # Маршруты каталога — подключаются из catalog/urls.py
    # URL: /catalog/...
    # Все URL с префиксом /catalog/ передаются в приложение catalog
    path("catalog/", include("catalog.urls")),

    # Маршруты блога — подключаются из blog/urls.py
    # URL: /blog/...
    # Все URL с префиксом /blog/ передаются в приложение blog
    path("blog/", include("blog.urls")),

    # Маршруты авторизации — подключаются из users/urls.py
    # URL: /users/...
    # Все URL с префиксом /users/ передаются в приложение users
    path("users/", include("users.urls")),

    # Главная страница — перенаправление на каталог
    # URL: /  (корень сайта)
    # Действие: автоматический редирект на /catalog/
    path("", RedirectView.as_view(url="/catalog/"), name="home"),
]

# ==================== ОТДАЧА ЗАГРУЖЕННЫХ ФАЙЛОВ ====================

# Разрешаем отдавать файлы из папки media/ (картинки товаров, аватары)
# Работает только при DEBUG=True
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

# Аналогия:
# /admin/ → диспетчерская (только для своих)
# /catalog/ → склад товаров
# /blog/ → информационный стенд
# /users/ → пропускная система
# / → пересадка на склад
