#!/usr/bin/env python3
"""Convierte el codigo de Fossify Gallery en Guacamaya.

Uso: python3 preparar.py <carpeta del codigo de Fossify Gallery>
Si el codigo de Fossify cambio y algo no se encuentra, falla diciendo que.
"""
import pathlib
import re
import sys

APP_ID = "org.fossify.guacamaya"  # debe empezar con "org.fossify." (ver nota abajo)
NOMBRE = "Guacamaya"
# Nota: la libreria Fossify Commons revisa que el ID empiece con "org.fossify.".
# Si no, muestra "fake version" al azar, bloquea el selector de color despues
# de 50 aperturas y se salta los permisos de tarjeta SD/OTG. Por eso el ID es
# org.fossify.guacamaya (distinto de org.fossify.gallery, no choca con ella).

raiz = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")
res = raiz / "app/src/main/res"


def falla(msg):
    print(f"::error::preparar.py: {msg}")
    sys.exit(1)


def leer(ruta):
    if not ruta.exists():
        falla(f"no existe {ruta.relative_to(raiz)}")
    return ruta.read_text(encoding="utf-8")


def escribir(ruta, texto):
    ruta.write_text(texto, encoding="utf-8")


# 1. ID de la app (gradle.properties)
gp = raiz / "gradle.properties"
t = leer(gp)
t, n = re.subn(r"(?m)^APP_ID=.*$", f"APP_ID={APP_ID}", t)
if n != 1:
    falla("no encontre APP_ID en gradle.properties")
escribir(gp, t)
# Fossify saca el namespace (paquete del codigo: R, BuildConfig, databinding)
# del mismo APP_ID; se deja fijo en el original para que el codigo compile.
bg = raiz / "app/build.gradle.kts"
t = leer(bg)
t, n = re.subn(r'namespace\s*=\s*project\.property\("APP_ID"\)\.toString\(\)',
               'namespace = "org.fossify.gallery"', t)
if n != 1 and 'namespace = "org.fossify.gallery"' not in t:
    falla("no encontre la linea namespace en app/build.gradle.kts")
escribir(bg, t)
print(f"[1] APP_ID = {APP_ID} (namespace sigue org.fossify.gallery)")

# 2. Alias de colores del icono: la libreria Commons arma el nombre con el ID
#    de la app ("<ID>.activities.SplashActivity.Red"), asi que los alias deben
#    llamarse igual o cambiar el color del icono falla.
man = raiz / "app/src/main/AndroidManifest.xml"
t = leer(man)
t, n = re.subn(r'android:name="\.activities\.SplashActivity\.',
               'android:name="${applicationId}.activities.SplashActivity.', t)
if n < 10:
    falla(f"solo encontre {n} alias de SplashActivity en el manifiesto")
escribir(man, t)
print(f"[2] {n} alias de icono renombrados")

# 3. Nombres visibles
cambios = 0
for f in res.glob("values*/*.xml"):
    t = f.read_text(encoding="utf-8")
    o = t
    t = re.sub(r'(<string name="app_launcher_name">)[^<]*(</string>)',
               rf"\g<1>{NOMBRE}\g<2>", t)
    t = re.sub(r'(<string name="app_name">)[^<]*(</string>)',
               rf"\g<1>{NOMBRE}\g<2>", t)
    t = t.replace("Fossify Gallery", NOMBRE)
    if f.parent.name.startswith("values-es"):
        t = re.sub(r"(?:[Ll]a )?[Gg]aler[ií]a (?:de )?Fossify", NOMBRE, t)
    if t != o:
        f.write_text(t, encoding="utf-8")
        cambios += 1
if cambios < 2:
    falla("no encontre los textos del nombre de la app")
print(f"[3] nombre cambiado en {cambios} archivos")

# 4. Icono: guacamaya roja (cabeza de perfil) sobre fondo verde selva.
#    Los iconos de colores de Fossify usan el mismo frente, asi que la
#    guacamaya aparece tambien si eliges otro color de icono.
FONDO = """<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="108dp" android:height="108dp" android:viewportWidth="512" android:viewportHeight="512">
    <path android:fillColor="#0F3D2E" android:pathData="M0 0h512v512H0z"/>
</vector>
"""

CABEZA = "M300 120C370 120 410 175 405 245C400 300 384 345 392 520L252 520C258 420 245 330 210 300C170 280 168 200 200 165C225 135 260 120 300 120Z"
CARA = "M203 172C228 150 266 165 276 200C286 240 266 276 230 281C205 284 185 266 181 240C177 214 187 188 203 172Z"
PICO_ARRIBA = "M200 178C150 172 113 205 110 252C108 277 117 297 130 308C127 287 132 266 150 256C170 245 192 250 210 256Z"
PICO_ABAJO = "M210 256C188 252 162 258 152 272C146 286 156 299 176 301C197 303 212 291 217 275Z"
ALA_AMARILLA = "M318 318C386 304 440 372 456 520L326 520C312 452 310 380 318 318Z"
ALA_AZUL = "M344 412C394 410 428 462 438 520L342 520C336 480 337 442 344 412Z"
OJO = "M238 202A13 13 0 1 0 238 228A13 13 0 1 0 238 202Z"
PUPILA = "M238 208A7 7 0 1 0 238 222A7 7 0 1 0 238 208Z"
RAYAS = "M196 200C204 198 212 199 218 203M190 232C198 233 205 236 210 241M200 258C207 262 214 266 219 272"

FRENTE = f"""<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="108dp" android:height="108dp" android:viewportWidth="512" android:viewportHeight="512">
    <path android:fillColor="#D7263D" android:pathData="{CABEZA}"/>
    <path android:fillColor="#F2C230" android:pathData="{ALA_AMARILLA}"/>
    <path android:fillColor="#2F6FD0" android:pathData="{ALA_AZUL}"/>
    <path android:fillColor="#F7F1E6" android:pathData="{CARA}"/>
    <path android:strokeColor="#D7263D" android:strokeWidth="4" android:strokeLineCap="round" android:pathData="{RAYAS}"/>
    <path android:fillColor="#F2C94C" android:pathData="{OJO}"/>
    <path android:fillColor="#1B1B1B" android:pathData="{PUPILA}"/>
    <path android:fillColor="#EFE4CF" android:pathData="{PICO_ARRIBA}"/>
    <path android:fillColor="#262626" android:pathData="{PICO_ABAJO}"/>
</vector>
"""

MONO = f"""<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="108dp" android:height="108dp" android:viewportWidth="512" android:viewportHeight="512">
    <path android:fillColor="#FFFFFF" android:fillType="evenOdd" android:pathData="{CABEZA} {OJO}"/>
    <path android:fillColor="#FFFFFF" android:pathData="{PICO_ARRIBA}"/>
    <path android:fillColor="#FFFFFF" android:pathData="{PICO_ABAJO}"/>
    <path android:fillColor="#FFFFFF" android:pathData="{ALA_AMARILLA}"/>
</vector>
"""

dr = res / "drawable"
for nombre, contenido in (("ic_launcher_background.xml", FONDO),
                          ("ic_launcher_foreground.xml", FRENTE),
                          ("ic_launcher_monochrome.xml", MONO)):
    leer(dr / nombre)  # falla si Fossify lo movio
    escribir(dr / nombre, contenido)

# (Los mipmap .webp de Fossify solo se usan en Android 7 o menos; se dejan.)
print("[4] icono de guacamaya listo")

print("Listo: codigo preparado para Guacamaya")
