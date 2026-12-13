# Импорт стандартных представлений входа/выхода от Django
from django.contrib.auth.views import LoginView, LogoutView
# Импорт системы маршрутов
from django.urls import path
# Импорт имени приложения (для namespace)
from users.apps import UsersConfig
# Импорт наших представлений
from users.views import RegisterView, email_verification, ProfileView

# Имя приложения — используется для namespace в URL (users:login)
app_name = UsersConfig.name

# ==================== МАРШРУТЫ АВТОРИЗАЦИИ ====================

urlpatterns = [
    # Страница входа в систему
    # URL: /users/login/
    # Метод: GET (показать форму) / POST (ввести email+пароль)
    # View: LoginView (стандартное от Django)
    # template_name — наш шаблон login.html
    path('login/', LoginView.as_view(template_name="login.html"), name="login"),

    # Страница выхода из системы
    # URL: /users/logout/
    # Метод: GET (разлогинить)
    # next_page — после выхода перенаправить в каталог
    path('logout/', LogoutView.as_view(next_page='catalog:product_list'), name='logout'),

    # Страница регистрации
    # URL: /users/register/
    # Метод: GET (показать форму) / POST (зарегистрироваться)
    # View: RegisterView → создаёт пользователя с токеном
    path('register/', RegisterView.as_view(), name='register'),

    # Подтверждение почты — по токену из письма
    # URL: /users/email-confirm/a3f8b...  (token)
    # Метод: GET (переход по ссылке)
    # View: email_verification → активирует пользователя
    path("email-confirm/<str:token>/", email_verification, name='email-confirm'),

    # Страница профиля — редактирование
    # URL: /users/profile/
    # Метод: GET (показать форму) / POST (сохранить изменения)
    # View: ProfileView → только для авторизованных
    path('profile/', ProfileView.as_view(), name='profile'),
]
