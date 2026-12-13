try:
    from typing import Dict, List, Any, Callable
except ImportError:
    pass

from adafruit_macropad import MacroPad
from adafruit_led_animation.animation import Animation
from adafruit_led_animation.group import AnimationGroup
from adafruit_led_animation.helper import PixelSubset
from components.ledanimation import LEDAnimation, DEFAULT_BRIGHTNESS


class LEDPixel:

    def __init__(
        self,
        macropad_global_leds: Any,
        macropad_key_data: Dict,
        macropad: MacroPad,
        get_layer: Callable
    ):
        self.macropad = macropad
        self.get_layer = get_layer
        self.brightness = DEFAULT_BRIGHTNESS
        self.leds_on = True

        # Localize LEDs.
        self.pixels = self.macropad.pixels

        # Check for board-wide settings.
        # These take precedent over individual LED settings.
        if isinstance(macropad_global_leds, dict):
            self.board_animation = LEDAnimation.resolve(self.pixels, macropad_global_leds)

            # Set brightness if it's present.
            self.brightness = macropad_global_leds['brightness']

        # If no board-wide settings are present, attempt to load
        # individual LED settings.
        elif macropad_key_data:

            # Setup pixel animation groups by layer.
            # Only one group should be active at a time.
            self.layered_animations: List[AnimationGroup] = []

            for layer in macropad_key_data:

                # Setup list to aggregate animations so they can be grouped later.
                animations: List[Animation] = []

                for macropad_key, config in layer.items():
                    if 'led' in config:
                        try:
                            # Create a subset of the board's pixel map with just the key's LED.
                            index = int(macropad_key)
                            pixel = PixelSubset(self.pixels, index, index + 1)

                            # Only append if animation is valid and configured.
                            animation = LEDAnimation.resolve(pixel, config['led'], dim=True)
                            if animation:
                                animations.append(animation)
                        except ValueError:
                            # Ignore non-numeric keys like `+` and `-`
                            continue

                # Load up all animations into a group so the can be controlled together.
                self.layered_animations.append(AnimationGroup(*animations, sync=True) if len(animations) else None)

        # Set the whole board's brightness level.
        self.pixels.brightness = self.brightness


    def update_leds(
        self,
        host_connected: bool
    ):
        """
            Update the animations for the LEDs.
        """
        # Only illuminate if `on` state and host is connected.
        self.pixels.brightness = self.brightness if self.leds_on and host_connected else 0

        # Whole board animations always take precedent.
        if hasattr(self, 'board_animation') and self.board_animation:
            self.board_animation.animate()

        # Checked for layered, individual LED animations.
        elif hasattr(self, 'layered_animations') and self.layered_animations:
            try:
                group = self.layered_animations[self.get_layer]
                if group:
                    group.animate()
            except IndexError:
                pass


    @property
    def on(self):
        """
            Indicate if the LEDs are on or off.
        """
        return self.leds_on


    @on.setter
    def on(
        self,
        value: bool
    ):
        """
            Set the LEDs on or off.
        """
        self.leds_on = value


    def toggle(self):
        """
            Toggle the LEDs on or off.
        """
        self.leds_on = not self.leds_on
