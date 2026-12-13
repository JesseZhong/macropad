from configuration.glyphkeys import GLYPH_KEYS
from os.path import splitext, join, basename
from json import loads, dump
import re


class Bakery:

    preserved_keys = [
        'orientation',
        'display',
        'keys',
        'leds'
    ]


    def __init__(
        self,
        input_config: str,
        output_dir: str
    ):
        self.input = input_config
        self.output = output_dir


    def bake(self):
        """
        Map and inline only the necessary settings for the final config and minify.
        """
        [
            name,
            ext
        ] = splitext(basename(self.input))

        outpath = join(self.output, f'{name}.baked{ext}')

        result = ''
        with open(self.input, 'r') as f:
            result = self.bake_glyphs(f.read())

        if result:
            with open(outpath, 'w') as f:
                self.write_minified(f, self.tree_shake(self.bake_settings(loads(result))))
                print(f'Baked {self.input}. Output: {outpath}')


    def bake_glyphs(
        self,
        text: str
    ):
        """
        Map glyph terms to character codes and inline. 
        """
        def key_replace(
            match: re.Match
        ):
            if not match:
                return ''

            key = match.group(1).lower()

            return GLYPH_KEYS[key] if key in GLYPH_KEYS else ''

        # ex. f{desktop}
        return re.sub(
            r'f{([a-zA-Z0-9 ]+)}',
            key_replace,
            text
        )


    def bake_settings(
        self,
        data
    ):
        """
        Replace and inline any LED animation
        or command keys with their actual settings.
        """
        leds = data['leds'] if 'leds' in data else None
        keys = data['keys'] if 'keys' in data else {}
        library = data['library'] if 'library' in data else {}
        commands = library['commands'] if 'commands' in library else {}
        led_settings = library['led settings'] if 'led settings' in library else {}

        if isinstance(leds, str) and leds in led_settings:
            data['leds'] = led_settings[leds]

        for layer in keys:
            for key_settings in layer.values():
                if 'led' in key_settings:
                    led = key_settings['led']
                    if isinstance(led, str) and led in led_settings:
                        key_settings['led'] = led_settings[led]

                if 'cmd' in key_settings:
                    command = key_settings['cmd']
                    if isinstance(command, str) and command in commands:
                        key_settings['cmd'] = commands[command]

        return data


    def tree_shake(
        self,
        data
    ):
        """
        Filter out keys that are not required for the final config, like 'library'.
        """
        return {
            k: data[k]
            for k in self.preserved_keys
            if k in data
        }


    def write_minified(
        self,
        fobject,
        data
    ):
        """
        Remove any white spaces and newlines and writ to file.
        """
        dump(data,
            fobject,
            separators=(',', ':')
        )


if __name__ == '__main__':
    bakery = Bakery(
        './config.json',
        './'
    )

    bakery.bake()
