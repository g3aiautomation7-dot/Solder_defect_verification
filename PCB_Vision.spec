
# -*- mode: python ; coding: utf-8 -*-

import os
from PyInstaller.utils.hooks import collect_all

# Project directory
PROJECT_DIR = os.path.abspath(os.getcwd())

# --------------------------------------------------
# DATA FILES
# --------------------------------------------------

datas = [
    (os.path.join(PROJECT_DIR, 'templates'), 'templates'),
    (os.path.join(PROJECT_DIR, 'static'), 'static'),

    (
        os.path.join(PROJECT_DIR, 'auth_data.json'),
        'Authentication'
    ),

    (
        os.path.join(PROJECT_DIR, 'models', 'dinov2', 'repository'),
        'models/dinov2/repository'
    ),

    (
        os.path.join(
            PROJECT_DIR,
            'models',
            'dinov2',
            'checkpoints',
            'dinov2_vits14_pretrain.pth'
        ),
        'models/dinov2/checkpoints'
    ),

        # Initial ROI configurations
    (
        os.path.join(PROJECT_DIR, 'rois.json'),
        '.'
    ),
    
    (
        os.path.join(PROJECT_DIR, 'active_rois.json'),
        '.'
    ),

    # Reference images
    (
        os.path.join(PROJECT_DIR, 'uploads', 'references'),
        'uploads/references'
    ),
]

binaries = []

hiddenimports = [
    # Main application modules
    'logic',
    'pcb_identity',
    'audit_logger',
    'windows_hotkey',

    # Authentication
    'Authentication',
    'Authentication.auth_manager',

    # PMS
    'Pms',
    'Pms.pms_json_manager',
    'Pms.pms_mqtt',

    # MQTT
    'paho',
    'paho.mqtt',
    'paho.mqtt.client',

    # Audit logging
    'openpyxl',
]

# --------------------------------------------------
# COLLECT PACKAGE DEPENDENCIES
# --------------------------------------------------

packages = [
    'torch',
    'torchvision',
    'cv2',
    'flask',
    'numpy',
    'PIL',
    'paho.mqtt',
    'openpyxl',
]

for package in packages:
    tmp_ret = collect_all(package)

    datas += tmp_ret[0]
    binaries += tmp_ret[1]
    hiddenimports += tmp_ret[2]

# Remove duplicate hidden imports
hiddenimports = list(set(hiddenimports))

# --------------------------------------------------
# ANALYSIS
# --------------------------------------------------

a = Analysis(
    ['app.py'],
    pathex=[PROJECT_DIR],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'tkinter'
    ],
    noarchive=False,
    optimize=0,
)

# --------------------------------------------------
# PYZ
# --------------------------------------------------

pyz = PYZ(a.pure)

# --------------------------------------------------
# EXE
# --------------------------------------------------

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='PCB_Vision',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

# --------------------------------------------------
# COLLECT - ONEDIR BUILD
# --------------------------------------------------

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name='PCB_Vision',
)
