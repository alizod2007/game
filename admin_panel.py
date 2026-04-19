from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.uix.popup import Popup
from kivy.uix.textinput import TextInput
from kivy.uix.spinner import Spinner
from kivy.graphics import Color, RoundedRectangle
from kivy.metrics import dp
from kivy.clock import Clock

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
    'info': (0.15, 0.39, 0.92, 1),
    'input_bg': (0.15, 0.15, 0.20, 1),  # <-- ДОБАВЛЕНО
}


class AdminPanel(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.build_ui()
        self.load_data()

    def build_ui(self):
        main_layout = BoxLayout(orientation='vertical')

        # Заголовок
        header = BoxLayout(size_hint_y=None, height=dp(60), padding=[dp(20), dp(16)])
        header.add_widget(Label(
            text='Панель администратора',
            font_size='22sp',
            bold=True,
            color=COLORS['primary'],
            halign='left'
        ))

        logout_btn = Button(
            text='Выйти',
            size_hint_x=0.2,
            background_color=COLORS['warning'],
            color=(1, 1, 1, 1),
            font_size='14sp'
        )
        logout_btn.bind(on_press=self.logout)
        header.add_widget(logout_btn)
        main_layout.add_widget(header)

        # Кнопки навигации
        nav_buttons = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(5), padding=[dp(10), dp(5)])
        nav_items = [
            ('Пользователи', 'users'),
            ('Станции', 'stations'),
            ('Тарифы', 'tariffs'),
            ('Аналитика', 'analytics'),
            ('Поддержка', 'support'),
        ]

        self.nav_buttons = {}
        for text, section in nav_items:
            btn = Button(
                text=text,
                background_normal='',
                color=COLORS['primary'] if section == 'users' else COLORS['text_secondary'],
                font_size='12sp'
            )
            btn.bind(on_press=lambda x, s=section: self.switch_section(s))
            nav_buttons.add_widget(btn)
            self.nav_buttons[section] = btn

        main_layout.add_widget(nav_buttons)

        # Контент (будет меняться)
        self.content_area = BoxLayout(orientation='vertical', size_hint_y=1)
        main_layout.add_widget(self.content_area)

        self.add_widget(main_layout)

        # Загружаем раздел по умолчанию
        self.current_section = 'users'
        self.load_users_section()

    def switch_section(self, section):
        self.current_section = section
        for s, btn in self.nav_buttons.items():
            btn.color = COLORS['primary'] if s == section else COLORS['text_secondary']

        if section == 'users':
            self.load_users_section()
        elif section == 'stations':
            self.load_stations_section()
        elif section == 'tariffs':
            self.load_tariffs_section()
        elif section == 'analytics':
            self.load_analytics_section()
        elif section == 'support':
            self.load_support_section()

    def load_users_section(self):
        self.content_area.clear_widgets()

        # Кнопка добавления пользователя
        add_btn_wrapper = BoxLayout(padding=[dp(16), dp(8)], size_hint_y=None, height=dp(61))
        add_btn = Button(
            text='+ Добавить пользователя',
            size_hint_y=None,
            height=dp(45),
            background_color=COLORS['primary'],
            color=(1, 1, 1, 1),
            font_size='14sp'
        )
        add_btn.bind(on_press=self.show_add_user_popup)
        add_btn_wrapper.add_widget(add_btn)
        self.content_area.add_widget(add_btn_wrapper)

        # Список пользователей
        scroll = ScrollView()
        self.users_container = BoxLayout(orientation='vertical', size_hint_y=None, spacing=dp(8),
                                         padding=[dp(16), dp(8)])
        self.users_container.bind(minimum_height=self.users_container.setter('height'))
        scroll.add_widget(self.users_container)
        self.content_area.add_widget(scroll)

        # Загружаем пользователей
        def callback(success, data):
            if success and data.get('users'):
                self.users_container.clear_widgets()
                for user in data['users']:
                    self.add_user_card(user)

        api_client.get_all_users(callback)

    def add_user_card(self, user):
        card = BoxLayout(
            size_hint_y=None,
            height=dp(100),
            padding=[dp(16), dp(12)],
            spacing=dp(10)
        )
        with card.canvas.before:
            Color(*COLORS['card_bg'])
            RoundedRectangle(size=card.size, pos=card.pos, radius=[dp(16)])

        info = BoxLayout(orientation='vertical', size_hint_x=0.7, spacing=dp(4))
        info.add_widget(
            Label(text=user.get('name', ''), font_size='16sp', bold=True, color=COLORS['text_primary'], halign='left'))
        info.add_widget(
            Label(text=user.get('email', ''), font_size='12sp', color=COLORS['text_secondary'], halign='left'))
        info.add_widget(
            Label(text=f"Роль: {user.get('role', 'user')}", font_size='12sp', color=COLORS['primary'], halign='left'))

        actions = BoxLayout(orientation='vertical', size_hint_x=0.3, spacing=dp(5))

        role_spinner = Spinner(
            text=user.get('role', 'user'),
            values=('user', 'manager', 'admin'),
            size_hint_y=0.4,
            background_color=COLORS['input_bg'],
            color=COLORS['text_primary']
        )
        role_spinner.bind(text=lambda instance, value, uid=user['id']: self.change_role(uid, value))

        delete_btn = Button(
            text='Удалить',
            size_hint_y=0.4,
            background_color=COLORS['warning'],
            color=(1, 1, 1, 1),
            font_size='12sp'
        )
        delete_btn.bind(on_press=lambda x, uid=user['id']: self.delete_user(uid))

        actions.add_widget(role_spinner)
        actions.add_widget(delete_btn)

        card.add_widget(info)
        card.add_widget(actions)
        self.users_container.add_widget(card)
        self.users_container.height += dp(108)

    def change_role(self, user_id, new_role):
        def callback(success, data):
            if success:
                self.load_users_section()

        api_client.update_user_role(user_id, new_role, callback)

    def delete_user(self, user_id):
        def callback(success, data):
            if success:
                self.load_users_section()

        api_client.delete_user(user_id, callback)

    def show_add_user_popup(self, instance):
        content = BoxLayout(orientation='vertical', padding=10, spacing=10)

        name_input = TextInput(hint_text='Имя', multiline=False, size_hint_y=None, height=45)
        email_input = TextInput(hint_text='Email', multiline=False, size_hint_y=None, height=45)
        phone_input = TextInput(hint_text='Телефон', multiline=False, size_hint_y=None, height=45)
        pass_input = TextInput(hint_text='Пароль', password=True, multiline=False, size_hint_y=None, height=45)
        role_spinner = Spinner(text='user', values=('user', 'manager', 'admin'), size_hint_y=None, height=45)

        content.add_widget(name_input)
        content.add_widget(email_input)
        content.add_widget(phone_input)
        content.add_widget(pass_input)
        content.add_widget(role_spinner)

        def do_add(btn):
            name = name_input.text.strip()
            email = email_input.text.strip()
            phone = phone_input.text.strip()
            password = pass_input.text
            role = role_spinner.text

            if not all([name, email, phone, password]):
                return

            def add_callback(success, data):
                popup.dismiss()
                if success:
                    self.load_users_section()

            api_client.register(name, email, phone, password, role, add_callback)

        add_btn = Button(text='Создать', size_hint_y=None, height=45, background_color=COLORS['primary'])
        add_btn.bind(on_press=do_add)
        content.add_widget(add_btn)

        popup = Popup(title='Добавление пользователя', content=content, size_hint=(0.9, 0.7))
        popup.open()

    def load_stations_section(self):
        self.content_area.clear_widgets()

        # Кнопка добавления станции
        add_btn_wrapper = BoxLayout(padding=[dp(16), dp(8)], size_hint_y=None, height=dp(61))
        add_btn = Button(
            text='+ Добавить станцию',
            size_hint_y=None,
            height=dp(45),
            background_color=COLORS['primary'],
            color=(1, 1, 1, 1),
            font_size='14sp'
        )
        add_btn.bind(on_press=self.show_add_station_popup)
        add_btn_wrapper.add_widget(add_btn)
        self.content_area.add_widget(add_btn_wrapper)

        scroll = ScrollView()
        self.stations_container = BoxLayout(orientation='vertical', size_hint_y=None, spacing=dp(8),
                                            padding=[dp(16), dp(8)])
        self.stations_container.bind(minimum_height=self.stations_container.setter('height'))
        scroll.add_widget(self.stations_container)
        self.content_area.add_widget(scroll)

        # Загружаем станции
        def callback(success, data):
            if success and data.get('stations'):
                self.stations_container.clear_widgets()
                for station in data['stations']:
                    self.add_station_card(station)

        api_client.get_nearby_stations(0, 0, 10, callback)

    def add_station_card(self, station):
        card = BoxLayout(
            size_hint_y=None,
            height=dp(80),
            padding=[dp(16), dp(12)],
            spacing=dp(10)
        )
        with card.canvas.before:
            Color(*COLORS['card_bg'])
            RoundedRectangle(size=card.size, pos=card.pos, radius=[dp(16)])

        info = BoxLayout(orientation='vertical', size_hint_x=0.6, spacing=dp(4))
        info.add_widget(Label(text=station.get('name', ''), font_size='16sp', bold=True, color=COLORS['text_primary'],
                              halign='left'))
        info.add_widget(
            Label(text=station.get('address', ''), font_size='12sp', color=COLORS['text_secondary'], halign='left'))

        status_layout = BoxLayout(size_hint_x=0.4, spacing=dp(10))
        status_spinner = Spinner(
            text=station.get('status_display', 'Активна'),
            values=('Активна', 'На обслуживании'),
            size_hint_x=0.8,
            background_color=COLORS['input_bg'],
            color=COLORS['text_primary']
        )
        status_map = {'Активна': 'active', 'На обслуживании': 'maintenance'}
        status_spinner.bind(text=lambda instance, value, sid=station['id']: self.change_station_status(sid,
                                                                                                       status_map.get(
                                                                                                           value,
                                                                                                           'active')))

        status_layout.add_widget(status_spinner)

        card.add_widget(info)
        card.add_widget(status_layout)
        self.stations_container.add_widget(card)
        self.stations_container.height += dp(88)

    def change_station_status(self, station_id, status):
        def callback(success, data):
            if success:
                self.load_stations_section()

        api_client.update_station_status(station_id, status, callback)

    def show_add_station_popup(self, instance):
        content = BoxLayout(orientation='vertical', padding=10, spacing=10)

        name_input = TextInput(hint_text='Название станции', multiline=False, size_hint_y=None, height=45)
        address_input = TextInput(hint_text='Адрес', multiline=False, size_hint_y=None, height=45)
        price_input = TextInput(hint_text='Цена за кВт·ч', multiline=False, size_hint_y=None, height=45,
                                input_filter='float')

        content.add_widget(name_input)
        content.add_widget(address_input)
        content.add_widget(price_input)

        def do_add(btn):
            name = name_input.text.strip()
            address = address_input.text.strip()
            try:
                price = float(price_input.text) if price_input.text else 5.8
            except:
                price = 5.8

            if not name or not address:
                return

            station_data = (name, address, 0, 0, 'active', price, 4, 4, 2, 2, 2, 2, 0, 0)

            def add_callback(success, data):
                popup.dismiss()
                if success:
                    self.load_stations_section()

            api_client.add_station(station_data, add_callback)

        add_btn = Button(text='Создать', size_hint_y=None, height=45, background_color=COLORS['primary'])
        add_btn.bind(on_press=do_add)
        content.add_widget(add_btn)

        popup = Popup(title='Добавление станции', content=content, size_hint=(0.9, 0.6))
        popup.open()

    def load_tariffs_section(self):
        self.content_area.clear_widgets()

        scroll = ScrollView()
        self.tariffs_container = BoxLayout(orientation='vertical', size_hint_y=None, spacing=dp(8),
                                           padding=[dp(16), dp(8)])
        self.tariffs_container.bind(minimum_height=self.tariffs_container.setter('height'))
        scroll.add_widget(self.tariffs_container)
        self.content_area.add_widget(scroll)

        def callback(success, data):
            if success and data.get('tariffs'):
                self.tariffs_container.clear_widgets()
                for tariff in data['tariffs']:
                    self.add_tariff_card(tariff)

        api_client.get_tariffs(callback)

    def add_tariff_card(self, tariff):
        card = BoxLayout(
            size_hint_y=None,
            height=dp(80),
            padding=[dp(16), dp(12)],
            spacing=dp(10)
        )
        with card.canvas.before:
            Color(*COLORS['card_bg'])
            RoundedRectangle(size=card.size, pos=card.pos, radius=[dp(16)])

        info = BoxLayout(orientation='vertical', size_hint_x=0.6, spacing=dp(4))
        info.add_widget(Label(text=tariff.get('name', ''), font_size='16sp', bold=True, color=COLORS['text_primary'],
                              halign='left'))
        info.add_widget(Label(text=f"{tariff.get('time_start', '')} - {tariff.get('time_end', '')}", font_size='12sp',
                              color=COLORS['text_secondary'], halign='left'))

        price_layout = BoxLayout(size_hint_x=0.4, spacing=dp(10))
        price_input = TextInput(
            text=str(tariff.get('price', 0)),
            multiline=False,
            size_hint_x=0.6,
            height=dp(40),
            input_filter='float'
        )
        update_btn = Button(
            text='Сохранить',
            size_hint_x=0.4,
            background_color=COLORS['primary'],
            color=(1, 1, 1, 1),
            font_size='12sp'
        )
        update_btn.bind(on_press=lambda x, tid=tariff['id'], inp=price_input: self.update_tariff(tid, float(
            inp.text) if inp.text else 0))
        price_layout.add_widget(price_input)
        price_layout.add_widget(update_btn)

        card.add_widget(info)
        card.add_widget(price_layout)
        self.tariffs_container.add_widget(card)
        self.tariffs_container.height += dp(88)

    def update_tariff(self, tariff_id, price):
        def callback(success, data):
            if success:
                self.load_tariffs_section()

        api_client.update_tariff(tariff_id, price, callback)

    def load_analytics_section(self):
        self.content_area.clear_widgets()

        def callback(success, data):
            self.content_area.clear_widgets()

            if success:
                cards = [
                    ('💰 Общая выручка', f"{data.get('total_revenue', 0):.2f} ₽", COLORS['success']),
                    ('⚡ Всего сессий', str(data.get('total_sessions', 0)), COLORS['primary']),
                    ('👥 Всего пользователей', str(data.get('total_users', 0)), COLORS['info']),
                    ('🏪 Активных станций', str(data.get('active_stations', 0)), COLORS['success']),
                ]

                grid = GridLayout(cols=2, spacing=dp(16), padding=[dp(16), dp(16)], size_hint_y=None)
                grid.bind(minimum_height=grid.setter('height'))

                for title, value, color in cards:
                    card = BoxLayout(orientation='vertical', size_hint_y=None, height=dp(100), padding=[dp(16), dp(12)])
                    with card.canvas.before:
                        Color(*COLORS['card_bg'])
                        RoundedRectangle(size=card.size, pos=card.pos, radius=[dp(16)])

                    card.add_widget(
                        Label(text=title, font_size='14sp', color=COLORS['text_secondary'], halign='center'))
                    card.add_widget(Label(text=value, font_size='24sp', bold=True, color=color, halign='center'))
                    grid.add_widget(card)

                self.content_area.add_widget(grid)

        api_client.get_analytics(callback)

    def load_support_section(self):
        self.content_area.clear_widgets()

        scroll = ScrollView()
        self.messages_container = BoxLayout(orientation='vertical', size_hint_y=None, spacing=dp(8),
                                            padding=[dp(16), dp(8)])
        self.messages_container.bind(minimum_height=self.messages_container.setter('height'))
        scroll.add_widget(self.messages_container)
        self.content_area.add_widget(scroll)

        def callback(success, data):
            if success and data.get('messages'):
                self.messages_container.clear_widgets()
                for msg in data['messages']:
                    self.add_message_card(msg)

        api_client.get_support_messages(callback)

    def add_message_card(self, msg):
        card = BoxLayout(
            orientation='vertical',
            size_hint_y=None,
            height=dp(130),
            padding=[dp(16), dp(12)],
            spacing=dp(8)
        )
        with card.canvas.before:
            Color(*COLORS['card_bg'])
            RoundedRectangle(size=card.size, pos=card.pos, radius=[dp(16)])

        header = BoxLayout(size_hint_y=None, height=dp(25))
        header.add_widget(Label(text=f"От: {msg.get('user_name', 'Пользователь')}", font_size='12sp', bold=True,
                                color=COLORS['primary'], halign='left'))
        header.add_widget(Label(text=msg.get('created_at', '')[:16], font_size='11sp', color=COLORS['text_secondary'],
                                halign='right'))
        card.add_widget(header)

        card.add_widget(
            Label(text=msg.get('message', ''), font_size='13sp', color=COLORS['text_primary'], halign='left',
                  size_hint_y=None, height=dp(40)))

        if msg.get('reply'):
            card.add_widget(
                Label(text=f"Ответ: {msg['reply']}", font_size='12sp', color=COLORS['success'], halign='left',
                      size_hint_y=None, height=dp(30)))
        else:
            reply_layout = BoxLayout(size_hint_y=None, height=dp(40), spacing=dp(10))
            reply_input = TextInput(hint_text='Написать ответ...', multiline=False, size_hint_x=0.7)
            send_btn = Button(text='Ответить', size_hint_x=0.3, background_color=COLORS['primary'], color=(1, 1, 1, 1))
            send_btn.bind(on_press=lambda x, mid=msg['id'], inp=reply_input: self.send_reply(mid, inp.text))
            reply_layout.add_widget(reply_input)
            reply_layout.add_widget(send_btn)
            card.add_widget(reply_layout)

        self.messages_container.add_widget(card)
        self.messages_container.height += dp(140)

    def send_reply(self, message_id, reply):
        if not reply.strip():
            return

        def callback(success, data):
            if success:
                self.load_support_section()

        api_client.reply_to_support(message_id, reply, callback)

    def load_data(self):
        self.load_users_section()

    def logout(self, instance):
        api_client.logout()
        self.manager.current = 'auth'