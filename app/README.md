# Pi Zero LED Lightshow Application

MQTT-controlled WS2812B LED strip with audio feedback for Raspberry Pi Zero W.

## Features

- MQTT message-driven LED control
- Addressable WS2812B RGB LED strip support
- Audio feedback for each button press
- Configurable via environment variables
- Systemd service for auto-start

## Hardware Requirements

- Raspberry Pi Zero W (or Zero 2W)
- WS2812B LED strip (5V, individually addressable)
- 5V power supply (sufficient amperage for LED count)
- Audio output (3.5mm jack or HDMI)

## Installation

This application is designed to be deployed via Ansible. See the deployment repository for setup instructions.

### Manual Installation

```bash
# Install system dependencies
sudo apt-get update
sudo apt-get install -y python3 python3-pip git alsa-utils sox

# Clone repository
git clone <your-repo-url> /opt/led-lightshow
cd /opt/led-lightshow

# Install Python dependencies
pip3 install -r requirements.txt --break-system-packages

# Generate sound files (or add your own WAV files)
mkdir -p sounds
bash generate_sounds.sh

# Create systemd service (see systemd/led-lightshow.service)
sudo cp systemd/led-lightshow.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable led-lightshow
sudo systemctl start led-lightshow
```

## Configuration

Environment variables (set in systemd service or shell):

- `MQTT_BROKER` - MQTT broker address (default: localhost)
- `MQTT_PORT` - MQTT broker port (default: 1883)
- `MQTT_TOPIC` - Topic to subscribe to (default: button-pressed)
- `LED_COUNT` - Number of LEDs in strip (default: 60)
- `LED_PIN` - GPIO pin for data (default: 18)
- `LED_BRIGHTNESS` - Brightness 0-255 (default: 128)

## Usage

### Test MQTT Messages

```bash
# Send color commands
mosquitto_pub -h localhost -t button-pressed -m "red"
mosquitto_pub -h localhost -t button-pressed -m "blue"
mosquitto_pub -h localhost -t button-pressed -m "yellow"
```

### Supported Colors

red, green, blue, yellow, purple, cyan, white, orange, pink

### View Logs

```bash
sudo journalctl -u led-lightshow -f
```

## Hardware Wiring

### WS2812B LED Strip
- **Data**: GPIO 18 (Pin 12)
- **+5V**: External 5V power supply
- **GND**: Common ground (Pi GND + Power supply GND)

⚠️ **Important**: Use a 5V power supply. Higher voltages will damage the LEDs!

### Audio
- 3.5mm audio jack or HDMI for sound output

## Development

```bash
# Run locally (simulation mode without LEDs)
python3 lightshow.py

# Test with MQTT
mosquitto_pub -t button-pressed -m "red"
```

## License

MIT
