# Development

## Connect to Serial Bus
### Linux
1. Make sure `tio` is installed. (`apt install tio`)
2. Check which port the pad is connected to with `ls /dev/ttyACM*`.
3. Connect with `tio /dev/ttyACMx` where `x` is the prot number in `2.`

For additional info, see https://learn.adafruit.com/welcome-to-circuitpython/advanced-serial-console-on-linux