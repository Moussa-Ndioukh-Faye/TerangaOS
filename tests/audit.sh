journalctl -b --no-pager | grep -iE "rtkit|realtime" | cut -c1-220 | tail -40
echo "== qui"; ps -eo pid,user,cls,rtprio,ni,comm | grep -E "pipewire|wireplumber|rtkit|gnome-shell"
echo "== pw-play par systemd-run"; systemd-run --machine=testeur@.host --user --pipe --wait pw-play /usr/share/sounds/freedesktop/stereo/service-login.oga 2>&1 | tail -3
journalctl --since -8s --no-pager | grep -iE "rtkit|realtime" | cut -c1-220
