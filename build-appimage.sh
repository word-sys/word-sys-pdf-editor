#!/bin/bash
set -e

unset PYTHONPATH
unset PYTHONHOME
unset PYTHONUSERBASE
export PYTHONNOUSERSITE=1

ARCH="$(uname -m)"
echo "=== Building word-sys PDF Editor for architecture: $ARCH ==="

case "$ARCH" in
    x86_64|amd64)
        ARCH_NAME="x86_64"
        DEB_ARCH="amd64"
        PYTHON_ARCH="x86_64"
        LINUXDEPLOY_ARCH="x86_64"
        LIB_DIR="/usr/lib/x86_64-linux-gnu"
        ;;
    aarch64|arm64)
        ARCH_NAME="aarch64"
        DEB_ARCH="arm64"
        PYTHON_ARCH="aarch64"
        LINUXDEPLOY_ARCH="aarch64"
        LIB_DIR="/usr/lib/aarch64-linux-gnu"
        ;;
    *)
        echo "Unsupported architecture: $ARCH"
        exit 1
        ;;
esac

rm -rf AppDir build_tmp
mkdir -p AppDir/usr build_tmp

echo "--- Downloading standalone Python 3.10 for $PYTHON_ARCH ---"
curl -L -s "https://github.com/indygreg/python-build-standalone/releases/download/20240107/cpython-3.10.13+20240107-${PYTHON_ARCH}-unknown-linux-gnu-install_only.tar.gz" -o build_tmp/python.tar.gz
tar -xzf build_tmp/python.tar.gz -C AppDir/usr --strip-components=1

echo "--- Installing Python dependencies ---"
AppDir/usr/bin/python3 -m pip install --upgrade pip
AppDir/usr/bin/python3 -m pip install pygobject==3.50.0
AppDir/usr/bin/python3 -m pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.13" "cryptography>=41.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" "Pillow>=9.0.0" certifi
AppDir/usr/bin/python3 -m pip install .

echo "--- Bundling OCR tessdata & optional Tesseract runtime ---"
mkdir -p AppDir/usr/share/tessdata
for TESS_DIR in /usr/share/tesseract-ocr/5/tessdata /usr/share/tesseract-ocr/4.00/tessdata /usr/share/tesseract-ocr/tessdata /usr/share/tessdata; do
    if [ -d "$TESS_DIR" ]; then
        for MODEL in eng.traineddata osd.traineddata; do
            if [ -f "$TESS_DIR/$MODEL" ] && [ ! -f "AppDir/usr/share/tessdata/$MODEL" ]; then
                cp "$TESS_DIR/$MODEL" AppDir/usr/share/tessdata/
            fi
        done
    fi
done
if command -v tesseract >/dev/null 2>&1; then
    cp "$(command -v tesseract)" AppDir/usr/bin/tesseract 2>/dev/null || true
fi

echo "--- Configuring application entry point ---"
cat << 'EOF' > AppDir/usr/bin/word-sys-pdf-editor.py
import sys
from word_sys_pdf_editor.main import main
sys.exit(main())
EOF

cat << 'EOF' > AppDir/usr/bin/word-sys-pdf-editor
#!/bin/bash
unset GTK_THEME
unset PYTHONPATH
unset PYTHONHOME
unset PYTHONUSERBASE
SELF_DIR="$(dirname "$(readlink -f "$0")")"
export APPDIR="${APPDIR:-$(readlink -f "$SELF_DIR/../..")}"
export PATH="$SELF_DIR:$PATH"
export PYTHONNOUSERSITE=1
export PYTHONDONTWRITEBYTECODE=1
if [ -d "$SELF_DIR/../share/tessdata" ] && [ -z "$TESSDATA_PREFIX" ]; then
    export TESSDATA_PREFIX="$SELF_DIR/../share/tessdata"
fi
# Isolate GIO/GLib modules and GSettings from host libraries (prevents ABI mismatches on newer distros such as Debian 13)
export GIO_MODULE_DIR="$SELF_DIR/../lib/gio/modules"
export GIO_EXTRA_MODULES=""
export GVFS_DISABLE_FUSE=1
if [ -d "$SELF_DIR/../share/glib-2.0/schemas" ]; then
    export GSETTINGS_SCHEMA_DIR="$SELF_DIR/../share/glib-2.0/schemas"
fi
if [ ! -f "$SELF_DIR/../lib/gio/modules/libdconfsettings.so" ]; then
    export GSETTINGS_BACKEND="memory"
fi
export GTK_USE_PORTAL="${GTK_USE_PORTAL:-0}"
export GDK_PIXBUF_MODULEDIR="$SELF_DIR/../lib/gdk-pixbuf-2.0/2.10.0/loaders"
export GDK_PIXBUF_MODULE_FILE="$SELF_DIR/../lib/gdk-pixbuf-2.0/2.10.0/loaders.cache"
export LD_LIBRARY_PATH="$SELF_DIR/../lib:$SELF_DIR/../lib/gdk-pixbuf-2.0/2.10.0/loaders:$LD_LIBRARY_PATH"
exec "$SELF_DIR/python3" -s -B "$SELF_DIR/word-sys-pdf-editor.py" "$@"
EOF
chmod +x AppDir/usr/bin/word-sys-pdf-editor

mkdir -p AppDir/usr/share/applications
cp word-sys-pdf-editor.desktop AppDir/usr/share/applications/

mkdir -p AppDir/usr/share/icons/hicolor/scalable/apps
cp word_sys_pdf_editor/img/f-pv1.svg AppDir/usr/share/icons/hicolor/scalable/apps/

mkdir -p AppDir/usr/share/icons/hicolor/256x256/apps
cp word_sys_pdf_editor/img/f-pv1.png AppDir/usr/share/icons/hicolor/256x256/apps/

if [ -d "/usr/share/icons/Adwaita" ]; then
    cp -r /usr/share/icons/Adwaita AppDir/usr/share/icons/
fi

echo "--- Downloading linuxdeploy ($LINUXDEPLOY_ARCH) ---"
curl -L -s "https://github.com/linuxdeploy/linuxdeploy/releases/download/continuous/linuxdeploy-${LINUXDEPLOY_ARCH}.AppImage" -o build_tmp/linuxdeploy
curl -L -s https://raw.githubusercontent.com/linuxdeploy/linuxdeploy-plugin-gtk/master/linuxdeploy-plugin-gtk.sh -o build_tmp/linuxdeploy-plugin-gtk.sh
curl -L -s "https://github.com/linuxdeploy/linuxdeploy-plugin-appimage/releases/download/continuous/linuxdeploy-plugin-appimage-${LINUXDEPLOY_ARCH}.AppImage" -o build_tmp/linuxdeploy-plugin-appimage
chmod +x build_tmp/linuxdeploy build_tmp/linuxdeploy-plugin-gtk.sh build_tmp/linuxdeploy-plugin-appimage

export PATH="$(pwd)/build_tmp:$PATH"
export DEPLOY_GTK_VERSION=4
export APPIMAGE_EXTRACT_AND_RUN=1

# Detect libadwaita-1 location dynamically
ADWAITA_SO="$(find /usr/lib -name "libadwaita-1.so.0" 2>/dev/null | head -n 1)"
if [ -z "$ADWAITA_SO" ]; then
    ADWAITA_SO="${LIB_DIR}/libadwaita-1.so.0"
fi

echo "--- Running linuxdeploy ---"
build_tmp/linuxdeploy --appdir AppDir --plugin gtk --desktop-file=word-sys-pdf-editor.desktop --icon-file=word_sys_pdf_editor/img/f-pv1.png -l "$ADWAITA_SO"

cp AppDir/usr/lib/gdk-pixbuf-2.0/2.10.0/loaders/*.so AppDir/usr/lib/gdk-pixbuf-2.0/2.10.0/ 2>/dev/null || true
cp AppDir/usr/lib/librsvg-2.so* AppDir/usr/lib/gdk-pixbuf-2.0/2.10.0/loaders/ 2>/dev/null || true

echo "--- Isolating GIO modules & GSettings schemas ---"
mkdir -p AppDir/usr/lib/gio/modules
for GIO_MOD in libdconfsettings.so libgioenvironmentproxy.so; do
    if [ -f "${LIB_DIR}/gio/modules/${GIO_MOD}" ]; then
        cp -L "${LIB_DIR}/gio/modules/${GIO_MOD}" AppDir/usr/lib/gio/modules/
    fi
done
if command -v gio-querymodules >/dev/null 2>&1; then
    gio-querymodules AppDir/usr/lib/gio/modules
fi
if [ -d "/usr/share/glib-2.0/schemas" ] && [ ! -f "AppDir/usr/share/glib-2.0/schemas/gschemas.compiled" ]; then
    mkdir -p AppDir/usr/share/glib-2.0/schemas
    cp /usr/share/glib-2.0/schemas/*.xml AppDir/usr/share/glib-2.0/schemas/ 2>/dev/null || true
    if command -v glib-compile-schemas >/dev/null 2>&1; then
        glib-compile-schemas AppDir/usr/share/glib-2.0/schemas
    fi
fi

echo "--- Generating AppImage ---"
build_tmp/linuxdeploy --appdir AppDir --output appimage --desktop-file=word-sys-pdf-editor.desktop --icon-file=word_sys_pdf_editor/img/f-pv1.png

# Standardized AppImage naming for architecture (separated by arch)
GENERATED_APPIMAGE="$(ls word*${LINUXDEPLOY_ARCH}.AppImage 2>/dev/null || ls *.AppImage 2>/dev/null | head -n 1)"
if [ -f "$GENERATED_APPIMAGE" ]; then
    mv "$GENERATED_APPIMAGE" "word-sys-pdf-editor-${ARCH_NAME}.AppImage"
fi
echo "--- Building Debian package ---"
mkdir -p debian_build
rsync -a --exclude=debian_build --exclude=AppDir --exclude=build_tmp --exclude=".git" --exclude=".venv" . debian_build/
cd debian_build
dpkg-buildpackage -b -uc -us 2>&1 || true
cd ..

# Collect ONLY binary debian package (.deb)
mv debian_build/../*.deb ./ 2>/dev/null || true
rm -f debian_build/../*.buildinfo debian_build/../*.changes debian_build/../*.dsc 2>/dev/null || true
rm -rf debian_build

echo "--- Packaging portable distribution archives ---"
# 1. tar.gz
tar -czf "word-sys-pdf-editor-linux-${ARCH_NAME}.tar.gz" AppDir

# 2. tar.xz
tar -cJf "word-sys-pdf-editor-linux-${ARCH_NAME}.tar.xz" AppDir

# 3. zip
if command -v zip >/dev/null 2>&1; then
    zip -q -r9 "word-sys-pdf-editor-linux-${ARCH_NAME}.zip" AppDir
fi

# 4. 7z
if command -v 7z >/dev/null 2>&1; then
    7z a -mx=9 "word-sys-pdf-editor-linux-${ARCH_NAME}.7z" AppDir >/dev/null
fi

rm -rf build_tmp
echo "=== Build completed for $ARCH_NAME ==="
