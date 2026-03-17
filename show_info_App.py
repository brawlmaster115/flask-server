from kivymd.app import MDApp
from kivymd.uix.screen import Screen
from kivy.lang import Builder
from kivymd.uix.button import MDRectangleFlatButton, MDFlatButton
from kivymd.uix.dialog import MDDialog
from kivymd.uix.label import MDLabel
from kivy.uix.boxlayout import BoxLayout
from kivymd.uix.card import MDCard
from kivy.clock import mainthread
import socket
import json
import threading

# Server IP (your computer's IP)
SERVER_IP ="severproject.duckdns.org"
SERVER_PORT = 25565

class Network:
    def __init__(self):
        self.client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server = SERVER_IP
        self.port = SERVER_PORT
        self.addr = (self.server, self.port)
        self.connected = False
        self.connect()

    def connect(self):
        try:
            self.client.connect(self.addr)
            self.connected = True
            response = self.client.recv(4096).decode()
            return json.loads(response)
        except Exception as e:
            print(f"Connection failed: {e}")
            self.connected = False
            return None

    def login(self, matricule, password="1"):
        """Send login credentials to server"""
        data = {
            "type": "login",
            "matricule": matricule,
            "password": password
        }
        return self.send(data)

    def send(self, data):
        """Send data to server and receive response"""
        try:
            self.client.send(json.dumps(data).encode())
            response = self.client.recv(4096).decode()
            return json.loads(response)
        except socket.error as e:
            print(f"Socket error: {e}")
            self.connected = False
            return {"success": False, "message": "Connection lost"}
        except Exception as e:
            print(f"Error: {e}")
            return {"success": False, "message": str(e)}

    def is_connected(self):
        return self.connected


# UI Helpers
matricule_helper = """
MDTextField:
    hint_text: "Matricule"
    helper_text: "Enter your matricule number"
    helper_text_mode: "on_focus"
    pos_hint: {'center_x': .5, 'center_y': .5}
    size_hint_x: None
    width: 300
    input_filter: "int"
"""

password_helper = """
MDTextField:
    hint_text: "Password"
    helper_text: "Password is 1 (for testing)"
    helper_text_mode: "on_focus"
    pos_hint: {'center_x': .5, 'center_y': .45}
    size_hint_x: None
    width: 300
    password: True
    text: "1"  # Auto-fill with "1" for testing
"""


class MainApp(MDApp):
    def build(self):
        self.theme_cls.theme_style = "Light"
        self.theme_cls.primary_palette = "Blue"

        # Initialize network
        self.network = Network()

        # Create login screen
        self.login_screen = Screen()
        self.create_login_screen()

        # Create main app screen (after login)
        self.main_screen = Screen()
        self.create_main_screen()

        # Check connection
        if not self.network.is_connected():
            self.show_dialog("Error", f"Cannot connect to server at {SERVER_IP}")

        return self.login_screen

    def create_login_screen(self):
        """Create the login screen"""
        layout = BoxLayout(orientation='vertical', padding=20)

        # Title
        title = MDLabel(
            text="Application Login",
            halign="center",
            font_style="H4",
            size_hint_y=0.2
        )
        layout.add_widget(title)

        # Matricule entry
        self.matricule_entry = Builder.load_string(matricule_helper)
        layout.add_widget(self.matricule_entry)

        # Password entry (auto-filled with "1")
        self.password_entry = Builder.load_string(password_helper)
        layout.add_widget(self.password_entry)

        # Login button
        login_button = MDRectangleFlatButton(
            text="Login",
            pos_hint={'center_x': .5},
            size_hint=(0.5, None),
            height=50,
            on_release=self.login)
        layout.add_widget(login_button)

        # Server info
        server_info = MDLabel(
            text=f"Server: {SERVER_IP}",
            halign="center",
            font_style="Caption",
            size_hint_y=0.1
        )
        layout.add_widget(server_info)

        self.login_screen.add_widget(layout)

    def create_main_screen(self):
        """Create the main application screen (after login)"""
        layout = BoxLayout(orientation='vertical', padding=20)

        # Welcome card
        welcome_card = MDCard(
            orientation='vertical',
            padding=20,
            size_hint=(1, 0.3),
            elevation=2
        )

        self.welcome_label = MDLabel(
            text="Welcome!",
            halign="center",
            font_style="H5"
        )
        welcome_card.add_widget(self.welcome_label)

        self.user_info_label = MDLabel(
            text="",
            halign="center",
            font_style="Body1"
        )
        welcome_card.add_widget(self.user_info_label)

        layout.add_widget(welcome_card)

        # YOUR CONTENT HERE - Add whatever you want for the main app
        # This is where users go after successful login
        content_card = MDCard(
            orientation='vertical',
            padding=20,
            size_hint=(1, 0.5),
            elevation=2
        )

        content_label = MDLabel(
            text="Main Application Content\n\nYou can add your own widgets here",
            halign="center",
            font_style="Body1"
        )
        content_card.add_widget(content_label)

        layout.add_widget(content_card)

        # Logout button
        logout_button = MDRectangleFlatButton(
            text="Logout",
            pos_hint={'center_x': .5},
            size_hint=(0.5, None),
            height=50,
            on_release=self.logout
        )
        layout.add_widget(logout_button)

        self.main_screen.add_widget(layout)

    def login(self, obj):
        """Handle login button press"""
        if not self.network.is_connected():
            self.show_dialog("Error", "Not connected to server")
            return

        matricule = self.matricule_entry.text.strip()

        if matricule == "":
            self.show_dialog("Error", "Please enter your matricule")
            return

        # Show loading dialog
        self.loading_dialog = MDDialog(
            title="Please wait",
            text="Checking database...",
            auto_dismiss=False
        )
        self.loading_dialog.open()

        # Run login in separate thread
        thread = threading.Thread(target=self.do_login, args=(matricule, "1"))
        thread.daemon = True  # Make thread daemon so it closes with app
        thread.start()

    def do_login(self, matricule, password):
        """Perform login in background thread"""
        try:
            response = self.network.login(matricule, password)
            # Schedule UI update on main thread
            self.process_login_result(response)
        except Exception as e:
            # Schedule error display on main thread
            self.process_login_result({"success": False, "message": str(e)})

    @mainthread
    def process_login_result(self, response):
        """Process login result on main thread"""
        # Dismiss loading dialog
        if hasattr(self, 'loading_dialog') and self.loading_dialog:
            self.loading_dialog.dismiss()

        if response and response.get("success"):
            self.current_user = response.get("user")

            # Update main screen with user info
            self.welcome_label.text = f"Welcome {self.current_user['name']}!"

            file_info = f"From: {self.current_user.get('file_source', 'Database')}"
            dept_info = f"Department: {self.current_user.get('department', 'N/A')}"
            email_info = f"Email: {self.current_user.get('email', 'N/A')}"

            self.user_info_label.text = f"{file_info}\n{dept_info}\n{email_info}"

            # Switch to main screen
            self.root = self.main_screen

        else:
            error_msg = response.get("message", "Login failed") if response else "Server error"
            self.show_dialog("Login Failed", error_msg)

    @mainthread
    def logout(self, obj):
        """Handle logout on main thread"""
        # Switch back to login screen
        self.root = self.login_screen
        # Clear fields
        self.matricule_entry.text = ""
        self.show_dialog("Success", "Logged out successfully")

    @mainthread
    def show_dialog(self, title, message):
        """Show a dialog box on main thread"""
        dialog = MDDialog(
            title=title,
            text=message,
            buttons=[
                MDFlatButton(text="OK", on_release=lambda x: dialog.dismiss())
            ]
        )
        dialog.open()

if __name__ == "__main__":
    MainApp().run()