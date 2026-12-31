FROM python:3.13-slim-bookworm
RUN apt-get update && apt-get install -y --no-install-recommends libgl1 libegl1 libgomp1 libsm6 libice6 libx11-6 libxext6 libxrender1 libxi6 libxfixes3 libxxf86vm1 libxkbcommon0 ffmpeg && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir bpy==5.3.1 numpy opencv-python-headless
WORKDIR /home/claude/ph
COPY hol.py .
RUN python3 hol.py hdri hilly_terrain_01 8k && python3 hol.py model grass_medium_01 2k && python3 hol.py model grass_medium_02 2k && python3 hol.py model dandelion_01 2k
COPY werkstatt /home/claude/hoverpoint-social/werkstatt
COPY uhr /home/claude/uhr
COPY lauf.py /home/claude/uhr/lauf.py
RUN cp /home/claude/uhr/fern.png /tmp/fern.png
WORKDIR /home/claude/uhr
ENV GPU=1 ZIEL=/daten
CMD ["python3","lauf.py"]
