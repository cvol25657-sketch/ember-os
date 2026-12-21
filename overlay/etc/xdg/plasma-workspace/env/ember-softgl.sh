# In virtual machines, 3D acceleration is often missing and OpenGL effects can crash.
# Use software rendering there; real hardware is unaffected.
if systemd-detect-virt --quiet --vm; then
  export KWIN_COMPOSE=N
  export QT_QUICK_BACKEND=software
fi
