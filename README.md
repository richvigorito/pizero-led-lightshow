# Pi Zero LED Lightshow - Packer Build

MQTT-controlled WS2812B LED strip project for Raspberry Pi Zero W.

## Overview

This project uses:
- **Packer** - To build a custom Raspberry Pi OS image
- **Ansible** - To provision and deploy the LED lightshow application from Git
- **MQTT** - For message-based control
- **WS2812B LEDs** - Addressable RGB LED strip

## Prerequisites

```bash
# Already installed on your system
packer --version
ansible --version

# Install Packer ARM plugin
cd packer && packer init pizero-led.pkr.hcl
```

## Setup

### 1. Configure Build Variables

```bash
# Copy example files
cp packer/terraform.auto.pkrvars.hcl.example packer/terraform.auto.pkrvars.hcl
cp ansible/vars.yml.example ansible/vars.yml

# Edit with your values
vi packer/terraform.auto.pkrvars.hcl  # WiFi credentials, hostname, password
vi ansible/vars.yml                   # MQTT broker, LED config, Git repo URL
```

**Important:** These files are gitignored to keep secrets safe!

### 2. Push Application to GitHub (Optional)

```bash
cd ../pizero-led-app
gh repo create pizero-led-app --public --source=. --remote=origin --push

# Update ansible/vars.yml with your GitHub URL:
# app_repo: https://github.com/YOUR_USERNAME/pizero-led-app.git
```

## Build the Image

```bash
cd packer

# Initialize Packer (first time only)
sudo packer init pizero-led.pkr.hcl

# Validate configuration
packer validate -var-file=terraform.auto.pkrvars.hcl pizero-led.pkr.hcl

# Build the image (takes 15-30 minutes)
sudo packer build -var-file=terraform.auto.pkrvars.hcl pizero-led.pkr.hcl
```

## Flash to SD Card

```bash
# Using dd
sudo dd if=packer/pizero-led-lightshow.img of=/dev/mmcblk0 bs=4M status=progress conv=fsync

# Or using Raspberry Pi Imager
sudo rpi-imager --cli packer/pizero-led-lightshow.img /dev/mmcblk0
```

## Configuration Files

### `packer/terraform.auto.pkrvars.hcl` (gitignored)
Contains build-time secrets:
- WiFi SSID and password
- Hostname
- User password

### `ansible/vars.yml` (gitignored)
Contains deployment configuration:
- Git repository URL for application
- MQTT broker settings
- LED configuration (count, pin, brightness)

## Development Workflow

### Iterating on Application Code

```bash
# Make changes to pizero-led-app/
cd ../pizero-led-app
# Edit lightshow.py, requirements.txt, etc.

# Commit and push
git add .
git commit -m "Update LED effects"
git push

# On the running Pi, pull updates without rebuilding image:
ssh pi@192.168.1.210
cd /opt/led-lightshow
git pull
sudo systemctl restart led-lightshow
```

### Iterating on Infrastructure

```bash
# Update ansible/led-lightshow.yml or ansible/vars.yml
# Run Ansible directly against running Pi (faster than full rebuild):

cd ansible
# Create inventory with your Pi's IP and credentials
echo "192.168.1.210 ansible_user=pi ansible_password=YOUR_PASSWORD" > inventory
ansible-playbook -i inventory led-lightshow.yml
```

## Hardware Setup

### LED Strip (WS2812B)
- **Data Pin**: GPIO 18 (PWM)
- **Power**: 5V (separate power supply recommended)
- **Ground**: Connect Pi GND + Power Supply GND + LED Strip GND

**⚠️ IMPORTANT**: Use 5V power supply only (NOT 12V or 24V)

### Audio
- Connect speakers to 3.5mm audio jack or use HDMI audio

## Testing

SSH into the Pi:
```bash
ssh pi@192.168.1.210
# Use the password you configured in terraform.auto.pkrvars.hcl
```

Test MQTT:
```bash
mosquitto_pub -h localhost -t button-pressed -m "red"
mosquitto_pub -h localhost -t button-pressed -m "blue"
```

Check service status:
```bash
sudo systemctl status led-lightshow
sudo journalctl -u led-lightshow -f
```

## Troubleshooting

### Build fails with loop device error
```bash
sudo modprobe loop max_loop=64
```

### WiFi not connecting
- Check SSID/password in `terraform.auto.pkrvars.hcl`
- Verify 2.4GHz WiFi (Pi Zero W doesn't support 5GHz)

### Application not running
```bash
ssh pi@192.168.1.210
sudo journalctl -u led-lightshow -f
sudo systemctl status led-lightshow
```

## Best Practices

1. **Never commit secrets** - Use `.gitignore` for `*.pkrvars.hcl` and `vars.yml`
2. **Version control application** - Keep `pizero-led-app` in Git
3. **Use environment variables** - Configure via `vars.yml` not hardcoded values
4. **Iterate with Ansible** - Don't rebuild images for app changes
5. **Test locally** - Run Ansible against live Pi for faster development
