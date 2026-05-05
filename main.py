import arcade, random

class ReactORdie(arcade.Window):

    lights = None
    LIGHT_NUMBER = 5
    light_states = [False] * LIGHT_NUMBER

    light_color_on = arcade.csscolor.FIREBRICK
    light_color_go = arcade.csscolor.LAWNGREEN
    light_color_off = arcade.csscolor.DIM_GRAY
    light_color_border = arcade.csscolor.BLACK

    on_time_pause = 0.75
    react_time_min = 0.5
    react_time_max = 4

    ranks = {
        100: 'Superhuman (cheater)',
        150: 'World class',
        200: 'Elite',
        250: 'Good',
        275: 'Average',
        325: 'Slow',
        400: 'Are you awake?'
    }

    def __init__(self, SCREEN_WIDTH, SCREEN_HEIGHT, SCREEN_TITLE, resizable=False):
        super().__init__(SCREEN_WIDTH, SCREEN_HEIGHT, SCREEN_TITLE)
        self.background_color = arcade.csscolor.GRAY
        self.lights = arcade.shape_list.ShapeElementList()
        self.reset()

    def reset(self):
        self.wait_time = 0
        self.react_time = 0
        self.light_states = [False] * self.LIGHT_NUMBER
        self.state = 'start'
        self.message = 'Spacebar does everything'
        self.react_wait = random.random() * self.react_time_max + self.react_time_min

    def update_lights(self):
        self.lights = arcade.shape_list.ShapeElementList()
        h_line = self.height // 2
        light_radius = 50
        light_separation = 20
        x_pos = self.width // 2 - (light_separation * 5 + light_radius * 3)
        for light_on in self.light_states:
            if light_on and self.state == 'prep':
                light_color = self.light_color_on
            elif light_on and self.state == 'test':
                light_color = self.light_color_go
            else:
                light_color = self.light_color_off

            self.lights.append(arcade.shape_list.create_ellipse_filled(
                x_pos,
                h_line,
                light_radius * 2,
                light_radius * 2,
                light_color
            ))
            # Beregn position for næste lampe
            x_pos += light_radius * 2 + light_separation

    def draw_clock(self):
        size = 170
        arcade.draw_text(
            text=round(self.react_time, 3),
            font_size=size,
            x=self.width // 2,
            y=self.height - 20 - size,
            anchor_x='center',
        )

    def draw_message(self):
        size = 40
        arcade.draw_text(
            text=self.message,
            font_size=size,
            x=self.width // 2,
            y=20 + size,
            anchor_x='center',
        )

    def update_light_states(self):
        for light_index in range(len(self.light_states)):
            if self.wait_time >= self.on_time_pause * (light_index + 1):
                self.light_states[light_index] = True

    def on_update(self, delta_time):
        if self.state == 'prep':
            self.wait_time += delta_time
            self.update_light_states()
            self.update_lights()
            if self.wait_time > self.LIGHT_NUMBER * self.on_time_pause + self.react_time_max:
                self.state = 'go'

        if self.state == 'go':
            self.state = 'test'
            self.update_lights()

        if self.state == 'test':
            self.react_time += delta_time
            self.message = 'GO!'

    def on_draw(self):
        self.clear()
        self.lights.draw()
        self.draw_clock()
        if not self.state == 'test':
            self.draw_message()

    def get_result(self):
        tiers = list(self.ranks.keys())
        for tier in tiers:
            if self.react_time <= tier/1000:
                return self.ranks[tier]
        return 'Dead'

    def on_key_press(self, key, modifiers):
        if key == arcade.key.SPACE:
            match self.state:
                case 'start':
                    self.state = 'prep'
                    self.message = 'Get ready. Go on green.'
                case 'prep':
                    self.state = 'result'
                    self.message = 'False start'
                case 'test':
                    self.state = 'result'
                    self.message = self.get_result()
                case 'result':
                    self.state = 'start'
                    self.reset()

if __name__ == '__main__':
    game = ReactORdie(800, 600, SCREEN_TITLE='reactORdie')
    arcade.run()