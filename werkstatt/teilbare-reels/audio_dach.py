# Ton für dach.html (Business-Reel „Dach messen ohne Leiter?“). Klangbausteine
# und Groove aus audio_uhr.py, Schnitte = Szenenwechsel, Klicks = Fotos und Maße.
src=open('audio_uhr.py').read();i=src.index('\nCH=[[');exec(src[:i])
def fx(b):
    for k in range(0,70,5):add(b,popp(900),6.3+k/69*6.2,.16,.4 if k%2 else -.4)      # Auslöser, leise
    for t in(19.5,20.2,27.6,28.0):add(b,popp(620),t,.45)
    arp(b,[74,78,81,86],28.6,.3)                                                      # Auflösung
reel('dach',43,[6,13,19,25,33,38.5],[[59,62,66,71],[55,59,62,67],[62,66,69,74],[57,61,64,69]],124,[],[],{'f':fx,'t':[28.6]})
