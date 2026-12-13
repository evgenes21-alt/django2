# Импорт инструментов Django для создания форм
from django import forms
# Импорт базовой формы создания пользователя от Django
from django.contrib.auth.forms import UserCreationForm
# Импорт модели пользователя
from .models import User
# Импорт модуля регулярных выражений для проверки телефона
import re


# ==================== 1. ФОРМА РЕГИСТРАЦИИ ====================

class CustomUserCreationForm(UserCreationForm):
    """
    Форма регистрации нового пользователя.
    Наследуем от стандартной UserCreationForm Django.
    """

    # Поле телефона — необязательное, с подсказкой
    phone = forms.CharField(
        max_length=15,
        required=False,
        help_text='Необязательное поле. Введите ваш номер телефона.'
    )

    class Meta(UserCreationForm.Meta):
        model = User                              # Наша кастомная модель User
        # Поля формы: email, имя, фамилия, телефон, два пароля
        fields = ('email', 'first_name', 'last_name', 'phone', 'password1', 'password2')

    def clean_phone(self):
        """
        Проверка номера телефона при регистрации.
        """
        phone = self.cleaned_data.get('phone')

        # Если телефон указан — проверяем, что только цифры
        if phone and not phone.isdigit():
            raise forms.ValidationError('Phone number must contain only digits.')

        return phone

    # Аналогия:
    # При заполнении трудовой книжки поле «телефон» необязательное
    # Но если заполнили — должны быть только цифры


# ==================== 2. ФОРМА РЕДАКТИРОВАНИЯ ПРОФИЛЯ ====================

class ProfileUpdateForm(forms.ModelForm):
    """
    Форма редактирования профиля пользователя.
    """

    class Meta:
        model = User                              # Наша кастомная модель User
        # Поля, которые можно редактировать
        fields = ('email', 'first_name', 'last_name', 'phone', 'tg_name', 'avatar', 'country')

    def clean_email(self):
        """
        Проверка email — не занят ли другим пользователем.
        """
        email = self.cleaned_data.get('email')

        # Ищем другого пользователя с таким же email
        # exclude pk=self.instance.pk — исключаем текущего пользователя (иначе свой же email будет «занят»)
        if User.objects.exclude(pk=self.instance.pk).filter(email=email).exists():
            raise forms.ValidationError('Этот email уже занят другим пользователем.')

        return email

    def clean_phone(self):
        """
        Проверка номера телефона при редактировании.
        """
        phone = self.cleaned_data.get('phone')

        # Регулярное выражение: +, затем 7-15 цифр, пробелы разрешены
        # r'\+?\d{7,15}' — + может быть, потом 7-15 цифр
        # phone.replace(' ', '') — убираем пробелы перед проверкой
        if phone and not re.fullmatch(r'\+?\d{7,15}', phone.replace(' ', '')):
            raise forms.ValidationError('Введите номер в формате +79991234567.')

        return phone

    # Аналогия:
    # Водитель приходит менять данные в карточке:
    # 1. Email — проверяем, что не занял чужой
    # 2. Телефон — проверяем формат (+7999...)
