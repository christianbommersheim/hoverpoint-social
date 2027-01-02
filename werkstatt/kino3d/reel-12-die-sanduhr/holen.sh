# Vorlagen von Poly Haven (CC0)
pip install -q --break-system-packages scikit-image
mkdir -p /home/claude/ph; cd /home/claude/ph
for a in "hdri old_hall ${HD:-8k}" "tex dark_wood ${AUFL:-4k}" "model wooden_stool_01 ${AUFL:-4k}" "model Lantern_01 ${AUFL:-4k}"; do python3 hol.py $a & done; wait
