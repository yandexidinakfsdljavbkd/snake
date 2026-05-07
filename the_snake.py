"""Игра 'Изгиб Питона' (классическая 'Змейка'), реализованная на Pygame.

Модуль содержит базовый класс GameObject и его потомков Apple и Snake,
а также основной игровой цикл в функции main().
"""
from random import choice, randint

import pygame

# Константы для размеров поля и сетки:
SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE

# Направления движения:
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

# Центральная точка экрана:
SCREEN_CENTER = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)

# Цвет фона — чёрный:
BOARD_BACKGROUND_COLOR = (0, 0, 0)

# Цвет границы ячейки:
BORDER_COLOR = (93, 216, 228)

# Цвет яблока:
APPLE_COLOR = (255, 0, 0)

# Цвет змейки:
SNAKE_COLOR = (0, 255, 0)

# Скорость движения змейки:
SPEED = 20

# Настройка игрового окна:
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)

# Заголовок окна игрового поля:
pygame.display.set_caption('Изгиб Питона')

# Настройка времени:
clock = pygame.time.Clock()


class GameObject:
    """Базовый класс для всех игровых объектов.

    Содержит общие для игровых объектов атрибуты — позицию и цвет —
    и заготовку метода отрисовки draw, который переопределяется
    в дочерних классах.
    """

    def __init__(self):
        """Инициализирует базовые атрибуты объекта.

        По умолчанию объект помещается в центр игрового поля,
        цвет объекта не задан и должен быть определён в потомке.
        """
        self.position = SCREEN_CENTER
        self.body_color = None

    def draw(self):
        """Отрисовывает объект на игровом поле.

        Это абстрактный метод-заготовка: конкретная отрисовка
        реализуется в дочерних классах.
        """
        pass


class Apple(GameObject):
    """Класс, описывающий яблоко на игровом поле.

    Яблоко — это квадрат размером в одну ячейку, который появляется
    в случайной свободной клетке поля. Когда змейка съедает яблоко,
    оно перемещается в новую случайную клетку.
    """

    def __init__(self, occupied_positions=None):
        """Инициализирует яблоко: задаёт цвет и случайную позицию.

        В качестве аргумента может быть передан список занятых клеток
        (например, тело змейки), чтобы яблоко не появилось внутри них.
        """
        super().__init__()
        self.body_color = APPLE_COLOR
        self.randomize_position(occupied_positions or [SCREEN_CENTER])

    def randomize_position(self, occupied_positions):
        """Устанавливает случайное положение яблока на игровом поле.

        Координаты выбираются так, чтобы яблоко оказалось в пределах
        поля и не совпадало ни с одной из занятых ячеек, переданных
        в occupied_positions.
        """
        while True:
            new_position = (
                randint(0, GRID_WIDTH - 1) * GRID_SIZE,
                randint(0, GRID_HEIGHT - 1) * GRID_SIZE,
            )
            if new_position not in occupied_positions:
                self.position = new_position
                break

    def draw(self):
        """Отрисовывает яблоко на игровой поверхности."""
        rect = pygame.Rect(self.position, (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, self.body_color, rect)
        pygame.draw.rect(screen, BORDER_COLOR, rect, 1)


class Snake(GameObject):
    """Класс, описывающий змейку и её поведение.

    Программно змейка — это список координат сегментов её тела.
    Класс отвечает за движение змейки, обработку смены направления,
    отрисовку и сброс состояния при столкновении с собой.
    """

    def __init__(self):
        """Инициализирует начальное состояние змейки.

        Змейка состоит из одного сегмента, расположенного в центре
        игрового поля, и движется вправо.
        """
        super().__init__()
        self.body_color = SNAKE_COLOR
        self.length = 1
        self.positions = [SCREEN_CENTER]
        self.direction = RIGHT
        self.next_direction = None
        self.last = None

    def update_direction(self):
        """Обновляет направление движения змейки.

        Если на предыдущем шаге пользователь нажал клавишу,
        новое направление сохраняется в next_direction и здесь
        применяется к текущему направлению движения.
        """
        if self.next_direction:
            self.direction = self.next_direction
            self.next_direction = None

    def move(self):
        """Обновляет позиции сегментов змейки.

        В начало списка positions добавляется новая голова,
        вычисленная по текущему направлению движения. Если длина
        змейки не выросла, последний сегмент удаляется и сохраняется
        в self.last для последующего «затирания следа».

        Также реализовано прохождение сквозь границы поля:
        выйдя за край, змейка появляется с противоположной стороны.
        """
        head_x, head_y = self.get_head_position()
        dx, dy = self.direction
        new_head = (
            (head_x + dx * GRID_SIZE) % SCREEN_WIDTH,
            (head_y + dy * GRID_SIZE) % SCREEN_HEIGHT,
        )
        self.positions.insert(0, new_head)
        if len(self.positions) > self.length:
            self.last = self.positions.pop()
        else:
            self.last = None

    def draw(self):
        """Отрисовывает змейку на экране и затирает её след."""
        # Отрисовка сегментов тела (кроме последнего удалённого)
        for position in self.positions[:-1]:
            rect = pygame.Rect(position, (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(screen, self.body_color, rect)
            pygame.draw.rect(screen, BORDER_COLOR, rect, 1)

        # Отрисовка головы змейки
        head_rect = pygame.Rect(self.positions[0], (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, self.body_color, head_rect)
        pygame.draw.rect(screen, BORDER_COLOR, head_rect, 1)

        # Затирание последнего сегмента (следа)
        if self.last:
            last_rect = pygame.Rect(self.last, (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(screen, BOARD_BACKGROUND_COLOR, last_rect)

    def get_head_position(self):
        """Возвращает позицию головы змейки — первый элемент positions."""
        return self.positions[0]

    def reset(self):
        """Сбрасывает змейку в начальное состояние.

        Используется после столкновения змейки с самой собой:
        длина становится равной 1, тело — одна голова в центре поля,
        направление движения выбирается случайно.
        """
        self.length = 1
        self.positions = [SCREEN_CENTER]
        self.direction = choice([UP, DOWN, LEFT, RIGHT])
        self.next_direction = None
        self.last = None


def handle_keys(game_object):
    """Обрабатывает нажатия клавиш и закрытие окна.

    Стрелки управляют направлением движения змейки. Запрещён
    разворот на 180 градусов: например, при движении вправо
    нельзя сразу повернуть влево.
    """
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP and game_object.direction != DOWN:
                game_object.next_direction = UP
            elif event.key == pygame.K_DOWN and game_object.direction != UP:
                game_object.next_direction = DOWN
            elif event.key == pygame.K_LEFT and game_object.direction != RIGHT:
                game_object.next_direction = LEFT
            elif event.key == pygame.K_RIGHT and game_object.direction != LEFT:
                game_object.next_direction = RIGHT


def main():
    """Основной игровой цикл.

    Создаёт игровые объекты и в бесконечном цикле обновляет их
    состояния: обрабатывает ввод, двигает змейку, проверяет
    столкновения с яблоком и с самой змейкой, отрисовывает
    объекты и обновляет экран.
    """
    # Инициализация Pygame:
    pygame.init()

    # Создание экземпляров классов:
    snake = Snake()
    apple = Apple(snake.positions)

    # Заливаем фон один раз — далее обновляем поле точечно
    screen.fill(BOARD_BACKGROUND_COLOR)

    while True:
        clock.tick(SPEED)

        handle_keys(snake)
        snake.update_direction()
        snake.move()

        # Проверка: змейка съела яблоко
        if snake.get_head_position() == apple.position:
            snake.length += 1
            apple.randomize_position(snake.positions)

        # Проверка: столкновение змейки с собой
        elif snake.get_head_position() in snake.positions[1:]:
            screen.fill(BOARD_BACKGROUND_COLOR)
            snake.reset()
            apple.randomize_position(snake.positions)

        snake.draw()
        apple.draw()
        pygame.display.update()


if __name__ == '__main__':
    main()
