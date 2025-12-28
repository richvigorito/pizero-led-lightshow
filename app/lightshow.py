#!/usr/bin/env python3
"""
MQTT-controlled WS2812B LED strip with audio feedback
Listens to MQTT topic for button presses and triggers LED effects and sounds
"""
import paho.mqtt.client as mqtt
import time
import subprocess
import os
import sys
import logging
from pathlib import Path

try:
    from rpi_ws281x import PixelStrip, Color
except ImportError:
    print("Warning: rpi_ws281x not available, running in simulation mode")
    PixelStrip = None

# LED strip configuration
LED_COUNT = int(os.getenv('LED_COUNT', '60'))
LED_PIN = int(os.getenv('LED_PIN', '18'))
LED_FREQ_HZ = 800000
LED_DMA = 10
LED_BRIGHTNESS = int(os.getenv('LED_BRIGHTNESS', '128'))
LED_INVERT = False
LED_CHANNEL = 0

# MQTT configuration
MQTT_BROKER = os.getenv('MQTT_BROKER', 'localhost')
MQTT_PORT = int(os.getenv('MQTT_PORT', '1883'))
MQTT_TOPIC = os.getenv('MQTT_TOPIC', 'button-pressed')

# Paths
APP_DIR = Path('/opt/led-lightshow')
SOUND_DIR = APP_DIR / 'sounds'
LOG_DIR = APP_DIR / 'logs'

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_DIR / 'lightshow.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

# Color definitions (GRB format for WS2812B)
COLORS = {
    'red': Color(255, 0, 0),
    'green': Color(0, 255, 0),
    'blue': Color(0, 0, 255),
    'yellow': Color(255, 255, 0),
    'purple': Color(128, 0, 128),
    'cyan': Color(0, 255, 255),
    'white': Color(255, 255, 255),
    'orange': Color(255, 165, 0),
    'pink': Color(255, 192, 203),
}


class LEDController:
    """Controls WS2812B LED strip"""
    
    def __init__(self):
        if PixelStrip:
            self.strip = PixelStrip(
                LED_COUNT, LED_PIN, LED_FREQ_HZ,
                LED_DMA, LED_INVERT, LED_BRIGHTNESS, LED_CHANNEL
            )
            self.strip.begin()
            logger.info(f"Initialized LED strip: {LED_COUNT} LEDs on GPIO {LED_PIN}")
        else:
            self.strip = None
            logger.warning("Running in simulation mode - no actual LED control")
    
    def set_color(self, color, duration=1.0):
        """Set all LEDs to a specific color"""
        if not self.strip:
            logger.info(f"SIM: Setting color for {duration}s")
            time.sleep(duration)
            return
        
        for i in range(LED_COUNT):
            self.strip.setPixelColor(i, color)
        self.strip.show()
        time.sleep(duration)
    
    def clear(self):
        """Turn off all LEDs"""
        if self.strip:
            for i in range(LED_COUNT):
                self.strip.setPixelColor(i, Color(0, 0, 0))
            self.strip.show()
    
    def pulse(self, color, pulses=3):
        """Pulse effect"""
        if not self.strip:
            logger.info(f"SIM: Pulsing {pulses} times")
            time.sleep(pulses * 0.5)
            return
        
        for _ in range(pulses):
            self.set_color(color, 0.3)
            self.clear()
            time.sleep(0.2)
    
    def rainbow_cycle(self, iterations=1):
        """Rainbow cycle effect"""
        if not self.strip:
            logger.info("SIM: Rainbow cycle")
            return
        
        for j in range(256 * iterations):
            for i in range(LED_COUNT):
                pixel_color = self.wheel((int(i * 256 / LED_COUNT) + j) & 255)
                self.strip.setPixelColor(i, pixel_color)
            self.strip.show()
            time.sleep(0.02)
    
    @staticmethod
    def wheel(pos):
        """Generate rainbow colors across 0-255 positions"""
        if pos < 85:
            return Color(pos * 3, 255 - pos * 3, 0)
        elif pos < 170:
            pos -= 85
            return Color(255 - pos * 3, 0, pos * 3)
        else:
            pos -= 170
            return Color(0, pos * 3, 255 - pos * 3)


def play_sound(color_name):
    """Play sound file for the given color"""
    sound_file = SOUND_DIR / f"{color_name}_pressed.wav"
    
    if sound_file.exists():
        try:
            subprocess.run(['aplay', '-q', str(sound_file)], check=False)
            logger.info(f"Played sound: {sound_file}")
        except Exception as e:
            logger.error(f"Error playing sound: {e}")
    else:
        logger.warning(f"Sound file not found: {sound_file}")


def on_connect(client, userdata, flags, rc):
    """Callback when connected to MQTT broker"""
    if rc == 0:
        logger.info(f"Connected to MQTT broker at {MQTT_BROKER}")
        client.subscribe(MQTT_TOPIC)
        logger.info(f"Subscribed to topic: {MQTT_TOPIC}")
    else:
        logger.error(f"Connection failed with code {rc}")


def on_message(client, userdata, msg):
    """Callback when MQTT message is received"""
    try:
        color_name = msg.payload.decode().strip().lower()
        logger.info(f"Received message: {color_name}")
        
        led_controller = userdata['led_controller']
        
        # Get color or default to white
        color = COLORS.get(color_name, COLORS['white'])
        
        # Play sound in background
        play_sound(color_name)
        
        # Show LED effect
        led_controller.pulse(color, pulses=3)
        led_controller.set_color(color, duration=2.0)
        led_controller.clear()
        
    except Exception as e:
        logger.error(f"Error processing message: {e}")


def main():
    """Main entry point"""
    logger.info("=" * 50)
    logger.info("Starting LED Lightshow Controller")
    logger.info(f"MQTT Broker: {MQTT_BROKER}:{MQTT_PORT}")
    logger.info(f"MQTT Topic: {MQTT_TOPIC}")
    logger.info(f"LED Count: {LED_COUNT}")
    logger.info(f"LED Pin: GPIO {LED_PIN}")
    logger.info("=" * 50)
    
    # Initialize LED controller
    led_controller = LEDController()
    
    # Setup MQTT client
    client = mqtt.Client()
    client.user_data_set({'led_controller': led_controller})
    client.on_connect = on_connect
    client.on_message = on_message
    
    try:
        client.connect(MQTT_BROKER, MQTT_PORT, 60)
        logger.info("Entering main loop...")
        client.loop_forever()
    except KeyboardInterrupt:
        logger.info("Shutting down...")
        led_controller.clear()
        client.disconnect()
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        led_controller.clear()
        sys.exit(1)


if __name__ == '__main__':
    main()
