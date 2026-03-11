# -*- mode: python ; coding: utf-8 -*-

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('index.html', '.'),
        ('app.js', '.'),
        ('styles.css', '.'),
    ],
    hiddenimports=[
        'webview',
        'numpy',
        'pandas',
        'requests',
        'backend',
        'sklearn.metrics.pairwise',
        # setuptools and its dependencies
        'setuptools',
        'pkg_resources',
        'pkg_resources.py2_warn',
        'jaraco',
        'jaraco.text',
        'jaraco.functools',
        'jaraco.context',
        'jaraco.collections',
        # Additional dependencies that might be needed
        'more_itertools',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='Recrewt',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    icon='app.ico',
)