from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.uix.popup import Popup
from kivy.graphics import Color, RoundedRectangle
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
    'warning': (0.94, 0.27, 0.27, 1),
    'input_bg': (0.10, 0.10, 0.13, 1),
}


class ProfileScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.balance = 0
        self.user_data = None
        self.build_ui()

    def build_ui(self):
        main_layout = BoxLayout(orientation='vertical')

        # Заголовок
        header = BoxLayout(size_hint_y=None, height=dp(60), padding=[dp(20), dp(16)])
        header.add_widget(Label(
            text='EV Станция',
            font_size='22sp',
            bold=True,
            color=COLORS['primary'],
            halign='left'
        ))
        main_layout.add_widget(header)

        # Контент (скроллируемый)
        scroll = ScrollView()
        content = BoxLayout(orientation='vertical', size_hint_y=None, spacing=dp(16), padding=[dp(16), dp(8)])
        content.bind(minimum_height=content.setter('height'))

        # Карточка баланса
        balance_card = BoxLayout(
            orientation='vertical',
            size_hint_y=None,
            height=dp(120),
            padding=[dp(20), dp(16)],
            spacing=dp(8)
        )
        with balance_card.canvas.before:
            Color(*COLORS['primary'])
            RoundedRectangle(size=balance_card.size, pos=balance_card.pos, radius=[dp(24)])

        self.balance_label = Label(
            text='0 ₽',
            font_size='32sp',
            bold=True,
            color=(1, 1, 1, 1),
            halign='center',
            size_hint_y=None,
            height=dp(50)
        )
        balance_card.add_widget(self.balance_label)

        balance_card.add_widget(Label(
            text='Ваш баланс',
            font_size='12sp',
            color=(1, 1, 1, 0.7),
            halign='center',
            size_hint_y=None,
            height=dp(20)
        ))

        topup_btn = Button(
            text='Пополнить',
            size_hint_y=None,
            height=dp(40),
            background_color=(1, 1, 1, 0.15),
            color=(1, 1, 1, 1),
            font_size='13sp'
        )
        topup_btn.bind(on_press=lambda x: setattr(self.manager, 'current', 'balance'))
        balance_card.add_widget(topup_btn)

        content.add_widget(balance_card)

        # Карточка профиля
        profile_card = BoxLayout(
            size_hint_y=None,
            height=dp(120),
            padding=[dp(16), dp(12)],
            spacing=dp(16)
        )
        with profile_card.canvas.before:
            Color(*COLORS['card_bg'])
            RoundedRectangle(size=profile_card.size, pos=profile_card.pos, radius=[dp(20)])

        # Аватар
        self.avatar = Label(
            text='',
            font_size='20sp',
            bold=True,
            color=(1, 1, 1, 1),
            size_hint_x=None,
            width=dp(56),
            height=dp(56)
        )
        with self.avatar.canvas.before:
            Color(*COLORS['primary'])
            RoundedRectangle(size=(dp(56), dp(56)), pos=self.avatar.pos, radius=[dp(28)])
        self.avatar.bind(pos=self._update_avatar_rect, size=self._update_avatar_rect)
        profile_card.add_widget(self.avatar)

        # Инфо
        info_box = BoxLayout(orientation='vertical', size_hint_x=0.7, spacing=dp(4))
        self.name_label = Label(
            text='Загрузка...',
            font_size='16sp',
            bold=True,
            color=COLORS['text_primary'],
            halign='left',
            size_hint_y=None,
            height=dp(24)
        )
        self.role_label = Label(
            text='Водитель',
            font_size='12sp',
            color=COLORS['text_secondary'],
            halign='left',
            size_hint_y=None,
            height=dp(20)
        )
        self.email_label = Label(
            text='',
            font_size='12sp',
            color=COLORS['primary'],
            halign='left',
            size_hint_y=None,
            height=dp(20)
        )
        info_box.add_widget(self.name_label)
        info_box.add_widget(self.role_label)
        info_box.add_widget(self.email_label)
        profile_card.add_widget(info_box)

        content.add_widget(profile_card)

        # История зарядок
        content.add_widget(Label(
            text='История зарядок',
            font_size='16sp',
            bold=True,
            color=COLORS['text_primary'],
            size_hint_y=None,
            height=dp(32),
            halign='left'
        ))

        self.history_container = BoxLayout(orientation='vertical', size_hint_y=None, spacing=dp(10))
        self.history_container.bind(minimum_height=self.history_container.setter('height'))
        content.add_widget(self.history_container)

        # Промокод
        promo_card = BoxLayout(
            orientation='vertical',
            size_hint_y=None,
            height=dp(120),
            padding=[dp(16), dp(12)],
            spacing=dp(10)
        )
        with promo_card.canvas.before:
            Color(*COLORS['card_bg'])
            RoundedRectangle(size=promo_card.size, pos=promo_card.pos, radius=[dp(20)])

        promo_card.add_widget(Label(
            text='Промокод',
            font_size='14sp',
            bold=True,
            color=COLORS['text_primary'],
            halign='left',
            size_hint_y=None,
            height=dp(24)
        ))

        promo_input_row = BoxLayout(spacing=dp(10), size_hint_y=None, height=dp(50))
        self.promo_input = TextInput(
            hint_text='Введите промокод',
            multiline=False,
            background_color=COLORS['input_bg'],
            foreground_color=COLORS['text_primary'],
            padding=[dp(16), dp(12)]
        )
        activate_btn = Button(
            text='Активировать',
            size_hint_x=0.35,
            background_color=COLORS['primary'],
            color=(1, 1, 1, 1),
            font_size='13sp'
        )
        activate_btn.bind(on_press=self.apply_promocode)
        promo_input_row.add_widget(self.promo_input)
        promo_input_row.add_widget(activate_btn)
        promo_card.add_widget(promo_input_row)

        content.add_widget(promo_card)

        # Кнопка выхода
        logout_btn = Button(
            text='Выйти из аккаунта',
            size_hint_y=None,
            height=dp(52),
            background_color=COLORS['warning'],
            color=(1, 1, 1, 1),
            font_size='14sp',
            bold=True
        )
        logout_btn.bind(on_press=self.logout)
        content.add_widget(logout_btn)

        scroll.add_widget(content)
        main_layout.add_widget(scroll)

        # Нижняя навигация (БЕЗ СИНЕГО КРУГА)
        nav_bar = self.create_nav_bar('profile')
        main_layout.add_widget(nav_bar)

        self.add_widget(main_layout)

    def _update_avatar_rect(self, instance, value):
        instance.canvas.before.clear()
        with instance.canvas.before:
            Color(*COLORS['primary'])
            RoundedRectangle(size=(dp(56), dp(56)), pos=instance.pos, radius=[dp(28)])

    def create_nav_bar(self, active):
        nav = BoxLayout(size_hint_y=None, height=dp(60), spacing=dp(10), padding=[dp(20), dp(10)])
        nav_items = [
            ('Главная', 'main'),
            ('Карта', 'map'),
            ('Зарядка', 'charging'),
            ('Профиль', 'profile'),
        ]
        for text, screen in nav_items:
            btn = Button(
                text=text,
                background_normal='',
                color=COLORS['primary'] if screen == active else COLORS['text_secondary'],
                font_size='12sp'
            )
            btn.bind(on_press=lambda x, s=screen: setattr(self.manager, 'current', s))
            nav.add_widget(btn)
        return nav

    def load_profile(self):
        def callback(success, data):
            if success:
                self.user_data = data
                name = data.get('name', 'Пользователь')
                self.name_label.text = name
                self.avatar.text = name[:2].upper() if len(name) >= 2 else name[:1].upper()
                self.email_label.text = data.get('email', '')
                park_number = data.get('park_number', 1)
                self.role_label.text = f'Водитель • Электропарк №{park_number}'
                self.balance = data.get('balance', 0)
                self.balance_label.text = f'{self.balance:.2f} ₽'.replace('.', ',')

        api_client.get_user_profile(callback)

    def load_history(self):
        def callback(success, data):
            self.history_container.clear_widgets()
            if success and data.get('sessions'):
                for session in data['sessions']:
                    self.add_history_item(session)
            else:
                demo_sessions = [
                    {'station': 'ТРЦ Планета', 'date': '25.03.2026', 'energy': 24.5, 'cost': 142.10},
                    {'station': 'Северное шоссе', 'date': '23.03.2026', 'energy': 31.2, 'cost': 193.44},
                    {'station': 'Аэропорт Внуково', 'date': '20.03.2026', 'energy': 42.8, 'cost': 321.00},
                ]
                for session in demo_sessions:
                    self.add_history_item(session)

        api_client.get_session_history(callback)

    def add_history_item(self, item):
        history_item = BoxLayout(
            size_hint_y=None,
            height=dp(65),
            padding=[dp(12), dp(10)],
            spacing=dp(10)
        )
        with history_item.canvas.before:
            Color(*COLORS['card_bg'])
            RoundedRectangle(size=history_item.size, pos=history_item.pos, radius=[dp(16)])

        left_box = BoxLayout(orientation='vertical', size_hint_x=0.6, spacing=dp(4))
        left_box.add_widget(Label(
            text=item.get('station', item.get('station_name', 'Станция')),
            font_size='14sp',
            bold=True,
            color=COLORS['text_primary'],
            halign='left',
            size_hint_y=None,
            height=dp(22)
        ))
        left_box.add_widget(Label(
            text=item.get('date', ''),
            font_size='11sp',
            color=COLORS['text_secondary'],
            halign='left',
            size_hint_y=None,
            height=dp(18)
        ))
        history_item.add_widget(left_box)

        right_box = BoxLayout(orientation='vertical', size_hint_x=0.4, spacing=dp(4))
        right_box.add_widget(Label(
            text=f"{item.get('cost', 0):.2f} ₽",
            font_size='16sp',
            bold=True,
            color=COLORS['text_primary'],
            halign='right',
            size_hint_y=None,
            height=dp(22)
        ))
        right_box.add_widget(Label(
            text=f"{item.get('energy', 0):.1f} кВт·ч",
            font_size='11sp',
            color=COLORS['text_secondary'],
            halign='right',
            size_hint_y=None,
            height=dp(18)
        ))
        history_item.add_widget(right_box)

        self.history_container.add_widget(history_item)
        self.history_container.height += dp(75)

    def apply_promocode(self, instance):
        code = self.promo_input.text.strip()
        if not code:
            self.show_error('Введите промокод')
            return

        def callback(success, data):
            if success:
                bonus = data.get('bonus', 0)
                self.balance += bonus
                self.balance_label.text = f'{self.balance:.2f} ₽'.replace('.', ',')
                self.show_success(f'Промокод активирован! +{bonus} ₽')
                self.promo_input.text = ''
                self.load_history()
            else:
                self.show_error(data)

        api_client.apply_promocode(code, callback)

    def logout(self, instance):
        api_client.logout()
        self.manager.current = 'auth'

    def show_error(self, message):
        popup = Popup(title='Ошибка', content=Label(text=message, color=COLORS['text_primary']), size_hint=(0.8, 0.3))
        popup.open()

    def show_success(self, message):
        popup = Popup(title='Успех', content=Label(text=message, color=COLORS['text_primary']), size_hint=(0.8, 0.3))
        popup.open()

    def on_enter(self):
        self.load_profile()
        self.load_history()