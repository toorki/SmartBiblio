import database
import ui
import customtkinter

def main():
    database.create_table()
    app = ui.App()
    app.mainloop()

if __name__ == "__main__":
    main()
