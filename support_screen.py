from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.uix.popup import Popup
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
    'border': (0.15, 0.15, 0.20, 1),
    'input_bg': (0.10, 0.10, 0.13, 1),
    'success': (0.07, 0.72, 0.54, 1),
    'warning': (0.94, 0.27, 0.27, 1),  # <-- ДОБАВЛЕНО
}


class SupportScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.build_ui()
        self.load_messages()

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

        # Кнопка назад
        back_btn = Button(
            text='Назад',
            size_hint_y=None,
            height=dp(40),
            background_normal='',
            color=COLORS['primary'],
            font_size='14sp',
            halign='left',
            padding=[dp(16), 0]
        )
        back_btn.bind(on_press=lambda x: setattr(self.manager, 'current', 'main'))
        main_layout.add_widget(back_btn)

        # Контент
        content = BoxLayout(orientation='vertical', padding=[dp(16), dp(8)], spacing=dp(16))

        # Контактная информация
        contact_card = BoxLayout(
            orientation='vertical',
            size_hint_y=None,
            height=dp(100),
            padding=[dp(20), dp(12)],
            spacing=dp(6)
        )
        with contact_card.canvas.before:
            Color(*COLORS['card_bg'])
            RoundedRectangle(size=contact_card.size, pos=contact_card.pos, radius=[dp(20)])
        contact_card.bind(pos=self._update_rect, size=self._update_rect)

        contact_card.add_widget(Label(
            text='Горячая линия',
            font_size='14sp',
            bold=True,
            color=COLORS['text_primary'],
            halign='center',
            size_hint_y=None,
            height=dp(24)
        ))
        contact_card.add_widget(Label(
            text='8 (800) 123-45-67',
            font_size='18sp',
            bold=True,
            color=COLORS['primary'],
            halign='center',
            size_hint_y=None,
            height=dp(30)
        ))
        contact_card.add_widget(Label(
            text='Ежедневно с 9:00 до 21:00',
            font_size='11sp',
            color=COLORS['text_secondary'],
            halign='center',
            size_hint_y=None,
            height=dp(20)
        ))
        content.add_widget(contact_card)

        # Email карточка
        email_card = BoxLayout(
            orientation='vertical',
            size_hint_y=None,
            height=dp(90),
            padding=[dp(20), dp(12)],
            spacing=dp(6)
        )
        with email_card.canvas.before:
            Color(*COLORS['card_bg'])
            RoundedRectangle(size=email_card.size, pos=email_card.pos, radius=[dp(20)])
        email_card.bind(pos=self._update_rect, size=self._update_rect)

        email_card.add_widget(Label(
            text='Электронная почта',
            font_size='14sp',
            bold=True,
            color=COLORS['text_primary'],
            halign='center',
            size_hint_y=None,
            height=dp(24)
        ))
        email_card.add_widget(Label(
            text='support@evstation.ru',
            font_size='15sp',
            bold=True,
            color=COLORS['primary'],
            halign='center',
            size_hint_y=None,
            height=dp(28)
        ))
        email_card.add_widget(Label(
            text='Ответ в течение 24 часов',
            font_size='11sp',
            color=COLORS['text_secondary'],
            halign='center',
            size_hint_y=None,
            height=dp(20)
        ))
        content.add_widget(email_card)

        # Мои сообщения
        content.add_widget(Label(
            text='Мои сообщения',
            font_size='16sp',
            bold=True,
            color=COLORS['text_primary'],
            size_hint_y=None,
            height=dp(30),
            halign='left'
        ))

        # Список сообщений
        self.messages_scroll = ScrollView(size_hint_y=0.4)
        self.messages_container = BoxLayout(orientation='vertical', size_hint_y=None, spacing=dp(8))
        self.messages_container.bind(minimum_height=self.messages_container.setter('height'))
        self.messages_scroll.add_widget(self.messages_container)
        content.add_widget(self.messages_scroll)

        # Форма отправки сообщения
        message_card = BoxLayout(
            orientation='vertical',
            size_hint_y=None,
            height=dp(160),
            padding=[dp(16), dp(12)],
            spacing=dp(10)
        )
        with message_card.canvas.before:
            Color(*COLORS['card_bg'])
            RoundedRectangle(size=message_card.size, pos=message_card.pos, radius=[dp(20)])
        message_card.bind(pos=self._update_rect, size=self._update_rect)

        message_card.add_widget(Label(
            text='Написать в поддержку',
            font_size='14sp',
            bold=True,
            color=COLORS['text_primary'],
            halign='left',
            size_hint_y=None,
            height=dp(24)
        ))

        self.message_input = TextInput(
            hint_text='Опишите вашу проблему...',
            multiline=True,
            size_hint_y=None,
            height=dp(70),
            background_color=COLORS['input_bg'],
            foreground_color=COLORS['text_primary'],
            padding=[dp(12), dp(10)]
        )
        message_card.add_widget(self.message_input)

        send_btn = Button(
            text='Отправить сообщение',
            size_hint_y=None,
            height=dp(44),
            background_color=COLORS['primary'],
            color=(1, 1, 1, 1),
            font_size='14sp',
            bold=True
        )
        send_btn.bind(on_press=self.send_message)
        message_card.add_widget(send_btn)

        content.add_widget(message_card)

        main_layout.add_widget(content)

        # Нижняя навигация
        nav_bar = self.create_nav_bar('support')
        main_layout.add_widget(nav_bar)

        self.add_widget(main_layout)

    def _update_rect(self, instance, value):
        instance.canvas.before.clear()
        with instance.canvas.before:
            Color(*COLORS['card_bg'])
            RoundedRectangle(size=instance.size, pos=instance.pos, radius=[dp(20)])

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

    def load_messages(self):
        def callback(success, data):
            self.messages_container.clear_widgets()
            if success and data.get('messages'):
                for msg in data['messages']:
                    self.add_message_item(msg)
            else:
                no_msg = Label(
                    text='У вас пока нет сообщений',
                    size_hint_y=None,
                    height=dp(40),
                    color=COLORS['text_secondary']
                )
                self.messages_container.add_widget(no_msg)
                self.messages_container.height += dp(40)

        api_client.get_support_messages(callback)

    def add_message_item(self, msg):
        card = BoxLayout(
            orientation='vertical',
            size_hint_y=None,
            height=dp(100),
            padding=[dp(16), dp(10)],
            spacing=dp(6)
        )
        with card.canvas.before:
            Color(*COLORS['input_bg'])
            RoundedRectangle(size=card.size, pos=card.pos, radius=[dp(16)])

        # Дата и статус
        header = BoxLayout(size_hint_y=None, height=dp(20))
        header.add_widget(Label(
            text=msg.get('created_at', '')[:16],
            font_size='10sp',
            color=COLORS['text_secondary'],
            halign='left',
            size_hint_x=0.7
        ))
        status = msg.get('status', 'pending')
        status_text = 'Ожидает ответа' if status == 'pending' else 'Отвечено'
        status_color = COLORS['warning'] if status == 'pending' else COLORS['success']
        header.add_widget(Label(
            text=status_text,
            font_size='10sp',
            color=status_color,
            halign='right',
            size_hint_x=0.3
        ))
        card.add_widget(header)

        # Сообщение пользователя
        card.add_widget(Label(
            text=msg.get('message', ''),
            font_size='12sp',
            color=COLORS['text_primary'],
            halign='left',
            size_hint_y=None,
            height=dp(30)
        ))

        # Ответ менеджера (если есть)
        if msg.get('reply'):
            reply_label = Label(
                text=f"Ответ: {msg['reply']}",
                font_size='11sp',
                color=COLORS['success'],
                halign='left',
                size_hint_y=None,
                height=dp(25)
            )
            card.add_widget(reply_label)

        self.messages_container.add_widget(card)
        self.messages_container.height += dp(110)

    def send_message(self, instance):
        message = self.message_input.text.strip()
        if not message:
            self.show_error('Введите сообщение')
            return

        def callback(success, data):
            if success:
                self.message_input.text = ''
                self.load_messages()
                self.show_success('Сообщение отправлено! Менеджер ответит в ближайшее время.')
            else:
                self.show_error(data)

        api_client.send_support_message(message, callback)

    def show_error(self, message):
        popup = Popup(title='Ошибка', content=Label(text=message, color=COLORS['text_primary']), size_hint=(0.8, 0.3))
        popup.open()

    def show_success(self, message):
        popup = Popup(title='Успех', content=Label(text=message, color=COLORS['text_primary']), size_hint=(0.8, 0.3))
        popup.open()

    def on_enter(self):
        self.load_messages()