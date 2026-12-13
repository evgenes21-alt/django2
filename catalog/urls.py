# Импорт системы маршрутов Django
from django.urls import path
# Импорт имени приложения (для namespace)
from .apps import CatalogConfig
# Импорт всех представлений (view-классов) из views.py
from .views import ProductListView, ProductDetailView, ProductCreateView, ProductUpdateView, ProductDeleteView, ProductUnpublishView

# Имя приложения — используется для namespace в URL (catalog:product_list)
app_name = CatalogConfig.name

# ==================== МАРШРУТЫ КАТАЛОГА ====================

urlpatterns = [
    # Главная страница каталога — список всех товаров
    # URL: /catalog/
    # Метод: GET
    # View: ProductListView → показывает список товаров
    path("", ProductListView.as_view(), name="product_list"),

    # Страница одного товара — по ID (pk = primary key)
    # URL: /catalog/5/  (pk=5)
    # Метод: GET
    # View: ProductDetailView → показывает детали конкретного товара
    path("<int:pk>/", ProductDetailView.as_view(), name="product_detail"),

    # Страница создания нового товара
    # URL: /catalog/create/
    # Метод: GET (показать форму) / POST (сохранить)
    # View: ProductCreateView → создаёт товар
    path("create/", ProductCreateView.as_view(), name="product_create"),

    # Страница редактирования товара
    # URL: /catalog/5/update  (pk=5)
    # Метод: GET (показать форму) / POST (сохранить изменения)
    # View: ProductUpdateView → редактирует товар
    path("<int:pk>/update", ProductUpdateView.as_view(), name="product_update"),

    # Страница удаления товара
    # URL: /catalog/5/delete  (pk=5)
    # Метод: GET (показать форму подтверждения) / POST (удалить)
    # View: ProductDeleteView → удаляет товар
    path("<int:pk>/delete", ProductDeleteView.as_view(), name="product_delete"),

    # Кнопка скрытия товара с продажи
    # URL: /catalog/5/unpublish  (pk=5)
    # Метод: POST (только отправка данных, без отображения страницы)
    # View: ProductUnpublishView → меняет is_published = False
    path("<int:pk>/unpublish", ProductUnpublishView.as_view(), name="product_unpublish"),
]
