# Chromium mit Nvidia-Karte einrichten (im Container). Aufruf im Auftrag: bash /home/claude/browser/browser.sh && python3 go.py …
set -e
apt-get update -qq; apt-get install -y -qq libatomic1 libegl1 libgles2 libvulkan1 libglvnd0 >/dev/null
pip install -q playwright 2>&1 | tail -1; playwright install --with-deps chromium 2>&1 | tail -2
export LD_LIBRARY_PATH=/usr/local/nvidia/lib64:$LD_LIBRARY_PATH; L=/usr/local/nvidia/lib64
mkdir -p /usr/share/glvnd/egl_vendor.d /etc/vulkan/icd.d
echo '{"file_format_version":"1.0.0","ICD":{"library_path":"libEGL_nvidia.so.0"}}' > /usr/share/glvnd/egl_vendor.d/10_nvidia.json
echo '{"file_format_version":"1.0.0","ICD":{"library_path":"libGLX_nvidia.so.0","api_version":"1.3.0"}}' > /etc/vulkan/icd.d/nvidia_icd.json
