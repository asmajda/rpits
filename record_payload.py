#!/usr/bin/env python3
import RPi.GPIO as GPIO
import time
import subprocess
from datetime import datetime
import os

# --- SETTINGS ---
BUTTON_PIN = 11
LED_RED_PIN = 12
LED_GREEN_PIN = 13
CHUNK_DURATION_SEC = 300  # 5 minutes
VIDEO_FOLDER = "/home/mszero3/videos"
LOG_FILE = "/home/mszero3/record_log.txt"
VIDEO_RESOLUTION = "1280x720"
VIDEO_FPS = 25

# --- INIT ---
os.makedirs(VIDEO_FOLDER, exist_ok=True)

GPIO.setmode(GPIO.BOARD)
GPIO.setup(BUTTON_PIN, GPIO.IN, pull_up_down=GPIO.PUD_UP)
GPIO.setup(LED_RED_PIN, GPIO.OUT)
GPIO.setup(LED_GREEN_PIN, GPIO.OUT)

def log_event(message):
    """Append timestamped message to log file."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG_FILE, "a") as f:
        f.write(f"[{timestamp}] {message}\n")

def set_led(color):
    if color == 'off':
        GPIO.output(LED_RED_PIN, GPIO.LOW)
        GPIO.output(LED_GREEN_PIN, GPIO.LOW)
    elif color == 'red':
        GPIO.output(LED_RED_PIN, GPIO.HIGH)
        GPIO.output(LED_GREEN_PIN, GPIO.LOW)
    elif color == 'green':
        GPIO.output(LED_RED_PIN, GPIO.LOW)
        GPIO.output(LED_GREEN_PIN, GPIO.HIGH)

def blink_green(times=3, delay=0.2):
    for _ in range(times):
        GPIO.output(LED_GREEN_PIN, GPIO.HIGH)
        time.sleep(delay)
        GPIO.output(LED_GREEN_PIN, GPIO.LOW)
        time.sleep(delay)

def record_loop():
    blink_green(3)
    set_led('green')

    try:
        while True:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{VIDEO_FOLDER}/video_{timestamp}.h264"

            log_event(f"Recording started: {filename}")
            print(f"Recording chunk: {filename}")

            subprocess.run([
                "/usr/bin/rpicam-vid",
                "-t", str(CHUNK_DURATION_SEC * 1000),
                "--inline",
                "-o", filename,
                "--width", VIDEO_RESOLUTION.split('x')[0],
                "--height", VIDEO_RESOLUTION.split('x')[1],
                "--framerate", str(VIDEO_FPS)
            ])
    except Exception as e:
        error_msg = f"Error during recording: {e}"
        log_event(error_msg)
        print(error_msg)
    finally:
        set_led('off')
        log_event("Recording stopped")

def main():
    print("Waiting for button press...")
    set_led('red')
    log_event("Script started, waiting for button press.")

    try:
        while True:
            if GPIO.input(BUTTON_PIN) == GPIO.LOW:
                time.sleep(0.2)
                log_event("Button pressed, starting recording loop.")
                record_loop()
            time.sleep(0.1)
    except KeyboardInterrupt:
        print("Exiting...")
        log_event("Script terminated manually.")
    finally:
        set_led('off')
        GPIO.cleanup()

if __name__ == "__main__":
    main()
