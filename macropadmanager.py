try:
    from typing import Dict
except ImportError:
    pass

from adafruit_macropad import MacroPad
from traceback import print_exception
from json import load
from components.controller import Controller
from components.display import Display
from components.macro import Macros
from components.ledpixel import LEDPixel
from supervisor import runtime 


class MacroPadManager:

    def __init__(
        self,
        macropad: MacroPad,
        config_file: str
    ):
        self.macropad = macropad

        # Import config.
        with open(
            config_file,
            'rt',
            encoding='UTF-8'
        ) as file:
            # Read from file.
            data: Dict = load(file)
            self.max_layers = 0
            self.current_layer = 0

            if data:
                keys = data['keys'] if 'keys' in data else []
                self.max_layers = len(keys)

                # Load display settings.
                self.display = Display(
                    data['display'] if 'display' in data else None,
                    self.macropad
                )

                # Load LED settings.
                self.leds = LEDPixel(
                    data['leds'] if 'leds' in data else None,
                    keys,
                    self.macropad,
                    self.layer
                )

                # Setup the controller.
                self.controller = Controller(
                    self.leds
                )

                # Load macros.
                self.macros = Macros(
                    keys,
                    self.macropad,
                    self.display,
                    self.controller,
                    self.layer
                )

        # Track the initial state of the rotary encoder.
        self.rotary_previous = self.macropad.encoder


    def handle_inputs(self):
        """
            Check for any user input and execute
            any user definied macros for said inputs.
        """

        if not hasattr(self, 'macros'):
            return

        # Toggle LEDs. DO NOT localize switch, as state changes aren't tracked.
        # TODO: Move all this to LED module.
        self.macropad.encoder_switch_debounced.update()
        encoder_down = not self.macropad.encoder_switch_debounced.value

        # Dequeue all current key events.
        while True:
            event = self.macropad.keys.events.get()

            # Break out when there are no more events.
            if not event:
                break

            # Check for for a key code.
            key_number = event.key_number
            if key_number != None:

                if event.pressed and (
                    not self.controller.locked or self.controller.is_lock_key(str(key_number))
                ):
                    try:
                        self.macros.execute(str(key_number))
                    except Exception as e:
                        print_exception(e, e, e.__traceback__)

        # Track any change in the rotary encoder.
        rotary_current = self.macropad.encoder

        # Interpret positive/clockwise rotations as
        # volume up, negative/cc as volume down.
        if self.rotary_previous != rotary_current:

            counter_clockwise = (self.rotary_previous - rotary_current) > 0

            # If the encoder is pressed down and turned,
            # interpret it as a layer change.
            if encoder_down:
                self.macros.change_layer(not counter_clockwise)
            
            # Otherwise, treat it as +/- input depending on direction.
            else:
                self.macros.execute(
                    '-' if counter_clockwise else '+'
                )

        # Save current position for next cycle.
        self.rotary_previous = rotary_current



    @property
    def layer(self):
        return self.current_layer


    def change_layer(
        self,
        next: bool
    ):
        """
            Increment the current layer up or down depending on `next`.
        """
        self.current_layer = max(
            0,
            min(
                len(self.max_layers) - 1,
                self.current_layer + (1 if next else - 1)
            )
        )
        self.display.write(f'Layer {self.current_layer}')


    def update(
        self,
        time_elapsed: float
    ):
        # Don't handle or send inputs
        # to the host machine if it isn't on.
        # Note: The pad may still receive power without host being on.
        host_connected = runtime.usb_connected
        if host_connected:
            self.handle_inputs()

        if hasattr(self, 'leds'):
            self.leds.update_leds(host_connected)

        if hasattr(self, 'display'):
            self.display.update(time_elapsed)
