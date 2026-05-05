import arcade
import random


class ReactORdie(arcade.Window):
    """
    Hovedklassen for spillet. Den arver fra arcade.Window, hvilket giver os
    et færdigt vindue og et spil-loop (on_update og on_draw).
    """

    # Klasse-variable, der gælder for alle instanser, medmindre de overskrives.
    # Vi bruger dem til at konfigurere spillets udseende og regler.
    lights = None
    LIGHT_NUMBER = 5  # Antallet af lamper i rækken

    # Liste der holder styr på, om hver enkelt lampe skal være tændt (True) eller slukket (False).
    # Initialiseres til alle False (slukkede).
    light_states = [False] * LIGHT_NUMBER

    # Farvekonstanter fra arcade.csscolor for at gøre koden læsbar.
    light_color_on = arcade.csscolor.FIREBRICK  # Rødlig farve (klar/vent)
    light_color_go = arcade.csscolor.LAWNGREEN  # Grøn farve (kør!)
    light_color_off = arcade.csscolor.DIM_GRAY  # Grå farve (slukket)
    light_color_border = arcade.csscolor.BLACK

    # Tidsindstillinger i sekunder.
    on_time_pause = 0.75  # Hvor lang tid hver lampe er om at tænde i 'prep'-fasen.
    react_time_min = 0.5  # Minimum tid før lyset kan blive grønt (forhindrer forudsigelighed).
    react_time_max = 4  # Maksimum tid før lyset bliver grønt.

    # Dictionary der mapper reaktionstid (i millisekunder) til en rang/titel.
    # Bemærk: Nøglerne er i ms, men vores tid i spillet måles i sekunder.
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
        """
        Konstruktøren kaldes, når spillet starter.
        Her initialiseres vinduet og grundvariabler.
        """
        super().__init__(SCREEN_WIDTH, SCREEN_HEIGHT, SCREEN_TITLE, resizable)
        self.background_color = arcade.csscolor.GRAY

        # Initialiserer listen til grafiske former (lamperne).
        # Dette er vigtigt for performance, så vi ikke tegner hver cirkel individuelt hver frame.
        self.lights = arcade.shape_list.ShapeElementList()

        # Kald reset for at sætte spillets starttilstand.
        self.reset()

    def reset(self):
        """
        Nulstiller alle spil-variable til startværdier.
        Bruges både ved spilstart og når spilleren trykker space efter et resultat.
        """
        self.wait_time = 0  # Tid brugt i 'prep'-fasen (mens lamper tænder).
        self.react_time = 0  # Tid målt fra lyset bliver grønt til spilleren trykker.
        self.light_states = [False] * self.LIGHT_NUMBER  # Sluk alle lamper.
        self.state = 'start'  # Spillets tilstand: 'start', 'prep', 'test', 'result'.
        self.message = 'Spacebar does everything'

        # Beregn en tilfældig ventetid før lyset bliver grønt.
        # random.random() giver et tal mellem 0.0 og 1.0.
        self.react_wait = random.random() * self.react_time_max + self.react_time_min

    def update_lights(self):
        """
        Opdaterer listen over lamper, der skal tegnes.
        VIGTIGT: Vi nulstiller self.lights hver gang, ellers ville vi tegne lamper oven i hinanden
        for hver eneste frame, hvilket ville crash programmet.
        """
        # Opret en ny tom liste til former. Dette fikser 'memory leak' og visuelle fejl.
        self.lights = arcade.shape_list.ShapeElementList()

        h_line = self.height // 2  # Midten af skærmen lodret.
        light_radius = 50  # Radius af hver lampe i pixels.
        light_separation = 20  # Afstand mellem lamperne.

        # Beregn start-positionen (x_pos) så hele rækken af lamper bliver centreret.
        # Formlen trækker halvdelen af rækkens samlede bredde fra skærmens midte.
        x_pos = self.width // 2 - (light_separation * 5 + light_radius * 3)

        # Gennemgå listen over lampers tilstand (True/False).
        for light_on in self.light_states:
            # Bestem farven baseret på om lampen er tændt, og hvilken tilstand spillet er i.
            if light_on and self.state == 'prep':
                light_color = self.light_color_on  # Rød under opstart
            elif light_on and self.state == 'test':
                light_color = self.light_color_go  # Grøn når man skal reagere
            else:
                light_color = self.light_color_off  # Grå hvis slukket

            # Tilføj en udfyldt ellipse (cirkel) til listen af former, der skal tegnes.
            self.lights.append(arcade.shape_list.create_ellipse_filled(
                x_pos,  # X-position
                h_line,  # Y-position
                light_radius * 2,  # Bredde (diameter)
                light_radius * 2,  # Højde (diameter)
                light_color  # Farve
            ))

            # Flyt x_pos til højre til næste lampe.
            # Vi lægger diameteren (radius * 2) og separationen til.
            x_pos += light_radius * 2 + light_separation

    def draw_clock(self):
        """
        Tegner reaktionstiden stort i toppen af skærmen.
        """
        size = 170
        arcade.draw_text(
            text=round(self.react_time, 3),  # Vis tiden med 3 decimaler.
            font_size=size,
            x=self.width // 2,  # Centreret horisontalt
            y=self.height - 20 - size,  # Lidt under toppen
            anchor_x='center',  # Tekstens ankerpunkt er midten
        )

    def draw_message(self):
        """
        Tegner instruktions- eller resultatbeskeden i bunden af skærmen.
        """
        size = 40
        arcade.draw_text(
            text=self.message,
            font_size=size,
            x=self.width // 2,
            y=20 + size,
            anchor_x='center',
        )

    def update_light_states(self):
        """
        Logikken der tænder lamperne én efter én i 'prep'-fasen.
        """
        for light_index in range(len(self.light_states)):
            # Tjek om den tid, der er gået (wait_time), er større end
            # tiden det tager for den specifikke lampe at skulle tænde.
            # Lampe 0 tænder efter 0.75s, lampe 1 efter 1.5s osv.
            if self.wait_time >= self.on_time_pause * (light_index + 1):
                self.light_states[light_index] = True

    def on_update(self, delta_time):
        """
        Kaldes automatisk af arcade ca. 60 gange i sekundet.
        delta_time er tiden i sekunder siden sidste frame (ca. 0.016).
        Her opdateres spillogik og tid.
        """
        if self.state == 'prep':
            # Tæl tiden op mens vi venter på at alle lamper er tændt.
            self.wait_time += delta_time
            self.update_light_states()
            self.update_lights()

            # Hvis alle lamper har været tændt i et stykke tid, skift til 'go' (klar til grøn).
            # Vi tillader lidt ekstra tid (react_time_max) som sikkerhedsmargin.
            if self.wait_time > self.LIGHT_NUMBER * self.on_time_pause + self.react_time_max:
                self.state = 'go'

        if self.state == 'go':
            # Dette er en mellemtillstand, der kun varer én frame.
            # Den sikrer at lyset skifter til grønt præcis når ventetiden er ovre.
            self.state = 'test'
            self.update_lights()  # Opdater farverne til grøn straks.

        if self.state == 'test':
            # Når lyset er grønt, tæller vi reaktionstiden op.
            self.react_time += delta_time
            self.message = 'GO!'

    def on_draw(self):
        """
        Kaldes automatisk af arcade når skærmen skal tegnes.
        Her må vi IKKE ændre spillogik, kun tegne.
        """
        self.clear()  # Ryd skærmen med baggrundsfarven.
        self.lights.draw()  # Tegn alle lamperne på én gang (effektivt).

        # Vi viser kun beskeden (f.eks. "Get ready") hvis vi IKKE er i test-fasen,
        # fordi teksten "GO!" ellers ville blive overskrevet eller forstyrre.
        if not self.state == 'test':
            self.draw_clock()
            self.draw_message()

    def get_result(self):
        """
        Beregner spillerens rang baseret på reaktionstiden.
        """
        # Hent alle grænseværdierne (nøglerne) fra ordbogen og lav dem til en liste.
        tiers = list(self.ranks.keys())

        # Gennemgå tierne. Da en dictionary ikke er sorteret, bør man normalt sortere listen,
        # men her fungerer det, fordi vi returnerer ved første match.
        # Bemærk logikken: Vi sammenligner sekunder (react_time) med millisekunder (tier/1000).
        for tier in tiers:
            if self.react_time <= tier / 1000:
                return self.ranks[tier]

        # Hvis tiden er langsommere end den dårligste rang.
        return 'Dead'

    def on_key_press(self, key, modifiers):
        """
        Håndterer tastetryk. Her bruger vi 'match-case' (nyere Python syntaks)
        til at styre spillets tilstandsmaskine baseret på Spacebar.
        """
        if key == arcade.key.SPACE:
            match self.state:
                case 'start':
                    # Skift fra startskærm til forberedelse.
                    self.state = 'prep'
                    self.message = 'Get ready. Go on green.'

                case 'prep':
                    # Hvis spilleren trykker før lyset er grønt.
                    self.state = 'result'
                    self.message = 'False start'
                    # Bemærk: react_time er stadig 0 her, hvilket er korrekt for false start logik,
                    # men vi kunne også sætte den eksplicit til 0 for klarhed.

                case 'test':
                    # Spilleren reagerede korrekt mens lyset var grønt.
                    self.state = 'result'
                    self.message = self.get_result()

                case 'result':
                    # Spillet slut, tryk for at starte forfra.
                    self.state = 'start'
                    self.reset()


if __name__ == '__main__':
    # Start spillet med vinduesstørrelse 800x600.
    game = ReactORdie(800, 600, SCREEN_TITLE='reactORdie')
    arcade.run()  # Starter spil-loopet.