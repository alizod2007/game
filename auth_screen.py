from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.popup import Popup
from kivy.uix.spinner import Spinner
from kivy.clock import mainthread, Clock
from kivy.metrics import dp

import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from components.api_client import api_client

COLORS = {
    'primary': (0.15, 0.39, 0.92, 1),
    'background': (0.05, 0.05, 0.08, 1),
    'card_bg': (0.10, 0.10, 0.13, 1),
    'text_primary': (1, 1, 1, 0.95),
    'text_secondary': (0.65, 0.65, 0.70, 1),
    'border': (0.15, 0.15, 0.20, 1),
    'input_bg': (0.10, 0.10, 0.13, 1),
}


class AuthScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.build_ui()

    def build_ui(self):
        main_layout = BoxLayout(orientation='vertical', padding=[dp(24), dp(40)])

        # Логотип
        logo_layout = BoxLayout(orientation='vertical', size_hint_y=None, height=dp(150), spacing=dp(12))

        icon_box = BoxLayout(size_hint_y=None, height=dp(70), size_hint_x=None, width=dp(70),
                             pos_hint={'center_x': 0.5})
        icon_box.add_widget(Label(text='⚡', font_size='36sp', color=COLORS['primary']))
        logo_layout.add_widget(icon_box)

        logo_layout.add_widget(Label(
            text='EV Станция',
            font_size='28sp',
            bold=True,
            color=COLORS['primary'],
            halign='center',
            size_hint_y=None,
            height=dp(40)
        ))
        logo_layout.add_widget(Label(
            text='Заряжайся с комфортом',
            font_size='13sp',
            color=COLORS['text_secondary'],
            halign='center',
            size_hint_y=None,
            height=dp(20)
        ))
        main_layout.add_widget(logo_layout)

        # Поля ввода
        main_layout.add_widget(Label(
            text='Email',
            font_size='13sp',
            color=COLORS['text_primary'],
            size_hint_y=None,
            height=dp(25),
            halign='left'
        ))

        self.email_input = TextInput(
            hint_text='example@mail.ru',
            multiline=False,
            size_hint_y=None,
            height=dp(52),
            background_color=COLORS['input_bg'],
            foreground_color=COLORS['text_primary'],
            cursor_color=COLORS['primary'],
            padding=[dp(16), dp(14)],
            font_size='15sp'
        )
        main_layout.add_widget(self.email_input)

        main_layout.add_widget(Label(
            text='Пароль',
            font_size='13sp',
            color=COLORS['text_primary'],
            size_hint_y=None,
            height=dp(25),
            halign='left'
        ))

        self.password_input = TextInput(
            hint_text='••••••••',
            password=True,
            multiline=False,
            size_hint_y=None,
            height=dp(52),
            background_color=COLORS['input_bg'],
            foreground_color=COLORS['text_primary'],
            cursor_color=COLORS['primary'],
            padding=[dp(16), dp(14)],
            font_size='15sp'
        )
        main_layout.add_widget(self.password_input)

        # Кнопка входа
        login_btn = Button(
            text='Войти',
            size_hint_y=None,
            height=dp(52),
            background_color=COLORS['primary'],
            color=(1, 1, 1, 1),
            font_size='16sp',
            bold=True
        )
        login_btn.bind(on_press=self.on_login)
        main_layout.add_widget(login_btn)

        # Регистрация
        register_layout = BoxLayout(size_hint_y=None, height=dp(30), spacing=dp(5))
        register_layout.add_widget(Label(
            text='Нет аккаунта?',
            font_size='13sp',
            color=COLORS['text_secondary'],
            size_hint_x=0.6,
            halign='right'
        ))
        register_btn = Button(
            text='Зарегистрироваться',
            size_hint_x=0.4,
            background_normal='',
            color=COLORS['primary'],
            font_size='13sp',
            bold=True
        )
        register_btn.bind(on_press=self.on_register)
        register_layout.add_widget(register_btn)
        main_layout.add_widget(register_layout)

        # Поддержка внизу
        support_layout = BoxLayout(orientation='vertical', size_hint_y=None, height=dp(60), spacing=dp(5))
        support_layout.add_widget(Label(
            text='Есть вопросы? Свяжитесь с поддержкой',
            font_size='12sp',
            color=COLORS['text_secondary'],
            halign='center',
            size_hint_y=None,
            height=dp(20)
        ))
        support_layout.add_widget(Label(
            text='support@evstation.ru',
            font_size='12sp',
            bold=True,
            color=COLORS['primary'],
            halign='center',
            size_hint_y=None,
            height=dp(20)
        ))
        main_layout.add_widget(support_layout)

        self.add_widget(main_layout)

        Clock.schedule_once(lambda dt: setattr(self.email_input, 'focus', True), 0.5)

    def on_touch_down(self, touch):
        if self.email_input.focus and not self.email_input.collide_point(*touch.pos):
            self.email_input.focus = False
        if self.password_input.focus and not self.password_input.collide_point(*touch.pos):
            self.password_input.focus = False
        return super().on_touch_down(touch)

    @mainthread
    def show_popup(self, title, message, is_error=True):
        content = BoxLayout(orientation='vertical', padding=10, spacing=10)
        content.add_widget(Label(text=message, color=COLORS['text_primary']))
        close_btn = Button(text='OK', size_hint_y=None, height=40, background_color=COLORS['primary'])
        popup = Popup(title=title, content=content, size_hint=(0.8, 0.3))
        close_btn.bind(on_press=popup.dismiss)
        content.add_widget(close_btn)
        popup.open()

    def on_login(self, instance):
        email = self.email_input.text.strip()
        password = self.password_input.text

        if not email or not password:
            self.show_popup('Ошибка', 'Введите email и пароль')
            return

        def login_callback(success, data):
            if success:
                user_role = data.get('user', {}).get('role', 'user')
                if user_role == 'manager':
                    self.manager.current = 'manager_panel'
                else:
                    self.manager.current = 'main'
            else:
                self.show_popup('Ошибка входа', data)

        api_client.login(email, password, login_callback)

    def on_register(self, instance):
        content = BoxLayout(orientation='vertical', padding=10, spacing=10)

        name_input = TextInput(hint_text='Имя', multiline=False, size_hint_y=None, height=45)
        email_input = TextInput(hint_text='Email', multiline=False, size_hint_y=None, height=45)
        phone_input = TextInput(hint_text='Телефон', multiline=False, size_hint_y=None, height=45)
        pass_input = TextInput(hint_text='Пароль', password=True, multiline=False, size_hint_y=None, height=45)

        role_spinner = Spinner(
            text='Пользователь',
            values=('Пользователь', 'Менеджер'),
            size_hint_y=None,
            height=45,
            background_color=COLORS['input_bg'],
            color=COLORS['text_primary']
        )

        content.add_widget(Label(text='Регистрация', size_hint_y=None, height=40, color=COLORS['text_primary']))
        content.add_widget(name_input)
        content.add_widget(email_input)
        content.add_widget(phone_input)
        content.add_widget(pass_input)
        content.add_widget(Label(text='Регистрация как:', size_hint_y=None, height=30, color=COLORS['text_secondary']))
        content.add_widget(role_spinner)

        def do_register(btn):
            name = name_input.text.strip()
            email = email_input.text.strip()
            phone = phone_input.text.strip()
            password = pass_input.text

            if not all([name, email, phone, password]):
                self.show_popup('Ошибка', 'Заполните все поля')
                return

            role_map = {
                'Пользователь': 'user',
                'Менеджер': 'manager',
            }
            role = role_map.get(role_spinner.text, 'user')

            def reg_callback(success, data):
                popup.dismiss()
                if success:
                    self.show_popup('Успех', f'Регистрация прошла успешно!\nРоль: {role_spinner.text}', is_error=False)
                else:
                    self.show_popup('Ошибка', data)

            api_client.register(name, email, phone, password, role, reg_callback)

        reg_btn = Button(text='Зарегистрироваться', size_hint_y=None, height=45, background_color=COLORS['primary'])
        reg_btn.bind(on_press=do_register)
        content.add_widget(reg_btn)

        popup = Popup(title='Регистрация', content=content, size_hint=(0.9, 0.8))
        popup.open()