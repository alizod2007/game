from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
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
    'dark_card': (0.08, 0.08, 0.11, 1),
    'success': (0.07, 0.72, 0.54, 1),
    'warning': (0.94, 0.27, 0.27, 1),
    'input_bg': (0.10, 0.10, 0.13, 1),
}


class StationCard(BoxLayout):
    def __init__(self, station_data, **kwargs):
        super().__init__(**kwargs)
        self.station_data = station_data
        self.orientation = 'vertical'
        self.size_hint_y = None
        self.height = dp(200)
        self.padding = [dp(16), dp(12)]
        self.spacing = dp(8)

        with self.canvas.before:
            Color(*COLORS['card_bg'])
            self.rect = RoundedRectangle(size=self.size, pos=self.pos, radius=[dp(20)])
        self.bind(pos=self.update_rect, size=self.update_rect)

        # Название станции
        name_layout = BoxLayout(size_hint_y=None, height=dp(30), spacing=dp(10))
        name_layout.add_widget(Label(
            text=station_data.get('name', 'Станция'),
            font_size='16sp',
            bold=True,
            color=COLORS['text_primary'],
            halign='left',
            size_hint_x=0.7
        ))

        # Статус
        is_active = station_data.get('status') == 'active'
        status_text = 'Доступна' if is_active else 'На обслуживании'
        status_color = COLORS['success'] if is_active else COLORS['warning']
        name_layout.add_widget(Label(
            text=status_text,
            font_size='11sp',
            color=status_color,
            halign='right',
            size_hint_x=0.3
        ))
        self.add_widget(name_layout)

        # Адрес и расстояние (без дублирования)
        address_text = f"{station_data.get('address', '')} • {station_data.get('distance', 0)} км • {station_data.get('time_minutes', 0)} мин"
        self.add_widget(Label(
            text=address_text,
            font_size='12sp',
            color=COLORS['text_secondary'],
            halign='left',
            size_hint_y=None,
            height=dp(20)
        ))

        # Разъемы
        connectors = BoxLayout(size_hint_y=None, height=dp(40), spacing=dp(15))
        connectors.add_widget(Label(
            text=f"CCS: {station_data.get('ccs_available', 0)}/{station_data.get('ccs_total', 0)}",
            font_size='12sp',
            bold=True,
            color=COLORS['primary'],
            halign='left'
        ))
        connectors.add_widget(Label(
            text=f"CHAdeMO: {station_data.get('chademo_available', 0)}/{station_data.get('chademo_total', 0)}",
            font_size='12sp',
            bold=True,
            color=COLORS['primary'],
            halign='left'
        ))
        connectors.add_widget(Label(
            text=f"Type 2: {station_data.get('type2_available', 0)}/{station_data.get('type2_total', 0)}",
            font_size='12sp',
            bold=True,
            color=COLORS['primary'],
            halign='left'
        ))
        self.add_widget(connectors)

        # Цена и кнопка
        bottom = BoxLayout(size_hint_y=None, height=dp(45), spacing=dp(10))
        bottom.add_widget(Label(
            text=f"{station_data.get('price', 0)} ₽/кВт·ч",
            font_size='18sp',
            bold=True,
            color=COLORS['primary'],
            halign='left',
            size_hint_x=0.6
        ))

        if is_active:
            book_btn = Button(
                text='Забронировать',
                size_hint_x=0.4,
                background_color=COLORS['primary'],
                color=(1, 1, 1, 1),
                font_size='12sp',
                size_hint_y=None,
                height=dp(38)
            )
            book_btn.bind(on_press=self.on_book)
            bottom.add_widget(book_btn)
        else:
            bottom.add_widget(Label(
                text='Недоступна',
                size_hint_x=0.4,
                color=COLORS['warning'],
                font_size='12sp',
                halign='right'
            ))
        self.add_widget(bottom)

    def update_rect(self, *args):
        self.rect.pos = self.pos
        self.rect.size = self.size

    def on_book(self, instance):
        from main import EVChargingApp
        app = EVChargingApp.get_running_app()
        if app:
            charging_screen = app.root.get_screen('charging')
            charging_screen.start_charging_with_station(self.station_data.get('id'), self.station_data)
            app.root.current = 'charging'


class MapScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.balance = 2100
        self.all_stations = []
        self.filtered_stations = []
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

        # Баланс
        balance_wrapper = BoxLayout(padding=[dp(16), dp(8)], size_hint_y=None, height=dp(70))
        self.balance_label = Label(
            text=f'{self.balance:.2f} ₽'.replace('.', ','),
            font_size='24sp',
            bold=True,
            color=COLORS['text_primary'],
            size_hint_y=None,
            height=dp(40)
        )
        balance_wrapper.add_widget(self.balance_label)
        main_layout.add_widget(balance_wrapper)

        # Поиск
        search_wrapper = BoxLayout(padding=[dp(16), dp(8)], size_hint_y=None, height=dp(55))
        self.search_input = TextInput(
            hint_text='Поиск станции или адреса...',
            multiline=False,
            size_hint_y=None,
            height=dp(40),
            background_color=COLORS['input_bg'],
            foreground_color=COLORS['text_primary'],
            padding=[dp(16), dp(10)]
        )
        self.search_input.bind(text=self.on_search)
        search_wrapper.add_widget(self.search_input)
        main_layout.add_widget(search_wrapper)

        # Статистика
        stats_wrapper = BoxLayout(padding=[dp(16), dp(4)], size_hint_y=None, height=dp(35))
        self.stats_label = Label(
            text='Загрузка...',
            font_size='11sp',
            color=COLORS['text_secondary'],
            halign='left'
        )
        stats_wrapper.add_widget(self.stats_label)
        main_layout.add_widget(stats_wrapper)

        # Список станций
        section_header = BoxLayout(size_hint_y=None, height=dp(30), padding=[dp(16), dp(5)])
        section_header.add_widget(Label(
            text='Доступные станции',
            font_size='14sp',
            bold=True,
            color=COLORS['text_primary'],
            halign='left'
        ))
        main_layout.add_widget(section_header)

        self.scroll = ScrollView()
        self.stations_container = BoxLayout(orientation='vertical', size_hint_y=None, spacing=dp(10),
                                            padding=[dp(16), 0, dp(16), dp(16)])
        self.stations_container.bind(minimum_height=self.stations_container.setter('height'))
        self.scroll.add_widget(self.stations_container)
        main_layout.add_widget(self.scroll)

        # Нижняя навигация
        nav_bar = self.create_nav_bar('map')
        main_layout.add_widget(nav_bar)

        self.add_widget(main_layout)

        self.load_stations()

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

    def load_stations(self):
        api_client.get_nearby_stations(55.7558, 37.6176, 10, self.on_stations_loaded)

    def on_stations_loaded(self, success, data):
        if success and data.get('stations'):
            self.all_stations = data['stations']
            self.filtered_stations = self.all_stations.copy()
            self.display_stations(self.filtered_stations)
            self.update_stats()

    def on_search(self, instance, value):
        query = value.lower().strip()
        if not query:
            self.filtered_stations = self.all_stations.copy()
        else:
            self.filtered_stations = [
                s for s in self.all_stations
                if query in s.get('name', '').lower() or query in s.get('address', '').lower()
            ]
        self.display_stations(self.filtered_stations)
        self.update_stats()

    def display_stations(self, stations):
        self.stations_container.clear_widgets()
        if not stations:
            no_stations = Label(
                text='Станции не найдены',
                size_hint_y=None,
                height=dp(40),
                color=COLORS['text_secondary']
            )
            self.stations_container.add_widget(no_stations)
        else:
            for station in stations:
                self.stations_container.add_widget(StationCard(station))

    def update_stats(self):
        active_count = len([s for s in self.filtered_stations if s.get('status') == 'active'])
        total_count = len(self.filtered_stations)
        self.stats_label.text = f"Найдено станций: {total_count} (из них доступно: {active_count})"

    def on_enter(self):
        self.load_stations()