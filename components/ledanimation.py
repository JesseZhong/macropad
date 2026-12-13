try:
    from typing import Any, Callable
except ImportError:
    pass

from adafruit_led_animation.animation.rainbow import Rainbow
from adafruit_led_animation.animation.rainbowchase import RainbowChase
from adafruit_led_animation.animation.rainbowcomet import RainbowComet
from adafruit_led_animation.animation.rainbowsparkle import RainbowSparkle
from adafruit_led_animation.animation.blink import Blink
from adafruit_led_animation.animation.pulse import Pulse
from adafruit_led_animation.animation.solid import Solid
from adafruit_led_animation.animation.sparklepulse import SparklePulse
from components.colors import Colors


DEFAULT_COLOR = (255, 255, 255)
DEFAULT_BRIGHTNESS = 1.0
DEFAULT_SPEED = 0.1


class LEDAnimationTypes:

    def solid(
        pixels,
        solid,
        dim: bool,
    ):
        color = solid('color', Colors.parse, DEFAULT_COLOR)
        brightness = solid('brightness', float, DEFAULT_BRIGHTNESS)
        return Solid(
            pixels,
            Colors.dim(color, brightness) if dim else color
        )


    def rainbow(
        pixels,
        rb,
        dim: bool,
    ):
        return Rainbow(
            pixels,
            rb('speed', float, DEFAULT_SPEED),
            rb('period', float, 5.0)
        )


    def rainbow_chase(
        pixels,
        rbc,
        dim: bool,
    ):
        return RainbowChase(
            pixels,
            rbc('speed', float, DEFAULT_SPEED),
            size=rbc('size', int, 2),
            spacing=rbc('spacing', int, 3),
            reverse=rbc('reverse', bool, False),
            step=rbc('step', int, 8)
        )


    def rainbow_comet(
        pixels,
        rbc,
        dim: bool,
    ):
        return RainbowComet(
            pixels,
            rbc('speed', float, DEFAULT_SPEED),
            tail_length=rbc('tail length', int, 10),
            reverse=rbc('reverse', bool, False),
            bounce=rbc('bounce', bool, False),
            ring=rbc('ring', bool, False)
        )


    def rainbow_sparkle(
        pixels,
        rbs,
        dim: bool,
    ):
        return RainbowSparkle(
            pixels,
            rbs('speed', float, DEFAULT_SPEED),
            period=rbs('period', float, 5.0),
            num_sparkles=rbs('sparkles', int, None),
            step=rbs('step', int, 1)
        )


    def blink(
        pixels,
        blink,
        dim: bool,
    ):
        color = blink('color', Colors.parse, DEFAULT_COLOR)
        brightness = blink('brightness', float, DEFAULT_BRIGHTNESS)
        return Blink(
            pixels,
            blink('speed', float, DEFAULT_SPEED),
            Colors.dim(color, brightness) if dim else color
        )


    def pulse(
        pixels,
        pulse,
        dim: bool,
    ):
        color = pulse('color', Colors.parse, DEFAULT_COLOR)
        brightness = pulse('brightness', float, DEFAULT_BRIGHTNESS)
        return Pulse(
            pixels,
            pulse('speed', float, DEFAULT_SPEED),
            Colors.dim(color, brightness) if dim else color,
            period=pulse('period', float, 5.0),
            min_intensity=pulse('min intensity', float, 0),
            max_intensity=pulse('max intensity', float, 1.0),
        )


    def sparkle_pulse(
        pixels,
        sp,
        dim: bool,
    ):
        color = sp('color', Colors.parse, DEFAULT_COLOR)
        brightness = sp('brightness', float, DEFAULT_BRIGHTNESS)
        return SparklePulse(
            pixels,
            sp('speed', float, DEFAULT_SPEED),
            Colors.dim(color, brightness) if dim else color,
            sp('period', float, 5.0),
            sp('max intensity', float, 1.0),
            sp('min intensity', float, 0)
        )


class LEDAnimation:

    @classmethod
    def resolve(
        cls,
        pixels,
        setting,
        dim: bool = False,
    ):
        # Safely get configuration values for an animation,
        # using defaults when no values are provided
        def get(
            field: str,
            cast: Callable[[Any], Any],
            default: Any
        ):
            return cast(setting[field]) \
                if field in setting \
                else default

        if 'type' in setting:
            anim_type = setting['type'].replace(' ', '_')

            # Check if the animation type exists.
            types = LEDAnimationTypes.__dict__
            if anim_type in types and callable(types[anim_type]):

                # Load the animation, using any user defined values.
                return types[anim_type](
                    pixels,
                    get,
                    dim
                )

        return None
