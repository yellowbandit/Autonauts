# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

import os
import sys

BASE_DIR = os.getcwd()
sys.path.insert(0, BASE_DIR)

a = Analysis(
    ['autonauts_agent/main.py'],
    pathex=[BASE_DIR],
    binaries=[],
    datas=[
        ('autonauts_agent/config/config.yaml', 'autonauts_agent/config'),
        ('assets/templates', 'assets/templates'),
        ('autonauts_agent', 'autonauts_agent'),
    ],
    hiddenimports=[
        'yaml',
        'cv2',
        'cv2.cv2',
        'numpy',
        'dxcam',
        'pydirectinput',
        'pygetwindow',
        'pynput',
        'PIL',
        'pyautogui',
        'autonauts_agent',
        'autonauts_agent.vision',
        'autonauts_agent.vision.capture',
        'autonauts_agent.vision.matcher',
        'autonauts_agent.input',
        'autonauts_agent.input.controller',
        'autonauts_agent.game',
        'autonauts_agent.game.state',
        'autonauts_agent.ui',
        'autonauts_agent.ui.overlay',
        'autonauts_agent.config',
        'autonauts_agent.behavior',
        'autonauts_agent.behavior.tree',
        'autonauts_agent.behavior.programming',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='autonauts-agent',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='assets/icon.ico' if os.path.exists('assets/icon.ico') else None,
)