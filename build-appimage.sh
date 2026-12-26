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

# Resolve application version dynamically at build time (no hardcoded version)
APP_VERSION=""
if [ -n "${VERSION:-}" ]; then
    APP_VERSION="${VERSION#v}"
elif [[ "${GITHUB_REF:-}" == refs/tags/* ]]; then
    APP_VERSION="${GITHUB_REF#refs/tags/}"
    APP_VERSION="${APP_VERSION#v}"
fi
if [ -z "$APP_VERSION" ] && [ -f "word_sys_pdf_editor/constants.py" ] && command -v python3 >/dev/null 2>&1; then
    APP_VERSION="$(python3 -c "import ast; tree = ast.parse(open('word_sys_pdf_editor/constants.py', encoding='utf-8').read()); vals = [n.value.value for n in tree.body if isinstance(n, ast.Assign) and any(getattr(t, 'id', None) == 'APP_VERSION' for t in n.targets) and isinstance(n.value, ast.Constant)]; print(vals[0] if vals else '')" 2>/dev/null || true)"
    APP_VERSION="${APP_VERSION#v}"
fi
if [ -z "$APP_VERSION" ] && command -v git >/dev/null 2>&1; then
    APP_VERSION="$(git describe --tags --always 2>/dev/null | sed 's/^v//' || true)"
fi
APP_VERSION="${APP_VERSION:-0.0.0}"
echo "=== Version: $APP_VERSION | Architecture: $ARCH_NAME ==="

rm -rf AppDir build_tmp
mkdir -p AppDir/usr build_tmp

echo "--- Downloading standalone Python 3.10 for $PYTHON_ARCH ---"
curl -L -s "https://github.com/indygreg/python-build-standalone/releases/download/20240107/cpython-3.10.13+20240107-${PYTHON_ARCH}-unknown-linux-gnu-install_only.tar.gz" -o build_tmp/python.tar.gz
tar -xzf build_tmp/python.tar.gz -C AppDir/usr --strip-components=1

echo "--- Installing Python dependencies ---"
AppDir/usr/bin/python3 -m pip install --upgrade pip
AppDir/usr/bin/python3 -m pip install pygobject==3.50.0
AppDir/usr/bin/python3 -m pip install "PyMuPDF>=1.24.0,<2.0.0" numpy "anyconvert>=0.1.17" "cryptography>=41.0.0" "pyhanko[image-support,opentype]>=0.25.0" "pyhanko-certvalidator>=0.24.0" "python-pkcs11>=0.7.0" "asn1crypto>=1.5.1" "Pillow>=9.0.0" certifi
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

APPIMAGE_DESKTOP="build_tmp/word-sys-pdf-editor.desktop"
APP_VERSION="${APP_VERSION}" ARCH_NAME="${ARCH_NAME}" python3 - "word-sys-pdf-editor.desktop" "$APPIMAGE_DESKTOP" << 'EOF'
import os
import sys

src_path, dst_path = sys.argv[1], sys.argv[2]
meta_lines = [
    "X-AppImage-Name=word-sys PDF Editor",
    f"X-AppImage-Version={os.environ['APP_VERSION']}",
    f"X-AppImage-Arch={os.environ['ARCH_NAME']}",
    "X-AppImage-Homepage=https://github.com/word-sys/word-sys-pdf-editor",
    "X-AppImage-UpdateURL=https://github.com/word-sys/word-sys-pdf-editor",
]
raw_lines = [
    ln for ln in open(src_path, encoding="utf-8").read().splitlines()
    if not ln.startswith("X-AppImage-")
]
out_lines = []
inserted = False
for ln in raw_lines:
    if not inserted and ln.startswith("[Desktop Action "):
        while out_lines and out_lines[-1] == "":
            out_lines.pop()
        out_lines.extend(meta_lines)
        out_lines.append("")
        inserted = True
    out_lines.append(ln)
if not inserted:
    out_lines.extend(meta_lines)
with open(dst_path, "w", encoding="utf-8") as fh:
    fh.write("\n".join(out_lines) + "\n")
EOF
if command -v desktop-file-validate >/dev/null 2>&1; then
    desktop-file-validate "$APPIMAGE_DESKTOP"
fi

mkdir -p AppDir/usr/share/applications
cp "$APPIMAGE_DESKTOP" AppDir/usr/share/applications/word-sys-pdf-editor.desktop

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
build_tmp/linuxdeploy --appdir AppDir --plugin gtk --desktop-file="$APPIMAGE_DESKTOP" --icon-file=word_sys_pdf_editor/img/f-pv1.png -l "$ADWAITA_SO"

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

echo "--- Staging AppDir root PNG icon and .DirIcon ---"
cp word_sys_pdf_editor/img/f-pv1.png AppDir/f-pv1.png
cp word_sys_pdf_editor/img/f-pv1.png AppDir/.DirIcon
chmod 644 AppDir/f-pv1.png AppDir/.DirIcon

echo "--- Generating AppImage ---"
APPIMAGE_FILENAME="word-sys-pdf-editor-${ARCH_NAME}.AppImage"
ZSYNC_FILENAME="${APPIMAGE_FILENAME}.zsync"
APPIMAGE_UPDATE_INFO="gh-releases-zsync|word-sys|word-sys-pdf-editor|latest|word-sys-pdf-editor-*${ARCH_NAME}.AppImage.zsync"

export ARCH="${ARCH_NAME}"
export VERSION="${APP_VERSION}"
export LDAI_VERSION="${APP_VERSION}"
export LDAI_OUTPUT="${APPIMAGE_FILENAME}"
export OUTPUT="${APPIMAGE_FILENAME}"
export LDAI_UPDATE_INFORMATION="${APPIMAGE_UPDATE_INFO}"
export UPDATE_INFORMATION="${APPIMAGE_UPDATE_INFO}"

rm -f "$APPIMAGE_FILENAME" "$ZSYNC_FILENAME"
build_tmp/linuxdeploy --appdir AppDir --output appimage --desktop-file="$APPIMAGE_DESKTOP" --icon-file=word_sys_pdf_editor/img/f-pv1.png

# Fallback rename if linuxdeploy plugin ignored LDAI_OUTPUT
if [ ! -f "$APPIMAGE_FILENAME" ]; then
    GENERATED_APPIMAGE="$(ls word*${LINUXDEPLOY_ARCH}.AppImage 2>/dev/null || ls *.AppImage 2>/dev/null | head -n 1)"
    if [ -f "$GENERATED_APPIMAGE" ]; then
        mv "$GENERATED_APPIMAGE" "$APPIMAGE_FILENAME"
        rm -f "${GENERATED_APPIMAGE}.zsync"
    fi
fi

if [ -f "$APPIMAGE_FILENAME" ]; then
    NEED_ZSYNC_REGEN=0
    if [ ! -f "$ZSYNC_FILENAME" ]; then
        NEED_ZSYNC_REGEN=1
    elif ! LC_ALL=C grep -a -q "^Filename: ${APPIMAGE_FILENAME}\$" "$ZSYNC_FILENAME" \
      || ! LC_ALL=C grep -a -q "^URL: ${APPIMAGE_FILENAME}\$" "$ZSYNC_FILENAME"; then
        NEED_ZSYNC_REGEN=1
    fi
    if [ "$NEED_ZSYNC_REGEN" -eq 1 ]; then
        if command -v zsyncmake >/dev/null 2>&1; then
            echo "--- Generating matching .zsync metadata ($ZSYNC_FILENAME) ---"
            zsyncmake -u "$APPIMAGE_FILENAME" -o "$ZSYNC_FILENAME" "$APPIMAGE_FILENAME"
        elif [ "${CI:-}" = "true" ] || [ "${APPIMAGE_REQUIRE_ZSYNC:-0}" = "1" ]; then
            echo "ERROR: zsyncmake is required to generate $ZSYNC_FILENAME in CI/release builds." >&2
            exit 1
        else
            echo "WARNING: zsyncmake not found; skipping $ZSYNC_FILENAME generation for local build." >&2
        fi
    fi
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
