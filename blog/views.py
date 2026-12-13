# Импорт F-выражений — для атомарного увеличения счётчика просмотров
from django.db.models import F
# Импорт функций для работы с URL по имени
from django.urls import reverse_lazy, reverse
# Импорт готовых шаблонов Django для CRUD-операций
from django.views.generic import ListView, DetailView, UpdateView, DeleteView, CreateView
# Импорт модели блога
from blog.models import Blog


# ==================== 1. СТРАНИЦА ПОСТА (Консультант-показ) ====================

class BlogsDetailView(DetailView):
    """
    Показывает страницу одного поста блога.
    Одновременно увеличивает счётчик просмотров.
    """

    model = Blog                                # Работаем с моделью Blog
    template_name = "blog/blogs_detail.html"    # Шаблон страницы поста
    context_object_name = "blog"                # В шаблоне переменная называется «blog»

    def get_object(self, queryset=None):
        """
        Возвращаем объект поста.
        Переопределяем стандартный метод DetailView.
        """
        # Получаем объект поста (находим по ID из URL)
        obj = super().get_object(queryset)

        # Атомарно увеличиваем счётчик просмотров в базе данных
        # F('views_count') + 1 — безопасно при одновременных запросах
        # Аналогия: как электросчётчик — без ошибок при нагрузках
        Blog.objects.filter(pk=obj.pk).update(views_count=F('views_count') + 1)

        # Возвращаем объект для отображения
        return obj

    # Аналогия:
    # Клиент читает пост → кладовщик ставит плюсик маркером на доске


# ==================== 2. СПИСОК ПОСТОВ (Информационный стенд) ====================

class BlogListView(ListView):
    """
    Показывает список всех опубликованных постов.
    Новые — сверху.
    """

    model = Blog                                # Работаем с моделью Blog
    template_name = "blog/blog_list.html"       # Шаблон списка постов
    context_object_name = "posts"               # В шаблоне переменная называется «posts»
    ordering = ["-created_at"]                  # Сортировка: новые сверху

    def get_queryset(self):
        """
        Возвращаем только опубликованные посты.
        """
        # Фильтруем: только опубликованные (is_published=True)
        # Сортируем по дате (новые сверху)
        return Blog.objects.filter(is_published=True).order_by('-created_at')

    # Аналогия:
    # На стенде висят только одобренные новости
    # Скрытые посты — в ящике, клиенты не видят


# ==================== 3. СОЗДАНИЕ ПОСТА ====================

class BlogCreateView(CreateView):
    """
    Создаёт новый пост в блоге.
    """

    model = Blog                                # Создаём пост
    fields = ("title", "image", "content", "is_published")  # Поля формы
    success_url = reverse_lazy("blog:blog_list")  # После создания → на список постов


# ==================== 4. РЕДАКТИРОВАНИЕ ПОСТА ====================

class BlogUpdateView(UpdateView):
    """
    Редактирует существующий пост.
    """

    model = Blog                                # Редактируем пост
    fields = ("title", "image", "content", "is_published")  # Поля формы

    def get_success_url(self):
        """
        После сохранения — перенаправляем на страницу поста.
        """
        return reverse('blog:blogs_detail', kwargs={'pk': self.object.pk})
    # success_url = reverse_lazy("blog:blogs_detail")


# ==================== 5. УДАЛЕНИЕ ПОСТА ====================

class BlogDeleteView(DeleteView):
    """
    Удаляет пост из блога.
    """

    model = Blog                                # Удаляем пост
    success_url = reverse_lazy("blog:blog_list")  # После удаления → на список постов
