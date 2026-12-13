# Импорт инструментов Django для создания форм (проверка данных, поля)
from django import forms
# Импорт модели Product — форма будет создана на её основе
from catalog.models import Product


# ==================== СПИСОК ЗАПРЕЩЁННЫХ СЛОВ ====================

# Аналогия: список запрещённых товаров на складе
# Если слово найдено в названии или описании — форма вернёт ошибку
FORBIDDEN_WORDS = [
    "казино",
    "криптовалюта",
    "крипта",
    "биржа",
    "дешево",
    "бесплатно",
    "обман",
    "полиция",
    "радар",
]


# ==================== ФОРМА ТОВАРА (Основная техкомиссия) ====================

class ProductForm(forms.ModelForm):
    """
    Форма для создания и редактирования товара.
    Автоматически создаёт поля из модели Product.
    """

    class Meta:
        model = Product          # Форма для модели Product
        exclude = ("owner",)     # Исключаем поле owner — оно заполняется автоматически
        fields = "__all__"       # Все поля модели (кроме исключённых)

    def __init__(self, *args, **kwargs):
        """
        Конструктор формы — вызывается при создании формы.
        *args, **kwargs — все аргументы (включая существующий товар для редактирования).
        """
        # Вызываем родительский конструктор (базовая логика Django)
        super(ProductForm, self).__init__(*args, **kwargs)

        # Добавляем CSS Bootstrap и подсказки к полям
        # class='form-control' — стили Bootstrap
        # placeholder='Введите название' — текст-подсказка в поле
        self.fields['name'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Введите название'})
        self.fields['description'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Введите описание'})
        self.fields['price'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Введите цену'})

    def clean_name(self):
        """
        Проверка названия товара — «техкомиссия» для поля name.
        """
        # Получаем значение поля (если пусто — пустая строка)
        name = self.cleaned_data.get("name", "")

        # Приводим к нижнему регистру для сравнения
        # «Казино» → «казино», чтобы не пропустить
        name_lower = name.lower()

        # Проверяем каждое запрещённое слово
        for word in FORBIDDEN_WORDS:
            if word in name_lower:
                # Если нашли — добавляем ошибку к полю name
                # Аналогия: «Товар: Казино-кондиционер → Техкомиссия: Запрещённое слово → Брак → Возвращают»
                self.add_error('name', f'В названии запрещено использовать слово «{word}».')

        # Возвращаем проверенное значение
        return name

    def clean_description(self):
        """
        Проверка описания товара — та же логика, что и для name.
        """
        description = self.cleaned_data.get("description", "")
        description_lower = description.lower()

        for word in FORBIDDEN_WORDS:
            if word in description_lower:
                # Аналогия: описание содержит «бесплатно» → техкомиссия не пропускает
                self.add_error('description', f'В описании запрещено использовать слово «{word}».')

        return description

    def clean_price(self):
        """
        Проверка цены — цена должна быть больше нуля.
        """
        price = self.cleaned_data.get('price')

        # Если цена указана и она <= 0 — ошибка
        # Аналогия: «Товар: цена -500₽ → Техкомиссия: Цена отрицательная → Брак»
        if price is not None and price <= 0:
            raise forms.ValidationError('Цена не может быть отрицательной.')

        # Возвращаем проверенное значение
        return price


# ==================== ФОРМА МОДЕРАТОРА ====================

class ProductModeratorForm(forms.ModelForm):
    """
    Форма только для одного поля — is_published.
    Используется модераторами для публикации/скрытия товаров.
    """

    class Meta:
        model = Product
        fields = ('is_published',)

    # Аналогия:
    # Обычный кладовщик → заполняет полную карточку (ProductForm)
    # Модератор → только ставит штамп "Одобрено" (ProductModeratorForm)
