import pygame

class Selector:

    def __init__(self, size: tuple[float, float], selection_list_positions: list[tuple[int, int]], screen: pygame.surface.Surface) -> None:

        self.screen = screen
        self.size = size
        self.positions = selection_list_positions
        self.current_pos_index = 0
        self.current_pos = self.positions[self.current_pos_index]

    def draw(self) -> None:

        pygame.draw.rect(self.screen, "orange", pygame.Rect(self.current_pos, self.size), 5)

    def navigate(self, next = False, previous = False) -> None:

        if next:

            if self.current_pos_index + 1 == len(self.positions):

                self.current_pos_index = 0

            else:

                self.current_pos_index += 1

            self.current_pos = self.positions[self.current_pos_index]

        if previous:

            if self.current_pos_index == 0:

                self.current_pos_index = len(self.positions) - 1

            else:

                self.current_pos_index -= 1

            self.current_pos = self.positions[self.current_pos_index]

class Options:

    def __init__(self, options: list[tuple[str, function, str, int]], start_pos: tuple[float, float], end_pos: tuple[float, float], size: tuple[float, float], screen: pygame.surface.Surface) -> None: #options is a tupple with name and function of the said option

        self.screen = screen
        self.size = size
        self.options_names = [i for (i, _, _, _) in options]
        self.options_functions = [i for (_, i, _, _) in options]
        self.options_text_alligment = [i for (_, _, i, _) in options]
        self.options_text_size = [i for (_, _, _, i) in options]
        self.options_count = len(options)
        self.start_pos = start_pos
        self.end_pos = end_pos
        self.options_positions = self.__generate_options_pos(self.options_count, self.start_pos, self.end_pos)
        self.selector = Selector(self.size, self.options_positions, self.screen)

    def __generate_options_pos(self, options_count, start_pos, end_pos)-> list[tuple[int, int]]:

        if options_count == 2:

            return [start_pos, end_pos]
        
        if options_count == 1:

            return [start_pos]

        options_count -= 1
        pose_x_difference = abs(end_pos[0] - start_pos[0])/options_count
        pose_y_difference = abs(end_pos[1] - start_pos[1])/options_count

        if(pose_x_difference == 0):

            poses_x = [start_pos[0] for _ in range(0, options_count + 1)]

        else:

            poses_x = [i for i in range(int(start_pos[0]), int(end_pos[0]), int(pose_x_difference))]

        if(pose_y_difference == 0):

            poses_y = [start_pos[1] for _ in range(0, options_count + 1)]

        else:

            poses_y = [i for i in range(int(start_pos[1]), int(end_pos[1]), int(pose_y_difference))]

        options = list(zip(poses_x, poses_y))

        return options

    def draw_options(self)-> None:

        for i in range(0, len(self.options_names)):

            pygame.draw.rect(self.screen, "red", pygame.Rect(self.options_positions[i], self.size))

            font = pygame.font.SysFont("Arial", self.options_text_size[i])
            current_option_name = font.render(self.options_names[i], False, (0, 0, 0))
            width = self.options_positions[i][0] + self.size[0]/2 - current_option_name.get_width()/2
            center_height = self.options_positions[i][1] + self.size[1]/2 - current_option_name.get_height()/2

            if self.options_text_alligment[i] == "left":

                width = self.options_positions[i][0] * 1.05

            current_text_position = (width, center_height)

            self.screen.blit(current_option_name, current_text_position)

        self.selector.draw()

    def navigate_options(self, next = False, previous = False) -> None:

        if next:

            self.selector.navigate(next=True)

        if previous:

            self.selector.navigate(previous=True)

    def execute_option(self, *args) -> str:

        selected_option = self.selector.current_pos_index
        return self.options_functions[selected_option](*args)