import sys
import re
import math
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLineEdit, QPushButton, QLabel, QGridLayout, QMessageBox
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont

class QuadraticSolver(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Решение квадратных уравнений")
        self.setMinimumSize(500, 450)

        # Центральный виджет и основной layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(10)

        # Поле ввода уравнения
        self.equation_input = QLineEdit()
        self.equation_input.setPlaceholderText("Введите уравнение, например: 2x²+3x-5=0")
        self.equation_input.setFont(QFont("Arial", 12))
        self.equation_input.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(self.equation_input)

        # Виртуальная клавиатура
        keyboard_widget = QWidget()
        keyboard_layout = QGridLayout(keyboard_widget)
        keyboard_layout.setSpacing(5)

        # Кнопки: цифры 0-9, +, -, =, x², C, ⌫
        buttons = [
            ('7', 0, 0), ('8', 0, 1), ('9', 0, 2), ('+', 0, 3),
            ('4', 1, 0), ('5', 1, 1), ('6', 1, 2), ('-', 1, 3),
            ('1', 2, 0), ('2', 2, 1), ('3', 2, 2), ('x²', 2, 3),
            ('0', 3, 0), ('=', 3, 1), ('C', 3, 2), ('⌫', 3, 3)
        ]

        for text, row, col in buttons:
            btn = QPushButton(text)
            btn.setFixedSize(60, 50)
            btn.setFont(QFont("Arial", 12))
            btn.clicked.connect(self._make_keyboard_handler(text))
            keyboard_layout.addWidget(btn, row, col)

        main_layout.addWidget(keyboard_widget)

        # Кнопка "Решить"
        solve_btn = QPushButton("Решить")
        solve_btn.setFont(QFont("Arial", 14, QFont.Bold))
        solve_btn.setFixedHeight(50)
        solve_btn.clicked.connect(self.solve_equation)
        main_layout.addWidget(solve_btn)

        # Область вывода результатов
        self.result_label = QLabel("Здесь появится решение")
        self.result_label.setFont(QFont("Arial", 12))
        self.result_label.setAlignment(Qt.AlignCenter)
        self.result_label.setWordWrap(True)
        # Чёрный текст на светло-сером фоне
        self.result_label.setStyleSheet("""
            QLabel {
                background-color: #f0f0f0;
                color: #000000;
                padding: 10px;
                border-radius: 5px;
            }
        """)
        main_layout.addWidget(self.result_label)

    def _make_keyboard_handler(self, char):
        """Возвращает функцию-обработчик для кнопки клавиатуры."""
        def handler():
            if char == 'C':
                self.equation_input.clear()
            elif char == '⌫':
                current = self.equation_input.text()
                self.equation_input.setText(current[:-1])
            elif char == 'x²':
                # Вставляем полную строку "x²"
                self.equation_input.insert("x²")
            else:
                self.equation_input.insert(char)
        return handler

    def parse_equation(self, eq_str: str):
        """
        Парсит строку вида ax²+bx+c=0 и возвращает коэффициенты a, b, c.
        Поддерживает '²', '^2', пробелы, десятичные дроби.
        """
        # Удаляем пробелы и заменяем ^2 на ² для единообразия
        eq_str = eq_str.replace(' ', '').replace('^2', '²')
        if '=' not in eq_str:
            raise ValueError("Уравнение должно содержать знак '='")

        left, right = eq_str.split('=', 1)
        if right.strip() != '0':
            raise ValueError("Правая часть уравнения должна быть равна 0")

        expr = left

        # Добавляем '+' в начало, если первый символ не '+' и не '-'
        if expr and expr[0] not in '+-':
            expr = '+' + expr

        # Регулярка для поиска слагаемых с x², x и свободного члена
        term_pattern = re.compile(r'([+-])([^+-]+)')
        terms = term_pattern.findall(expr)

        a = b = c = 0.0

        for sign, term in terms:
            sign_val = -1 if sign == '-' else 1
            if 'x²' in term:
                coeff_str = term.replace('x²', '')
                coeff = 1.0 if coeff_str == '' else float(coeff_str)
                a += sign_val * coeff
            elif 'x' in term:
                coeff_str = term.replace('x', '')
                coeff = 1.0 if coeff_str == '' else float(coeff_str)
                b += sign_val * coeff
            else:
                c += sign_val * float(term)

        return a, b, c

    def solve_equation(self):
        """Решает уравнение и выводит результат."""
        eq_text = self.equation_input.text().strip()
        if not eq_text:
            QMessageBox.warning(self, "Ошибка", "Введите уравнение")
            return

        try:
            a, b, c = self.parse_equation(eq_text)
        except Exception as e:
            QMessageBox.critical(self, "Ошибка парсинга", f"Не удалось разобрать уравнение:\n{str(e)}")
            return

        # Проверка на квадратное уравнение
        if abs(a) < 1e-12:
            QMessageBox.warning(self, "Ошибка", "Коэффициент a не должен быть равен 0 (это не квадратное уравнение)")
            return

        # Вычисление дискриминанта
        D = b**2 - 4*a*c

        # Формирование строки результата
        result_lines = [
            f"Уравнение: {a:.4f}x² {'+' if b>=0 else '-'} {abs(b):.4f}x {'+' if c>=0 else '-'} {abs(c):.4f} = 0",
            f"Дискриминант D = {D:.4f}"
        ]

        if D > 0:
            x1 = (-b + math.sqrt(D)) / (2*a)
            x2 = (-b - math.sqrt(D)) / (2*a)
            result_lines.append("Два действительных корня:")
            result_lines.append(f"x₁ = {x1:.4f}")
            result_lines.append(f"x₂ = {x2:.4f}")
        elif abs(D) < 1e-12:
            x = -b / (2*a)
            result_lines.append("Один действительный корень (кратности 2):")
            result_lines.append(f"x = {x:.4f}")
        else:
            real_part = -b / (2*a)
            imag_part = math.sqrt(-D) / (2*a)
            result_lines.append("Комплексные корни:")
            result_lines.append(f"x₁ = {real_part:.4f} + {imag_part:.4f}i")
            result_lines.append(f"x₂ = {real_part:.4f} - {imag_part:.4f}i")

        self.result_label.setText("\n".join(result_lines))

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = QuadraticSolver()
    window.show()
    sys.exit(app.exec())