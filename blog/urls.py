# Импорт системы маршрутов Django
from django.urls import path

# Импорт всех представлений (view-классов) из views.py
from blog.views import BlogsDetailView, BlogListView, BlogUpdateView, BlogCreateView, BlogDeleteView

# Имя приложения — используется для namespace в URL (blog:blog_list)
app_name = "blog"

# ==================== МАРШРУТЫ БЛОГА ====================

urlpatterns = [
    # Страница одного поста — по ID (pk = primary key)
    # URL: /blog/5/  (pk=5)
    # Метод: GET
    # View: BlogsDetailView → показывает пост + увеличивает views_count
    path("<int:pk>/", BlogsDetailView.as_view(), name="blogs_detail"),

    # Главная страница блога — список всех опубликованных постов
    # URL: /blog/
    # Метод: GET
    # View: BlogListView → показывает список
    path("", BlogListView.as_view(), name="blog_list"),

    # Страница создания нового поста
    # URL: /blog/create/
    # Метод: GET (показать форму) / POST (сохранить)
    # View: BlogCreateView → создаёт пост
    path("create/", BlogCreateView.as_view(), name="blog_create"),

    # Страница редактирования поста
    # URL: /blog/5/update/  (pk=5)
    # Метод: GET (показать форму) / POST (сохранить изменения)
    # View: BlogUpdateView → редактирует пост
    path("<int:pk>/update/", BlogUpdateView.as_view(), name="blog_update"),

    # Страница удаления поста
    # URL: /blog/5/delete/  (pk=5)
    # Метод: GET (показать форму подтверждения) / POST (удалить)
    # View: BlogDeleteView → удаляет пост
    path("<int:pk>/delete/", BlogDeleteView.as_view(), name="blog_delete"),
]
