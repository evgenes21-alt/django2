# Импорт вспомогательных функций
from django.shortcuts import get_object_or_404, redirect
# Импорт функций для работы с URL по имени (reverse_lazy, reverse)
from django.urls import reverse_lazy, reverse
# Базовый класс для простых представлений (без шаблонов)
from django.views import View
# Импорт готовых шаблонов Django для CRUD-операций
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView

# Импорт форм валидации (техкомиссия)
from catalog.forms import ProductForm, ProductModeratorForm
# Импорт модели товара
from catalog.models import Product

# Импорт «охранников» — миксинов для проверки прав доступа
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin


# ==================== 1. СПИСОК ТОВАРОВ (Кладовщик-инвентаризатор) ====================

class ProductListView(ListView):
    """
    Показывает список всех товаров.
    Обычные клиенты видят только опубликованные.
    Администраторы видят все, включая скрытые.
    """

    model = Product                          # Работаем с моделью Product
    template_name = "catalog/product_list.html"  # Шаблон отображения
    context_object_name = "products"         # В шаблоне переменная называется «products»

    def get_queryset(self):
        """
        Возвращает список товаров для отображения.
        Переопределяем стандартный метод ListView.
        """
        # По умолчанию показываем только опубликованные товары
        queryset = Product.objects.filter(is_published=True)

        # Проверяем: есть ли у пользователя право «can_unpublish_product»?
        if self.request.user.has_perm("catalog.can_unpublish_product"):
            # Если право есть — показываем ВСЕ товары, включая скрытые
            queryset = Product.objects.all()

        return queryset

    # Аналогия:
    # Обычный клиент → видит только исправные кондиционеры на полке
    # Администратор → видит и бракованные, которые убрали с полки


# ==================== 2. СТРАНИЦА ТОВАРА (Кладовщик-консультант) ====================

class ProductDetailView(DetailView):
    """
    Показывает страницу одного конкретного товара.
    """

    model = Product                              # Работаем с моделью Product
    template_name = "catalog/product_detail.html"  # Шаблон страницы товара
    context_object_name = "product"               # В шаблоне переменная называется «product»

    # Аналогия:
    # Клиент: «Покажите мне Daichi AIR35»
    # Консультант: находит конкретный товар и показывает все детали


# ==================== 3. СОЗДАНИЕ ТОВАРА (Кладовщик-приёмщик) ====================

class ProductCreateView(LoginRequiredMixin, CreateView):
    """
    Добавляет новый товар на склад.
    Только для авторизованных пользователей.
    """

    model = Product                              # Создаём товар
    form_class = ProductForm                     # Используем форму с валидацией (техкомиссию)
    template_name = "catalog/product_form.html"  # Шаблон формы
    success_url = reverse_lazy("catalog:product_list")  # После создания → на список товаров

    def form_valid(self, form):
        """
        Вызывается, если форма прошла валидацию (техкомиссия одобрила).
        """
        # Привязываем автора к товару
        # form.instance — это создаваемый объект товара
        # self.request.user — текущий пользователь
        form.instance.owner = self.request.user

        # Вызываем родительский метод — сохраняем в базу данных
        return super().form_valid(form)

    # Аналогия:
    # Кладовщик получает новую партию:
    # 1. Заполняет карточку (форма)
    # 2. Проверяет на брак (валидация)
    # 3. Ставит свою подпись (owner = user)
    # 4. Отправляет на склад (сохранение)


# ==================== 4. ПРОВЕРКА ВЛАДЕЛЬЦА (Охрана-проверка владельца) ====================

class OwnerRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    """
    Миксин-проверка: только владелец товара может его редактировать.
    """

    def test_func(self):
        """
        Возвращает True, если пользователь = владелец товара.
        Если False — ошибка 403 Forbidden (доступ запрещён).
        """
        # Находим редактируемый объект по ID из URL
        obj = self.get_object()

        # Проверяем: владелец объекта = текущий пользователь?
        return obj.owner == self.request.user

    # Аналогия:
    # Кладовщик хочет переклеить ценник:
    # Охрана: «Вы владелец этой полки?»
    # Да → пускаем
    # Нет → «Это не ваша полка, уходите»


# ==================== 5. РЕДАКТИРОВАНИЕ ТОВАРА (Кладовщик-перемаркировщик) ====================

class ProductUpdateView(OwnerRequiredMixin, UpdateView):
    """
    Редактирует существующий товар.
    Только владелец может редактировать.
    """

    model = Product                              # Редактируем товар
    form_class = ProductForm                     # Используем форму с валидацией
    success_url = reverse_lazy("catalog:product_list")  # После сохранения → на список

    def get_success_url(self):
        """
        Переопределяем URL после сохранения.
        """
        # Перенаправляем на страницу конкретного товара (по его ID)
        return reverse('catalog:product_detail', kwargs={'pk': self.object.pk})

    # Аналогия:
    # Кладовщик меняет ценник:
    # 1. Приходит на свою полку (OwnerRequiredMixin)
    # 2. Меняет цену (UpdateView)
    # 3. Переходит на обновлённую карточку товара


# ==================== 6. УДАЛЕНИЕ ТОВАРА (Кладовщик-утилизатор) ====================

class ProductDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    """
    Удаляет товар со склада.
    Только владелец или пользователь с правом can_delete_product.
    """

    model = Product                              # Удаляем товар
    success_url = reverse_lazy("catalog:product_list")  # После удаления → на список

    def test_func(self):
        """
        Проверка: можно ли удалять?
        """
        # Находим удаляемый объект
        obj = self.get_object()

        # Удаление разрешено, если:
        # 1. Пользователь = владелец ИЛИ
        # 2. У пользователя есть право can_delete_product
        return (
            obj.owner == self.request.user
            or self.request.user.has_perm("catalog.can_delete_product")
        )

    # Аналогия:
    # Кладовщик хочет выбросить бракованный кондиционер:
    # 1. «Вы владелец этой партии?» → Да → пускаем
    # 2. «Или у вас есть право утилизации?» → Да → пускаем
    # 3. Нет → «Не ваш товар, не выбрасывайте»


# ==================== 7. СКРЫТИЕ ТОВАРА (Кладовщик-скрытие) ====================

class ProductUnpublishView(LoginRequiredMixin, UserPassesTestMixin, View):
    """
    Скрывает товар с продажи (снимает с публикации).
    Не удаляет из базы — просто меняет is_published = False.
    """

    def post(self, request, pk):
        """
        Обрабатывает POST-запрос с ID товара в URL.
        """
        # Находим товар. Если нет — ошибка 404
        product = get_object_or_404(Product, pk=pk)

        # Скрываем товар (снимаем с продажи)
        product.is_published = False

        # Сохраняем только поле is_published (экономим ресурсы)
        product.save(update_fields=["is_published"])

        # Перенаправляем на список товаров
        return redirect("catalog:product_list")

    def test_func(self):
        """
        Только пользователи с правом can_unpublish_product.
        """
        return self.request.user.has_perm("catalog.can_unpublish_product")

    # Аналогия:
    # Менеджер снимает товар с продажи:
    # 1. Нажимает кнопку «Скрыть» (POST-запрос)
    # 2. Охрана проверяет: «Есть ли право снимать с продажи?»
    # 3. Да → товар убирают с полки (is_published=False)
    # 4. Клиенты больше не видят
