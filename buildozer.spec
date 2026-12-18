[app]
title = Pip's Tummy Surprise
package.name = piptummysurprise
package.domain = org.openai
source.dir = .
source.include_exts = py
version = 2.0.0
requirements = python3,pygame
orientation = portrait
fullscreen = 1
android.api = 35
android.minapi = 23
android.archs = arm64-v8a, armeabi-v7a
p4a.bootstrap = sdl2
android.allow_backup = True

[buildozer]
log_level = 2
warn_on_root = 1
