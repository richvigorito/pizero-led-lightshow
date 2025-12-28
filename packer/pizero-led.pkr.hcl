packer {
  required_plugins {
    arm-image = {
      version = "0.2.7"
      source  = "github.com/solo-io/arm-image"
    }
    ansible = {
      version = "~> 1"
      source  = "github.com/hashicorp/ansible"
    }
  }
}

variable "wifi_ssid" {
  type    = string
  default = "NETGEAR82"
}

variable "wifi_password" {
  type    = string
  default = "tinycurtain623"
}

variable "hostname" {
  type    = string
  default = "pizero-lightshow"
}

variable "user_password" {
  type    = string
  default = "Raspberry1!"
  sensitive = true
}

source "arm-image" "raspberry_pi_os" {
  # Download Raspberry Pi OS Lite (32-bit) - compatible with Pi Zero W
  iso_url           = "https://downloads.raspberrypi.org/raspios_lite_armhf/images/raspios_lite_armhf-2024-11-19/2024-11-19-raspios-bookworm-armhf-lite.img.xz"
  iso_checksum      = "sha256:1dacc70cc09162c995020ac1739ee60e6843cf2bfb393654e694e3f017d781bb"
  
  output_filename   = "pizero-led-lightshow.img"
  
  target_image_size = 4294967296  # 4GB
  
  qemu_binary       = "qemu-arm-static"
}

build {
  sources = ["source.arm-image.raspberry_pi_os"]

  # Update system and install base packages
  provisioner "shell" {
    inline = [
      "apt-get update",
      # Skip problematic packages during upgrade
      "apt-mark hold initramfs-tools initramfs-tools-core",
      "DEBIAN_FRONTEND=noninteractive apt-get upgrade -y || true",
      "apt-mark unhold initramfs-tools initramfs-tools-core",
      "DEBIAN_FRONTEND=noninteractive apt-get install -y python3 python3-pip python3-venv python3-dev",
      "DEBIAN_FRONTEND=noninteractive apt-get install -y git vim curl wget",
      "DEBIAN_FRONTEND=noninteractive apt-get install -y mosquitto mosquitto-clients",
      "DEBIAN_FRONTEND=noninteractive apt-get install -y alsa-utils sox libsox-fmt-all",
      "DEBIAN_FRONTEND=noninteractive apt-get install -y net-tools iproute2 iputils-ping",
      "DEBIAN_FRONTEND=noninteractive apt-get install -y gcc build-essential",
      "apt-get clean"
    ]
  }

  # Set hostname
  provisioner "shell" {
    inline = [
      "echo '${var.hostname}' > /etc/hostname",
      "sed -i 's/raspberrypi/${var.hostname}/g' /etc/hosts"
    ]
  }

  # Configure WiFi
  provisioner "shell" {
    inline = [
      "cat > /etc/wpa_supplicant/wpa_supplicant.conf <<EOF",
      "country=US",
      "ctrl_interface=DIR=/var/run/wpa_supplicant GROUP=netdev",
      "update_config=1",
      "",
      "network={",
      "    ssid=\"${var.wifi_ssid}\"",
      "    psk=\"${var.wifi_password}\"",
      "    key_mgmt=WPA-PSK",
      "}",
      "EOF",
      "chmod 600 /etc/wpa_supplicant/wpa_supplicant.conf"
    ]
  }

  # Configure static IP
  provisioner "shell" {
    inline = [
      "cat >> /etc/dhcpcd.conf <<EOF",
      "",
      "# Static IP configuration",
      "interface wlan0",
      "static ip_address=192.168.1.210/24",
      "static routers=192.168.1.1",
      "static domain_name_servers=1.1.1.1 8.8.8.8",
      "EOF"
    ]
  }

  # Enable SSH
  provisioner "shell" {
    inline = [
      "systemctl enable ssh",
      "touch /boot/ssh"
    ]
  }

  # Set user password (default user is 'pi' on older images, or you can create one)
  provisioner "shell" {
    inline = [
      "echo 'pi:${var.user_password}' | chpasswd"
    ]
  }

  # Run Ansible provisioner for application setup
  provisioner "ansible" {
    playbook_file = "../ansible/led-lightshow.yml"
    extra_arguments = [
      "--extra-vars",
      "ansible_python_interpreter=/usr/bin/python3"
    ]
  }
}
