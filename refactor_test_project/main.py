from app.main_window import MainWindow


def main():
    window = MainWindow()
    window.load_default_project()
    window.run_demo()


if __name__ == "__main__":
    main()
