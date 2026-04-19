from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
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
    'input_bg': (0.10, 0.10, 0.13, 1),
}


class BalanceScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.balance = 0
        self.build_ui()

    def build_ui(self):
        main_layout = BoxLayout(orientation='vertical')

        # Заголовок с кнопкой назад
        header = BoxLayout(size_hint_y=None, height=dp(60), padding=[dp(16), dp(16)], spacing=dp(10))
        back_btn = Button(
            text='Назад',
            size_hint_x=0.2,
            background_normal='',
            color=COLORS['primary'],
            font_size='14sp',
            halign='left'
        )
        back_btn.bind(on_press=lambda x: setattr(self.manager, 'current', 'profile'))
        header.add_widget(back_btn)
        header.add_widget(Label(
            text='Пополнение баланса',
            font_size='18sp',
            bold=True,
            color=COLORS['text_primary'],
            size_hint_x=0.6,
            halign='center'
        ))
        header.add_widget(Label(text='', size_hint_x=0.2))
        main_layout.add_widget(header)

        # Контент
        content = BoxLayout(orientation='vertical', padding=[dp(20), dp(16)], spacing=dp(24))

        # Карточка текущего баланса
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

        balance_card.add_widget(Label(
            text='Текущий баланс',
            font_size='14sp',
            color=(1, 1, 1, 0.7),
            halign='center',
            size_hint_y=None,
            height=dp(24)
        ))
        self.balance_label = Label(
            text='0 ₽',
            font_size='36sp',
            bold=True,
            color=(1, 1, 1, 1),
            halign='center',
            size_hint_y=None,
            height=dp(50)
        )
        balance_card.add_widget(self.balance_label)

        content.add_widget(balance_card)

        # Выбор суммы
        content.add_widget(Label(
            text='Выберите сумму пополнения',
            font_size='14sp',
            bold=True,
            color=COLORS['text_primary'],
            size_hint_y=None,
            height=dp(30),
            halign='left'
        ))

        # Кнопки сумм
        amounts_grid = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(12))
        amounts = [500, 1000, 2000, 5000]
        for amount in amounts:
            btn = Button(
                text=f'{amount} ₽',
                background_color=COLORS['primary'],
                color=(1, 1, 1, 1),
                font_size='14sp'
            )
            btn.bind(on_press=lambda x, a=amount: self.topup(a))
            amounts_grid.add_widget(btn)
        content.add_widget(amounts_grid)

        # Другая сумма
        content.add_widget(Label(
            text='Или введите другую сумму',
            font_size='12sp',
            color=COLORS['text_secondary'],
            size_hint_y=None,
            height=dp(25),
            halign='left'
        ))

        custom_layout = BoxLayout(size_hint_y=None, height=dp(52), spacing=dp(12))
        self.custom_amount = TextInput(
            hint_text='Сумма от 100 ₽',
            multiline=False,
            input_filter='float',
            background_color=COLORS['input_bg'],
            foreground_color=COLORS['text_primary'],
            padding=[dp(16), dp(14)]
        )
        custom_btn = Button(
            text='Пополнить',
            size_hint_x=0.3,
            background_color=COLORS['primary'],
            color=(1, 1, 1, 1),
            font_size='14sp'
        )
        custom_btn.bind(on_press=self.topup_custom)
        custom_layout.add_widget(self.custom_amount)
        custom_layout.add_widget(custom_btn)
        content.add_widget(custom_layout)

        main_layout.add_widget(content)

        # Нижняя навигация (БЕЗ СИНЕГО КРУГА)
        nav_bar = self.create_nav_bar('profile')
        main_layout.add_widget(nav_bar)

        self.add_widget(main_layout)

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

    def load_balance(self):
        def callback(success, data):
            if success:
                self.balance = data.get('balance', 0)
                self.balance_label.text = f'{self.balance:.2f} ₽'.replace('.', ',')

        api_client.get_balance(callback)

    def topup(self, amount):
        self.show_payment_popup(amount)

    def topup_custom(self, instance):
        try:
            amount = float(self.custom_amount.text)
            if amount < 100:
                self.show_error('Минимальная сумма пополнения 100 ₽')
                return
            self.show_payment_popup(amount)
        except ValueError:
            self.show_error('Введите корректную сумму')

    def show_payment_popup(self, amount):
        content = BoxLayout(orientation='vertical', padding=15, spacing=12)
        content.add_widget(Label(
            text=f'Сумма к оплате: {amount:.0f} ₽',
            font_size='18sp',
            bold=True,
            color=COLORS['text_primary']
        ))

        card_btn = Button(
            text='Банковская карта',
            size_hint_y=None,
            height=48,
            background_color=COLORS['primary'],
            color=(1, 1, 1, 1),
            font_size='14sp'
        )

        popup = Popup(title='Оплата', content=content, size_hint=(0.8, 0.35))

        def on_pay(instance):
            popup.dismiss()
            api_client.topup_balance(amount, self.on_topup_complete)

        card_btn.bind(on_press=on_pay)
        content.add_widget(card_btn)
        popup.open()

    def on_topup_complete(self, success, data):
        if success:
            self.balance = data.get('balance', 0)
            self.balance_label.text = f'{self.balance:.2f} ₽'.replace('.', ',')
            self.show_success(f'Баланс пополнен успешно!')
        else:
            self.show_error(data)

    def show_error(self, message):
        popup = Popup(title='Ошибка', content=Label(text=message, color=COLORS['text_primary']), size_hint=(0.8, 0.3))
        popup.open()

    def show_success(self, message):
        popup = Popup(title='Успех', content=Label(text=message, color=COLORS['text_primary']), size_hint=(0.8, 0.3))
        popup.open()

    def on_enter(self):
        self.load_balance()