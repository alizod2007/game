from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.gridlayout import GridLayout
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
    'success': (0.07, 0.72, 0.54, 1),
    'warning': (0.94, 0.27, 0.27, 1),
}


class ModuleCard(BoxLayout):
    def __init__(self, title, desc, on_press_callback, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        self.size_hint = (1, 1)
        self.padding = [dp(20), dp(16)]
        self.spacing = dp(4)

        with self.canvas.before:
            Color(*COLORS['card_bg'])
            self.rect = RoundedRectangle(size=self.size, pos=self.pos, radius=[dp(20)])
        self.bind(pos=self._update_rect, size=self._update_rect)

        self.add_widget(Label(
            text=title,
            font_size='15sp',
            bold=True,
            color=COLORS['text_primary'],
            size_hint_y=None,
            height=dp(22)
        ))
        self.add_widget(Label(
            text=desc,
            font_size='11sp',
            color=COLORS['text_secondary'],
            size_hint_y=None,
            height=dp(18)
        ))

        self.callback = on_press_callback

    def _update_rect(self, *args):
        self.rect.pos = self.pos
        self.rect.size = self.size

    def on_touch_down(self, touch):
        if self.collide_point(*touch.pos):
            if self.callback:
                self.callback()
            return True
        return super().on_touch_down(touch)


class MainScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.balance = 2100
        self.user_name = "Alizod"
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

        # Приветствие
        greeting = BoxLayout(orientation='vertical', size_hint_y=None, height=dp(60), padding=[dp(20), 0])
        greeting.add_widget(Label(
            text=f'Привет, {self.user_name}',
            font_size='22sp',
            bold=True,
            color=COLORS['text_primary'],
            halign='left',
            size_hint_y=None,
            height=dp(35)
        ))
        greeting.add_widget(Label(
            text='Версия: 2 - интерфейс iOS 1',
            font_size='12sp',
            color=COLORS['text_secondary'],
            halign='left',
            size_hint_y=None,
            height=dp(20)
        ))
        main_layout.add_widget(greeting)

        # Баланс
        balance_wrapper = BoxLayout(padding=[dp(20), dp(8)], size_hint_y=None, height=dp(80))
        balance_card = BoxLayout(
            size_hint_y=None,
            height=dp(64),
            padding=[dp(20), dp(12)],
            spacing=dp(10)
        )
        with balance_card.canvas.before:
            Color(*COLORS['primary'])
            RoundedRectangle(size=balance_card.size, pos=balance_card.pos, radius=[dp(20)])

        self.balance_label = Label(
            text=f'{self.balance:.2f} ₽'.replace('.', ','),
            font_size='24sp',
            bold=True,
            color=(1, 1, 1, 1),
            halign='left',
            size_hint_x=0.7
        )
        topup_btn = Button(
            text='Пополнить',
            size_hint_x=0.3,
            background_color=(1, 1, 1, 0.15),
            color=(1, 1, 1, 1),
            font_size='12sp',
            size_hint_y=None,
            height=dp(40)
        )
        topup_btn.bind(on_press=lambda x: setattr(self.manager, 'current', 'balance'))
        balance_card.add_widget(self.balance_label)
        balance_card.add_widget(topup_btn)
        balance_wrapper.add_widget(balance_card)
        main_layout.add_widget(balance_wrapper)

        # Модули (сетка 2x2)
        modules_wrapper = BoxLayout(padding=[dp(20), dp(8)], size_hint_y=None, height=dp(210))
        modules_grid = GridLayout(
            cols=2,
            spacing=dp(16),
            size_hint_y=None,
            height=dp(200)
        )

        modules = [
            ('Карта станции', 'Найти ближайшие', lambda: setattr(self.manager, 'current', 'map')),
            ('Профиль', 'Настройки', lambda: setattr(self.manager, 'current', 'profile')),
            ('Активная зарядка', 'Текущая сессия', lambda: setattr(self.manager, 'current', 'charging')),
            ('Поддержка', 'Помощь и контакты', lambda: setattr(self.manager, 'current', 'support')),
        ]

        for title, desc, callback in modules:
            modules_grid.add_widget(ModuleCard(title, desc, callback))

        modules_wrapper.add_widget(modules_grid)
        main_layout.add_widget(modules_wrapper)

        # Активная сессия
        active_wrapper = BoxLayout(padding=[dp(20), dp(8)], size_hint_y=None, height=dp(120))
        active_card = BoxLayout(
            orientation='vertical',
            size_hint_y=None,
            height=dp(110),
            padding=[dp(16), dp(12)],
            spacing=dp(6)
        )
        with active_card.canvas.before:
            Color(*COLORS['card_bg'])
            RoundedRectangle(size=active_card.size, pos=active_card.pos, radius=[dp(20)])

        active_card.add_widget(Label(
            text='Активная сессия',
            font_size='12sp',
            color=COLORS['text_secondary'],
            halign='left',
            size_hint_y=None,
            height=dp(18)
        ))
        active_card.add_widget(Label(
            text='ТРЦ Планета',
            font_size='16sp',
            bold=True,
            color=COLORS['text_primary'],
            halign='left',
            size_hint_y=None,
            height=dp(26)
        ))
        active_card.add_widget(Label(
            text='Время: 12 мин • 4.04 кВт·ч',
            font_size='12sp',
            color=COLORS['text_secondary'],
            halign='left',
            size_hint_y=None,
            height=dp(20)
        ))
        active_card.add_widget(Label(
            text='Стоимость: 20.22 ₽',
            font_size='12sp',
            color=COLORS['primary'],
            halign='left',
            size_hint_y=None,
            height=dp(20)
        ))
        active_wrapper.add_widget(active_card)
        main_layout.add_widget(active_wrapper)

        # Нижняя навигация
        nav_bar = self.create_nav_bar('main')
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