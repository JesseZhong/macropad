# Dev Notes

## Connect to Serial Bus
### Linux
1. Make sure `tio` is installed. (`apt install tio`)
2. Check which port the pad is connected to with `ls /dev/ttyACM*`.
3. Connect with `tio /dev/ttyACMx` where `x` is the prot number in `2.`

> **NOTES**
> - `screen` also works in place of `tio`, but not as user-friendly.
> - If the code runs with no issues, nothing will print.
>   - To open the REPL, you'll need to interrupt the code execution with `Ctrl + C`.

For additional info, see https://learn.adafruit.com/welcome-to-circuitpython/advanced-serial-console-on-linux



## Environment
### Packages
The following packages are needed for local development when not using an extension.

[circuitpython-stubs](https://pypi.org/project/circuitpython-stubs/#description) provides definitions for `CircuitPython` without the full modules, which are only usable by supported boards. This will allow VSCode to infer `board`, `usb_hid`, etc. type info.

Run `circuitpython_setboard adafruit_macropad_rp2040` to load stub definitions specific to the MacroPad PR2040.

See also:
 - https://learn.adafruit.com/welcome-to-circuitpython/pycharm-and-circuitpython#install-circuitpython-stubs-3105091
 - https://learn.adafruit.com/welcome-to-circuitpython/pycharm-and-circuitpython#device-specific-board-stubs-3168661

[adafruit-circuitpython-macropad](https://pypi.org/project/adafruit-circuitpython-macropad/) houses modules that are to be installed on a MacroPad RP2040, such as `adafruit_macropad`. Including this module will provide VSCode with all the typing and autocomplete info it needs.