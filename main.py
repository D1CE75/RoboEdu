import tkinter as tk
from tkinter import ttk

from home_screen import HomeScreen
from login_screen import LoginScreen
from ui import RoboEduApp
from robot_sensors import RobotSensorsFrame
from robot_navigation import RobotNavigationFrame
from robot_line_following import RobotLineFollowingFrame
from vacuum_simulator import VacuumSimulatorFrame
from robot_slam import RobotSLAMFrame

APP_BG = "#eef6ff"


class RoboEduMainApp:
    def __init__(self, root):
        self.root = root
        self.root.title("RoboEdu")
        self.root.geometry("1440x800")
        self.root.minsize(1280, 700)
        self.root.configure(bg=APP_BG)

        self.current_frame = None
        self.current_user = None

        self.show_login()

    def clear_current_frame(self):
        if self.current_frame is not None:
            self.current_frame.destroy()
            self.current_frame = None

    def show_login(self):
        self.clear_current_frame()
        self.current_user = None
        self.current_frame = LoginScreen(
            self.root,
            on_login=self.handle_login,
        )
        self.current_frame.pack(fill="both", expand=True)

    def handle_login(self, username):
        self.current_user = username
        self.show_home()

    def show_home(self):
        self.clear_current_frame()
        self.current_frame = HomeScreen(
            self.root,
            username=self.current_user,
            open_python_module=self.show_python_module,
            open_sensors_module=self.show_sensors_module,
            open_navigation_module=self.show_navigation_module,
            open_line_module=self.show_line_module,
            open_slam_module=self.show_slam_module,
            open_vacuum_module=self.show_vacuum_module,
            logout=self.show_login,
        )
        self.current_frame.pack(fill="both", expand=True)

    def show_python_module(self):
        self.clear_current_frame()
        self.current_frame = RoboEduApp(
            self.root,
            username=self.current_user,
            on_back=self.show_home,
        )
        self.current_frame.pack(fill="both", expand=True)

    def show_sensors_module(self):
        self.clear_current_frame()
        self.current_frame = RobotSensorsFrame(
            self.root,
            username=self.current_user,
            on_back=self.show_home,
        )
        self.current_frame.pack(fill="both", expand=True)

    def show_navigation_module(self):
        self.clear_current_frame()
        self.current_frame = RobotNavigationFrame(
            self.root,
            username=self.current_user,
            on_back=self.show_home,
        )
        self.current_frame.pack(fill="both", expand=True)

    def show_line_module(self):
        self.clear_current_frame()
        self.current_frame = RobotLineFollowingFrame(
            self.root,
            username=self.current_user,
            on_back=self.show_home,
        )
        self.current_frame.pack(fill="both", expand=True)

    def show_slam_module(self):
        self.clear_current_frame()
        self.current_frame = RobotSLAMFrame(
            self.root,
            username=self.current_user,
            on_back=self.show_home,
        )
        self.current_frame.pack(fill="both", expand=True)

    def show_vacuum_module(self):
        self.clear_current_frame()
        self.current_frame = VacuumSimulatorFrame(
            self.root,
            username=self.current_user,
            on_back=self.show_home,
        )
        self.current_frame.pack(fill="both", expand=True)

    def show_slam_module(self):
        self.clear_current_frame()
        self.current_frame = RobotSLAMFrame(
            self.root,
            username=self.current_user,
            on_back=self.show_home,
        )
        self.current_frame.pack(fill="both", expand=True)



if __name__ == "__main__":
    root = tk.Tk()
    style = ttk.Style()

    try:
        style.theme_use("clam")
    except tk.TclError:
        pass

    app = RoboEduMainApp(root)
    root.mainloop()