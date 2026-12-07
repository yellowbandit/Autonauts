#!/usr/bin/env python3
"""Create template images for object detection."""
import cv2
import numpy as np
from pathlib import Path
import sys

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from autonauts_agent.config import config

def create_template_dir():
    """Create template directory."""
    template_dir = Path(config.get('vision.template_dir', 'assets/templates'))
    template_dir.mkdir(parents=True, exist_ok=True)
    return template_dir

def create_placeholder(name: str, size: tuple = (64, 64), color: tuple = (0, 255, 0)):
    """Create a placeholder template image."""
    template_dir = create_template_dir()
    img = np.zeros((size[1], size[0], 3), dtype=np.uint8)
    img[:] = color
    cv2.putText(img, name, (10, size[1]//2), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    path = template_dir / f"{name}.png"
    cv2.imwrite(str(path), img)
    print(f"Created placeholder: {path}")

def create_all_placeholders():
    """Create all placeholder templates from config."""
    ui_elements = config.get('game.ui_elements', [])
    for elem in ui_elements:
        name = elem['name']
        create_placeholder(name)

def capture_template(name: str, region: tuple = None):
    """Capture a template from screen."""
    from autonauts_agent.vision.capture import ScreenCapture
    
    cap = ScreenCapture()
    if not cap.target_window():
        print("Could not find Autonauts window")
        return
    
    if not cap.start():
        print("Failed to start capture")
        return
    
    import time
    time.sleep(1)  # Let camera stabilize
    
    frame = cap.get_frame()
    cap.stop()
    
    if frame is None:
        print("Failed to capture frame")
        return
    
    if region:
        x, y, w, h = region
        frame = frame[y:y+h, x:x+w]
    
    template_dir = create_template_dir()
    path = template_dir / f"{name}.png"
    cv2.imwrite(str(path), frame)
    print(f"Captured template: {path}")

if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description='Template management for Autonauts Agent')
    parser.add_argument('--create-placeholders', action='store_true', help='Create placeholder templates')
    parser.add_argument('--capture', type=str, help='Capture template from screen')
    parser.add_argument('--region', type=str, help='Region for capture: x,y,w,h')
    args = parser.parse_args()

    if args.create_placeholders:
        create_all_placeholders()
    elif args.capture:
        region = None
        if args.region:
            region = tuple(map(int, args.region.split(',')))
        capture_template(args.capture, region)
    else:
        print("Usage: python create_templates.py --create-placeholders")
        print("       python create_templates.py --capture <name> [--region x,y,w,h]")