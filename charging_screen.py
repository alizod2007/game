from kivy.uix.screenmanager import Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.progressbar import ProgressBar
from kivy.clock import Clock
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
    'success': (0.07, 0.72, 0.54, 1),
    'input_bg': (0.10, 0.10, 0.13, 1),
}


class ChargingScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.active_session = None
        self.current_station = None
        self.energy = 0
        self.cost = 0
        self.time_seconds = 0
        self.timer_event = None
        self.is_charging = False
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

        # Кнопка назад
        back_btn = Button(
            text='Назад',
            size_hint_y=None,
            height=dp(40),
            background_normal='',
            background_color=(0, 0, 0, 0),
            color=COLORS['primary'],
            font_size='14sp',
            halign='left',
            padding=[dp(16), 0]
        )
        back_btn.bind(on_press=self.go_back)
        main_layout.add_widget(back_btn)

        # Контент
        content = BoxLayout(orientation='vertical', padding=[dp(20), dp(12)], spacing=dp(16))

        # Карточка активной сессии
        session_card = BoxLayout(
            orientation='vertical',
            size_hint_y=None,
            height=dp(380),
            padding=[dp(18), dp(16)],
            spacing=dp(10)
        )
        with session_card.canvas.before:
            Color(*COLORS['primary'])
            RoundedRectangle(size=session_card.size, pos=session_card.pos, radius=[dp(24)])

        # Название станции
        self.station_name = Label(
            text='Выберите станцию',
            font_size='18sp',
            bold=True,
            color=(1, 1, 1, 1),
            halign='left',
            size_hint_y=None,
            height=dp(30)
        )
        session_card.add_widget(self.station_name)

        # Статус
        self.status_label = Label(
            text='НЕТ АКТИВНОЙ СЕССИИ',
            font_size='11sp',
            color=(1, 1, 1, 0.8),
            halign='left',
            size_hint_y=None,
            height=dp(20)
        )
        session_card.add_widget(self.status_label)

        # Прогресс
        self.progress = ProgressBar(max=100, value=0, size_hint_y=None, height=dp(6))
        session_card.add_widget(self.progress)

        self.progress_label = Label(
            text='Прогресс зарядки: 0%',
            font_size='11sp',
            color=(1, 1, 1, 0.7),
            size_hint_y=None,
            height=dp(20)
        )
        session_card.add_widget(self.progress_label)

        # Статистика (4 блока в ряд)
        stats_grid = BoxLayout(size_hint_y=None, height=dp(100), spacing=dp(12))

        # Стоимость
        cost_box = BoxLayout(orientation='vertical', size_hint_x=0.25)
        self.cost_value = Label(text='0 ₽', font_size='18sp', bold=True, color=(1, 1, 1, 1))
        cost_box.add_widget(self.cost_value)
        cost_box.add_widget(Label(text='Стоимость', font_size='10sp', color=(1, 1, 1, 0.7)))
        stats_grid.add_widget(cost_box)

        # Время
        time_box = BoxLayout(orientation='vertical', size_hint_x=0.25)
        self.time_value = Label(text='00:00', font_size='18sp', bold=True, color=(1, 1, 1, 1))
        time_box.add_widget(self.time_value)
        time_box.add_widget(Label(text='Время', font_size='10sp', color=(1, 1, 1, 0.7)))
        stats_grid.add_widget(time_box)

        # Добавлено
        energy_box = BoxLayout(orientation='vertical', size_hint_x=0.25)
        self.energy_value = Label(text='0 кВт·ч', font_size='18sp', bold=True, color=(1, 1, 1, 1))
        energy_box.add_widget(self.energy_value)
        energy_box.add_widget(Label(text='Добавлено', font_size='10sp', color=(1, 1, 1, 0.7)))
        stats_grid.add_widget(energy_box)

        # Мощность
        power_box = BoxLayout(orientation='vertical', size_hint_x=0.25)
        self.power_value = Label(text='0 кВт', font_size='18sp', bold=True, color=(1, 1, 1, 1))
        power_box.add_widget(self.power_value)
        power_box.add_widget(Label(text='Мощность', font_size='10sp', color=(1, 1, 1, 0.7)))
        stats_grid.add_widget(power_box)

        session_card.add_widget(stats_grid)

        # Код сессии
        self.session_code = Label(
            text='Код сессии: ----',
            font_size='14sp',
            bold=True,
            color=(1, 1, 1, 0.9),
            size_hint_y=None,
            height=dp(35)
        )
        session_card.add_widget(self.session_code)

        # Кнопки Пауза/Возобновить
        action_buttons = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(12))

        self.pause_btn = Button(
            text='Пауза',
            background_color=(1, 1, 1, 0.15),
            color=(1, 1, 1, 1),
            font_size='13sp',
            disabled=True
        )
        self.pause_btn.bind(on_press=self.pause_charging)

        self.resume_btn = Button(
            text='Возобновить',
            background_color=(1, 1, 1, 0.15),
            color=(1, 1, 1, 1),
            font_size='13sp',
            disabled=True
        )
        self.resume_btn.bind(on_press=self.resume_charging)

        action_buttons.add_widget(self.pause_btn)
        action_buttons.add_widget(self.resume_btn)
        session_card.add_widget(action_buttons)

        # Кнопка завершения
        self.stop_btn = Button(
            text='Завершить зарядку',
            size_hint_y=None,
            height=dp(48),
            background_color=COLORS['warning'],
            color=(1, 1, 1, 1),
            font_size='14sp',
            bold=True,
            disabled=True
        )
        self.stop_btn.bind(on_press=self.stop_charging)
        session_card.add_widget(self.stop_btn)

        content.add_widget(session_card)

        # Информационная карточка
        info_card = BoxLayout(
            orientation='vertical',
            size_hint_y=None,
            height=dp(65),
            padding=[dp(16), dp(10)],
            spacing=dp(4)
        )
        with info_card.canvas.before:
            Color(*COLORS['card_bg'])
            RoundedRectangle(size=info_card.size, pos=info_card.pos, radius=[dp(20)])

        info_card.add_widget(Label(
            text='Информация',
            font_size='12sp',
            bold=True,
            color=COLORS['text_primary'],
            halign='left',
            size_hint_y=None,
            height=dp(20)
        ))
        info_card.add_widget(Label(
            text='Тариф: 6 ₽/кВт·ч. Средняя мощность: 22 кВт.',
            font_size='11sp',
            color=COLORS['text_secondary'],
            halign='left',
            size_hint_y=None,
            height=dp(20)
        ))
        content.add_widget(info_card)

        main_layout.add_widget(content)

        # Нижняя навигация
        nav_bar = self.create_nav_bar('charging')
        main_layout.add_widget(nav_bar)

        self.add_widget(main_layout)

    def format_time(self, seconds):
        minutes = seconds // 60
        secs = seconds % 60
        return f'{minutes:02d}:{secs:02d}'

    def create_nav_bar(self, active):
        nav = BoxLayout(size_hint_y=None, height=dp(60), spacing=dp(10), padding=[dp(20), dp(10)])
        with nav.canvas.before:
            Color(*COLORS['card_bg'])
            RoundedRectangle(size=nav.size, pos=nav.pos, radius=[dp(0)])
        nav.bind(pos=self._update_nav_rect, size=self._update_nav_rect)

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
                background_color=(0, 0, 0, 0),
                color=COLORS['primary'] if screen == active else COLORS['text_secondary'],
                font_size='12sp'
            )
            btn.bind(on_press=lambda x, s=screen: setattr(self.manager, 'current', s))
            nav.add_widget(btn)
        return nav

    def _update_nav_rect(self, instance, value):
        instance.canvas.before.clear()
        with instance.canvas.before:
            Color(*COLORS['card_bg'])
            RoundedRectangle(size=instance.size, pos=instance.pos, radius=[dp(0)])

    def start_charging_with_station(self, station_id, station_data):
        self.current_station = station_data
        self.station_name.text = station_data.get('name', 'Станция')
        self.reset_display()

        def start_callback(success, data):
            if success:
                self.active_session = data
                self.is_charging = True
                self.status_label.text = 'ИДЕТ ЗАРЯДКА'
                self.stop_btn.disabled = False
                self.pause_btn.disabled = False
                self.session_code.text = f'Код сессии: {data.get("id", "1234")}'
                self.start_timer()
            else:
                popup = Popup(title='Ошибка', content=Label(text=data, color=COLORS['text_primary']),
                              size_hint=(0.8, 0.3))
                popup.open()

        api_client.start_session(station_id, 1, start_callback)

    def reset_display(self):
        self.energy = 0
        self.cost = 0
        self.time_seconds = 0
        self.progress.value = 0
        self.progress_label.text = 'Прогресс зарядки: 0%'
        self.cost_value.text = '0 ₽'
        self.energy_value.text = '0 кВт·ч'
        self.power_value.text = '0 кВт'
        self.time_value.text = '00:00'

    def go_back(self, instance):
        if self.is_charging:
            popup = Popup(
                title='Предупреждение',
                content=Label(text='Идет активная зарядка! Сначала завершите сессию.', color=COLORS['text_primary']),
                size_hint=(0.8, 0.3)
            )
            popup.open()
        else:
            self.manager.current = 'map'

    def start_timer(self):
        self.stop_timer()
        self.timer_event = Clock.schedule_interval(self.update_charging_data, 1.0)

    def stop_timer(self):
        if self.timer_event:
            self.timer_event.cancel()
            self.timer_event = None

    def update_charging_data(self, dt):
        if not self.is_charging:
            return

        self.time_seconds += 1
        self.time_value.text = self.format_time(self.time_seconds)

        if self.time_seconds % 10 == 0:
            self.energy += 0.05
            self.cost = self.energy * 5
            self.energy_value.text = f'{self.energy:.2f} кВт·ч'
            self.cost_value.text = f'{self.cost:.2f} ₽'
            self.power_value.text = '22 кВт'

            progress_val = min(100, (self.energy / 50) * 100)
            self.progress.value = progress_val
            self.progress_label.text = f'Прогресс зарядки: {progress_val:.0f}%'

    def pause_charging(self, instance):
        if not self.is_charging:
            return
        self.is_charging = False
        self.stop_timer()
        self.status_label.text = 'ПРИОСТАНОВЛЕНА'
        self.pause_btn.disabled = True
        self.resume_btn.disabled = False

    def resume_charging(self, instance):
        if self.is_charging:
            return
        self.is_charging = True
        self.start_timer()
        self.status_label.text = 'ИДЕТ ЗАРЯДКА'
        self.pause_btn.disabled = False
        self.resume_btn.disabled = True

    def stop_charging(self, instance):
        if not self.active_session:
            popup = Popup(title='Ошибка', content=Label(text='Нет активной сессии', color=COLORS['text_primary']),
                          size_hint=(0.8, 0.3))
            popup.open()
            return

        self.is_charging = False
        self.stop_timer()

        # Показываем итоговую сумму
        popup = Popup(
            title='Зарядка завершена',
            content=Label(text=f'Итого к оплате: {self.cost:.2f} ₽\nЗаряжено: {self.energy:.2f} кВт·ч',
                          color=COLORS['text_primary']),
            size_hint=(0.8, 0.4)
        )
        popup.open()

        # Сбрасываем состояние
        self.active_session = None
        self.status_label.text = 'НЕТ АКТИВНОЙ СЕССИИ'
        self.stop_btn.disabled = True
        self.pause_btn.disabled = True
        self.resume_btn.disabled = True
        self.session_code.text = 'Код сессии: ----'

        Clock.schedule_once(lambda dt: setattr(self.manager, 'current', 'map'), 2)

    def on_enter(self):
        if not self.active_session:
            self.reset_display()
            self.status_label.text = 'НЕТ АКТИВНОЙ СЕССИИ'
            self.stop_btn.disabled = True
            self.pause_btn.disabled = True
            self.resume_btn.disabled = True

    def on_leave(self):
        self.stop_timer()