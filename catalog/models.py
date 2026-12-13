# Импорт настроек проекта (для связи с моделью пользователя)
from django.conf import settings
# Импорт инструментов Django для создания таблиц в базе данных
from django.db import models


# ==================== КАТЕГОРИИ (Полки на складе) ====================

class Category(models.Model):
    """
    Категория — это «полка» на складе.
    Например: «Кондиционеры», «Сплит-системы», «Канальные».
    """

    # Название категории — текстовое поле до 100 символов
    # verbose_name — красивое имя для админки
    # help_text — подсказка под полем в форме
    name = models.CharField(
        max_length=100,
        verbose_name="Наименование",
        help_text="Введите наименование категории",
    )

    # Описание категории — длинный текст, необязательное поле
    # blank=True — можно оставить пустым при заполнении формы
    description = models.TextField(blank=True, verbose_name="описание")

    class Meta:
        # Настройки отображения модели в админке
        verbose_name = "Категория"           # Ед. число: «Добавить категорию»
        verbose_name_plural = "Категории"    # Мн. число: «Категории»
        ordering = ["name"]                  # Сортировка по имени (А→Я)

    def __str__(self):
        # Что показывать, когда Django нужно представить категорию текстом
        # В админке и выпадающих списках будет видно название, а не "<Category object>"
        return self.name


# ==================== ТОВАРЫ (Карточки на складе) ====================

class Product(models.Model):
    """
    Товар — это «карточка» на складе.
    Каждая запись в этой таблице = один кондиционер.
    """

    # Название товара — до 100 символов
    name = models.CharField(
        max_length=100,
        verbose_name="Наименование",
        help_text="Введите наименование товара",
    )

    # Признак публикации — булево поле (True/False)
    # default=False — по умолчанию товар скрыт (нужно опубликовать модератору)
    # Аналогия: «На полке» (True) или «В подсобке» (False)
    is_published = models.BooleanField(
        "Признак публикации",
        default=False,
    )

    # Подробное описание — до 1500 символов, необязательное поле
    description = models.TextField(max_length=1500, blank=True, verbose_name="Описание")

    # Картинка товара — сохраняется в папку media/products/
    # blank=True — картинка необязательная
    # null=True — в базе может быть NULL
    image = models.ImageField(
        upload_to="products/", blank=True, null=True, verbose_name="Изображение"
    )

    # Связь с категорией (ForeignKey) — «многие к одному»
    # on_delete=models.SET_NULL — если категорию удалят, товар не удалится
    # blank=True, null=True — категория необязательна
    # Аналогия: товар привязан к полке. Если полку уберут — товар никуда не денется
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        verbose_name="Категория",
        blank=True,
        null=True,
    )

    # Владелец товара — связь с моделью пользователя
    # settings.AUTH_USER_MODEL — ссылка на вашу кастомную модель User (из users/models.py)
    # Аналогия: на карточке товара подпись кладовщика: «Принял — Петров»
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        verbose_name="Владелец",
        blank=True,
        null=True,
    )

    # Цена — точное число (не Float, а Decimal, чтобы не было ошибок округления)
    # max_digits=10 — максимум 10 цифр
    # decimal_places=2 — 2 знака после запятой (копейки)
    # Почему не FloatField? 0.1 + 0.2 = 0.30000000000000004 (Float). Decimal точный.
    price = models.DecimalField(
        max_digits=10, decimal_places=2, verbose_name="Цена за покупку"
    )

    # Дата создания — автоматически ставится при создании (один раз)
    # auto_now_add=True — нельзя изменить после создания
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Дата создания")

    # Дата последнего изменения — обновляется при каждом сохранении
    # auto_now=True — Django сам обновляет при каждом save()
    updated_at = models.DateTimeField(
        auto_now=True, verbose_name="Дата последнего изменения"
    )

    class Meta:
        # Настройки отображения в админке
        verbose_name = "Товар"
        verbose_name_plural = "Товары"

        # Сортировка по умолчанию: новые сверху (минус "-" = убывание)
        ordering = ["-created_at"]

        # Кастомные права доступа для пользователей
        # can_unpublish_product — право скрыть товар с продажи
        # can_delete_product — право удалить чужой товар
        permissions = [
            ("can_unpublish_product", "Can unpublish product"),
            ("can_delete_product", "Can delete product"),
        ]

    def __str__(self):
        # Что показывать, когда Django нужно представить товар текстом
        # В админке и выпадающих списках будет видно название
        return self.name
