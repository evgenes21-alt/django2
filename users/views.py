# Импорт генератора случайных токенов для подтверждения почты
import secrets

# Импорт функции отправки email-писем
from django.core.mail import send_mail
# Импорт вспомогательных функций: redirect (перенаправление), get_object_or_404 (поиск или 404)
from django.shortcuts import redirect, get_object_or_404
# Импорт функций для работы с URL по имени
from django.urls import reverse_lazy, reverse
# Импорт готовых шаблонов для создания и редактирования
from django.views.generic.edit import CreateView, UpdateView

# Импорт адреса отправителя из настроек проекта
from config.settings import EMAIL_HOST_USER
# Импорт модели пользователя
from .models import User
# Импорт форм регистрации и редактирования профиля
from .forms import CustomUserCreationForm, ProfileUpdateForm

# Миксин для проверки авторизации
from django.contrib.auth.mixins import LoginRequiredMixin


# ==================== 1. РЕГИСТРАЦИЯ (Оформление пропуска) ====================

class RegisterView(CreateView):
    """
    Регистрация нового пользователя.
    После регистрации — отправка письма с ссылкой подтверждения.
    """

    model = User                                # Работаем с моделью User
    form_class = CustomUserCreationForm          # Используем кастомную форму регистрации
    template_name = 'register.html'              # Шаблон страницы регистрации
    success_url = reverse_lazy('users:login')    # После регистрации → на страницу входа

    def dispatch(self, request, *args, **kwargs):
        """
        Проверка: если пользователь уже вошёл — не пускаем на регистрацию.
        """
        # Если пользователь авторизован → перенаправляем в каталог
        if request.user.is_authenticated:
            return redirect('catalog:product_list')

        # Иначе — продолжаем обычную обработку
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        """
        Вызывается, если форма прошла валидацию.
        """
        # Получаем пользователя из формы, но НЕ сохраняем сразу
        user = form.save(commit=False)

        # Помечаем пользователя как неактивный (нужно подтвердить почту)
        user.is_active = False

        # Генерируем случайный токен (16 байт в hex-формате)
        # Аналогия: одноразовый код из СМС
        user.token = secrets.token_hex(16)

        # Сохраняем пользователя в базу
        user.save()

        # Получаем адрес сайта (например, 127.0.0.1:8000)
        host = self.request.get_host()

        # Формируем ссылку подтверждения
        url = f'http://{host}/users/email-confirm/{user.token}/'

        # Отправляем письмо с ссылкой
        send_mail(
            subject='Подтверждение почты',                          # Тема письма
            message=f'Привет! Перейди по ссылке для подтверждения почты: {url}',  # Текст
            from_email=EMAIL_HOST_USER,                              # От кого
            recipient_list=[user.email],                             # Кому
        )

        # Возвращаем стандартный ответ (перенаправление на success_url)
        return super().form_valid(form)

    # Аналогия процесса:
    # 1. Клиент заполняет форму → как заполнение трудовой книжки
    # 2. Приходит письмо с ссылкой → как письмо из кадров
    # 3. Переходит по ссылке → приходит в охрану
    # 4. Пропуск активируется → охранник ставит печать


# ==================== 2. ПОДТВЕРЖДЕНИЕ ПОЧТЫ (Охрана-печать) ====================

def email_verification(request, token):
    """
    Активация аккаунта по ссылке из письма.
    Это не class-based view, а обычная функция.
    """
    # Находим пользователя по токену. Если нет — ошибка 404
    user = get_object_or_404(User, token=token)

    # Активируем аккаунт
    user.is_active = True

    # Очищаем токен (больше не нужен)
    user.token = None

    # Сохраняем изменения
    user.save()

    # Перенаправляем на страницу входа
    return redirect(reverse("users:login"))

    # Аналогия:
    # Клиент переходит по ссылке → как приходит в охрану
    # Охрана проверяет токен → как проверка пропуска
    # Пропуск активируется → охранник ставит печать


# ==================== 3. ПРОФИЛЬ (Личное дело) ====================

class ProfileView(LoginRequiredMixin, UpdateView):
    """
    Редактирование профиля пользователя.
    Только для авторизованных.
    """

    model = User                                # Редактируем пользователя
    form_class = ProfileUpdateForm              # Форма редактирования профиля
    template_name = 'profile.html'              # Шаблон страницы профиля
    success_url = reverse_lazy('catalog:product_list')  # После сохранения → в каталог

    def get_object(self, queryset=None):
        """
        Возвращаем текущего пользователя.
        """
        # Пользователь редактирует только себя (self.request.user)
        return self.request.user

    # Аналогия:
    # Водитель приходит в кадровую → меняет номер телефона в личной карточке
    # Но не может менять чужие карточки
