import csv
import datetime
import os

from PyQt5 import QtCore, QtWidgets
from PyQt5.QtWidgets import QMainWindow, QHBoxLayout, QMessageBox
from loguru import logger

logger.remove()


class FinanceTracker:
    def __init__(self, transactions_file="transactions.csv"):
        self.transactions_file = transactions_file
        self.balance = 0
        self.load_transactions()

    def load_transactions(self):
        logger.info("Загрузка транзакций из файла...")
        if os.path.exists(self.transactions_file):
            with open(self.transactions_file, mode='r', newline='', encoding='utf-8') as file:
                reader = csv.DictReader(file, delimiter=';')
                for row in reader:
                    try:
                        amount = float(row['Сумма'])
                    except ValueError:
                        logger.error(
                            f"Ошибка при чтении транзакции: не удается преобразовать сумму в число. Запись: {row}")
                        continue

                    if row['Тип'] == 'Доход':
                        self.balance += amount
                    elif row['Тип'] == 'Расход':
                        self.balance -= amount
        logger.info(f"Баланс загружен. Текущий баланс: {self.balance}")

    def log_transaction(self, transaction_type, amount, description):
        logger.info(f"Запись новой транзакции: Тип - {transaction_type}, Сумма - {amount}, Описание - {description}")
        timestamp = datetime.datetime.now().strftime('%Y-%m-%d')
        with open(self.transactions_file, mode='a', newline='', encoding='utf-8') as file:
            fieldnames = ['Дата', 'Тип', 'Сумма', 'Описание']
            writer = csv.DictWriter(file, fieldnames=fieldnames, delimiter=';')

            if file.tell() == 0:
                writer.writeheader()

            if transaction_type == 'Доход':
                self.balance += amount
            elif transaction_type == 'Расход':
                self.balance -= amount

            writer.writerow({
                'Дата': timestamp,
                'Тип': transaction_type,
                'Сумма': amount,
                'Описание': description
            })

        logger.info(f'Транзакция записана. Текущий баланс: {self.balance}')

    def get_monthly_transactions(self):
        current_month = datetime.datetime.now().month
        logger.info(f"Поиск транзакций за текущий месяц (месяц {current_month})...")
        monthly_transactions = []
        with open(self.transactions_file, mode='r', newline='', encoding='utf-8') as file:
            reader = csv.DictReader(file, delimiter=';')
            for row in reader:
                try:
                    transaction_date = datetime.datetime.strptime(row['Дата'], '%Y-%m-%d')
                except ValueError:
                    logger.error(f"Ошибка при чтении транзакции: неверный формат даты. Запись: {row}")
                    continue
                if transaction_date.month == current_month:
                    monthly_transactions.append(row)
        logger.info("Поиск завершен.")
        return monthly_transactions


class Window(QMainWindow):
    def __init__(self):
        super().__init__()
        self.initUI()

    def initUI(self):
        self.setObjectName("MainWindow")
        self.resize(800, 350)
        self.layout = QHBoxLayout()
        self.centralwidget = QtWidgets.QWidget(self)
        self.centralwidget.setObjectName("centralwidget")

        self.tracker = FinanceTracker()

        self.pushButton = QtWidgets.QPushButton(self.centralwidget)
        self.pushButton.setGeometry(QtCore.QRect(0, 190, 201, 81))
        self.pushButton.setObjectName("доход")
        self.pushButton.setText("Записать доход")
        self.pushButton.clicked.connect(self.dohod)
        self.layout.addWidget(self.pushButton)

        self.pushButton1 = QtWidgets.QPushButton(self.centralwidget)
        self.pushButton1.setGeometry(QtCore.QRect(200, 190, 201, 81))
        self.pushButton1.setObjectName("расход")
        self.pushButton1.setText("Записать расход")
        self.pushButton1.clicked.connect(self.rashod)
        self.layout.addWidget(self.pushButton1)

        self.pushButton2 = QtWidgets.QPushButton(self.centralwidget)
        self.pushButton2.setGeometry(QtCore.QRect(400, 190, 201, 81))
        self.pushButton2.setObjectName("транзакции")
        self.pushButton2.setText("Посмотреть транзакции за месяц")
        self.pushButton2.clicked.connect(self.tranzak)
        self.layout.addWidget(self.pushButton2)

        self.pushButton3 = QtWidgets.QPushButton(self.centralwidget)
        self.pushButton3.setGeometry(QtCore.QRect(600, 190, 201, 81))
        self.pushButton3.setObjectName("выход")
        self.pushButton3.setText("Выйти")
        self.pushButton3.clicked.connect(self.exitt)
        self.layout.addWidget(self.pushButton3)

        self.setCentralWidget(self.centralwidget)
        self.setLayout(self.layout)
        self.show()

    def dohod(self):
        self.lineEdit = QtWidgets.QLineEdit(self.centralwidget)
        self.lineEdit.setGeometry(QtCore.QRect(30, 20, 100, 151))
        self.lineEdit.setObjectName("сумма дохода")
        self.lineEdit.setPlaceholderText("Сумма")
        self.lineEdit.adjustSize()
        self.lineEdit.textChanged.connect(self.sumdoh)
        self.lineEdit.show()

        self.pushButtond = QtWidgets.QPushButton(self.centralwidget)
        self.pushButtond.setGeometry(QtCore.QRect(30, 60, 150, 81))
        self.pushButtond.setObjectName("доход подтвердить")
        self.pushButtond.setText("Подтвердить доход")
        self.pushButtond.clicked.connect(self.dohod_final)
        self.pushButtond.show()

        self.lineEdit1 = QtWidgets.QLineEdit(self.centralwidget)
        self.lineEdit1.setGeometry(QtCore.QRect(30, 40, 100, 151))
        self.lineEdit1.setObjectName("описание")
        self.lineEdit1.setPlaceholderText("Описание")
        self.lineEdit1.adjustSize()
        self.lineEdit1.textChanged.connect(self.descr)
        self.lineEdit1.show()

    def descr(self, value):
        self.descrip = value

    def sumdoh(self, value):
        self.lineval = value

    def sumras(self, value):
        self.ras = value

    def dohod_final(self):
        try:
            text = self.lineval
        except:
            text = ""
        description = self.descrip
        try:
            print(text)
            if text != "" and text.isnumeric():
                self.tracker.log_transaction('Доход', float(text), description)
            else:
                warn = QMessageBox()
                warn.setText("Вы неверно заполнили поле ввода данных")
                warn.setIcon(QMessageBox.Warning)
                warn.setStandardButtons(QMessageBox.Ok | QMessageBox.Cancel)
                a = warn.exec_()

        except ValueError:
            warn = QMessageBox()
            warn.setText("Вы неверно заполнили поле ввода данных")
            warn.setIcon(QMessageBox.Warning)
            warn.setStandardButtons(QMessageBox.Ok | QMessageBox.Cancel)
            a = warn.exec_()

    def rashod(self):
        self.lineEdit3 = QtWidgets.QLineEdit(self.centralwidget)
        self.lineEdit3.setGeometry(QtCore.QRect(200, 20, 100, 151))
        self.lineEdit3.setObjectName("сумма расхода")
        self.lineEdit3.setPlaceholderText("Сумма")
        self.lineEdit3.adjustSize()
        self.lineEdit3.textChanged.connect(self.sumras)
        self.lineEdit3.show()

        self.pushButtonr = QtWidgets.QPushButton(self.centralwidget)
        self.pushButtonr.setGeometry(QtCore.QRect(200, 60, 150, 81))
        self.pushButtonr.setObjectName("расход подтвердить")
        self.pushButtonr.setText("Подтвердить расход")
        self.pushButtonr.clicked.connect(self.rashod_final)
        self.pushButtonr.show()

        self.lineEdit4 = QtWidgets.QLineEdit(self.centralwidget)
        self.lineEdit4.setGeometry(QtCore.QRect(200, 40, 100, 151))
        self.lineEdit4.setObjectName("описание")
        self.lineEdit4.setPlaceholderText("Описание")
        self.lineEdit4.adjustSize()
        self.lineEdit4.textChanged.connect(self.descr)
        self.lineEdit4.show()

    def rashod_final(self):
        try:
            text = self.ras
        except:
            text = ""
        description = self.descrip
        try:
            print(text)
            if text != "" and text.isnumeric():
                self.tracker.log_transaction('Расход', float(text), description)
            else:
                warn = QMessageBox()
                warn.setText("Вы неверно заполнили поле ввода данных")
                warn.setIcon(QMessageBox.Warning)
                warn.setStandardButtons(QMessageBox.Ok | QMessageBox.Cancel)
                a = warn.exec_()

        except ValueError:
            warn = QMessageBox()
            warn.setText("Вы неверно заполнили поле ввода данных")
            warn.setIcon(QMessageBox.Warning)
            warn.setStandardButtons(QMessageBox.Ok | QMessageBox.Cancel)
            a = warn.exec_()
    def tranzak(self):
        monthly_transactions = self.tracker.get_monthly_transactions()
        if not monthly_transactions:
            # print("Нет транзакций за текущий месяц.")
            msg = QMessageBox()
            msg.setText("Нет транзакций за текущий месяц.")
            msg.setIcon(QMessageBox.Information)
            msg.setStandardButtons(QMessageBox.Ok)
            msg.setWindowTitle("Транзакции")
            a = msg.exec_()
        else:
            text = "Транзакции за текущий месяц:\n"
            for transaction in monthly_transactions:
                text += f"{transaction['Дата']} - {transaction['Тип']} - "f"{transaction['Сумма']} - {transaction['Описание']}\n"
            msg = QMessageBox()
            msg.setText(f"{text}")
            msg.setIcon(QMessageBox.Information)
            msg.setStandardButtons(QMessageBox.Ok)
            msg.setWindowTitle("Транзакции")
            a = msg.exec_()

    def exitt(self):
        self.deleteLater()

if __name__ == "__main__":
    import sys

    app = QtWidgets.QApplication(sys.argv)
    window = Window()
    window.show()
    sys.exit(app.exec_())
