from kivy.app import App
from kivy.uix.screenmanager import ScreenManager
from kivy.core.window import Window
from kivy.config import Config

Config.set('kivy', 'keyboard_mode', 'systemandmulti')

Window.clearcolor = (0.05, 0.05, 0.08, 1)
Window.size = (375, 700)

from screens.auth_screen import AuthScreen
from screens.main_screen import MainScreen
from screens.map_screen import MapScreen
from screens.charging_screen import ChargingScreen
from screens.profile_screen import ProfileScreen
from screens.balance_screen import BalanceScreen
from screens.support_screen import SupportScreen
from screens.admin_panel import AdminPanel
from screens.manager_panel import ManagerPanel
from components.api_client import api_client


class EVChargingApp(App):
    def build(self):
        self.sm = ScreenManager()

        self.sm.add_widget(AuthScreen(name='auth'))
        self.sm.add_widget(MainScreen(name='main'))
        self.sm.add_widget(MapScreen(name='map'))
        self.sm.add_widget(ChargingScreen(name='charging'))
        self.sm.add_widget(ProfileScreen(name='profile'))
        self.sm.add_widget(BalanceScreen(name='balance'))
        self.sm.add_widget(SupportScreen(name='support'))
        self.sm.add_widget(AdminPanel(name='admin_panel'))
        self.sm.add_widget(ManagerPanel(name='manager_panel'))

        return self.sm

    def on_start(self):
        if api_client.is_authenticated():
            role = api_client.get_user_role()
            if role == 'admin':
                self.sm.current = 'admin_panel'
            elif role == 'manager':
                self.sm.current = 'manager_panel'
            else:
                self.sm.current = 'main'
        else:
            self.sm.current = 'auth'


if __name__ == '__main__':
    EVChargingApp().run()
    #Тестовые аккаунты:
#Роль	Email	Пароль
#Администратор	admin@evstation.ru	admin123
#Менеджер	manager@evstation.ru	manager123
#Пользователь	(Alizod@gmail.com)	(123456)