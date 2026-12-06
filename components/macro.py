try:
    from typing import Dict, List, Callable, Any
except ImportError:
    pass

from adafruit_macropad import MacroPad
from adafruit_hid.keycode import Keycode
from adafruit_hid.consumer_control_code import ConsumerControlCode
from adafruit_hid.mouse import Mouse
from components.auxkeycodes import AuxKeyCode
from components.display import Display
from components.controller import Controller


class Macro:

    def __init__(
        self,
        macro_key: str,
        macropad: MacroPad,
        macro: Dict[str, str],
        display: Display,
        controller: Controller
    ):
        # Localize the key name.
        key = macro['key'] if 'key' in macro else None

        if key:
            if not key or not isinstance(key, str):
                raise ValueError('Invalid key.')

            key = key.upper()

            # Localize any key modifiers and get their key codes.
            mods = [Keycode.__dict__[k] for k in macro['mods']] \
                if 'mods' in macro and isinstance(macro['mods'], list) \
                else []

            macroTypes = {
                Keycode: macropad.keyboard,

                # Adafruit defined consumer control key.
                ConsumerControlCode: macropad.consumer_control,

                # Auxiliary list of supported keys.
                AuxKeyCode: macropad.keyboard,

                # Mouse buttons?
                Mouse: macropad.mouse
            }

            # Locate the corresponding keycode to specified key name.
            for type, device in macroTypes.items():
                if hasattr(type, key):
                    self.send_keys = lambda _: device.send(
                            type.__dict__[key],
                            *mods
                        )
                    break


        # Localize state changes.
        state = macro['state'] if 'state' in macro else None

        if state:
            tasks: List[Callable] = []

            if 'animation' in state:
                """Lookup"""

            if 'brightness' in state:
                """Value or +/-"""

            if 'led' in state:
                """
                    Allows for: true, false, 'toggle'
                """
                led = state['led']

                if led == 'toggle':
                    def toggle_led():
                        controller.pixel.toggle()
                        

                    tasks.append(toggle_led)

                else:
                    try:
                        led_value = bool(led)

                        def set_led():
                            controller.pixel.on = led_value

                        tasks.append(set_led)
                    except ValueError:
                        pass


            if 'lock' in state:
                """
                    Allows for: true, false, 'toggle'
                """
                def config_lock(lock_value):
                    def set_lock():
                        controller.locked = lock_value
                    return set_lock

                def toggle_lock():
                    controller.locked = not controller.locked

                lock = state['lock']

                if isinstance(lock, str):

                    lock_value = lock.lower()
                    lock_on = config_lock(True)
                    lock_off = config_lock(False)

                    lock_handler = {
                        'lock': lock_on,
                        'on': lock_on,
                        'true': lock_on,
                        'unlock': lock_off,
                        'off': lock_off,
                        'false': lock_off,
                        'toggle': toggle_lock,
                        'switch': toggle_lock
                    }

                    if lock_value in lock_handler:
                        controller.add_lock_key(macro_key)
                        tasks.append(lock_handler[lock_value])

                else:
                    try:
                        tasks.append(config_lock(bool(lock)))

                        controller.add_lock_key(macro_key)
                    except ValueError:
                        pass


            def alter_state():
                for task in tasks:
                    task()

            self.alter_state = alter_state

        # Load any messages to show when the key is pressed.
        message = macro['message'] if 'message' in macro else None
        if message:
            self.display_message = lambda _: display.write(message)


    def execute(self):
        """
            Send key to receiving device,
            change macropad state,
            and/or display a message if available.
        """
        if hasattr(self, 'send_keys'):
            self.send_keys(None)

        if hasattr(self, 'alter_state'):
            self.alter_state()

        if hasattr(self, 'display_message'):
            self.display_message(None)


class Macros:
    """
        Loads, stores, and executes user-defined macros.
    """

    def __init__(
        self,
        data: List[Dict[str, Any]],
        macropad: MacroPad,
        display: Display,
        controller: Controller
    ):
        """
            Loads all of the user macros from the file.

            Parameters
            ----------
            config_file : str
                Name of the config file that contains all the macros.
            macropad : MacroPad
                Macro pad object used to handle user inputs and execute macros.
        """
        self.display = display
        self.current_layer = 0

        # Import macros per layer.
        self.layers: List[Dict[str, Macro]] = [];
        for macros in data:
            self.layers.append(self.process_data(
                macros,
                macropad,
                display,
                controller
            ))


    def process_data(
        self,
        data: Dict[str, Any],
        macropad: MacroPad,
        display: Display,
        controller: Controller
    ):
        result: Dict[str, Macro] = {}

        if data:
            for macro_key, macro_config in data.items():
                if 'cmd' in macro_config:
                    result[macro_key] = Macro(
                        macro_key,
                        macropad,
                        macro_config['cmd'],
                        display,
                        controller
                    )

        return result


    def execute(
        self,
        key: str
    ):
        """
            Check if a key has a defined macro for it.
            Execute the macro if it does.
        """
        if len(self.layers):
            macros = self.layers[self.current_layer]

            if key in macros:
                macros[key].execute()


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
                len(self.layers) - 1,
                self.current_layer + (1 if next else - 1)
            )
        )
        self.display.write(f'Layer {self.current_layer}')
