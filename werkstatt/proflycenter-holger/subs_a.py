from build import *
o1=0;o3=0.03;o4=0.07;o6=17.7;o7=36.0;o8=43.6
s=[
(0.0,1.0,'Ja, Leute,'),(1.0,3.0,f'hoher Besuch im {AM}ProFlyCenter!'),
(3.0,4.6,f'Christian ist hier von {AM}Hoverpoint'),(4.6,6.8,f'oder {AM}Hoverpoint{W} himself'),
(6.8,8.6,'und wir wollen mit der'),(8.6,10.4,f'{AM}Matrice 5T{W} draußen fliegen,'),
(10.4,12.7,'das ist jetzt so die neueste Drohne'),(12.7,14.7,'und die sollst du auf jeden Fall mal kennenlernen.'),
(14.7+o3,16.2+o3,'Ich meine sogar,'),(16.2+o3,17.8+o3,'du hast da die Daten noch gar nicht'),(17.8+o3,19.2+o3,f'im {AM}Hoverpoint{W} eingegeben?'),
(19.2+o3,20.5+o3,'Nein, die Daten sind noch nicht drin.'),
(20.5+o4,22.2+o4,'Das heißt, die bekommst du nachher gleich'),(22.2+o4,24.7+o4,f'und dann ist auch die {AM}Hoverpoint-App'),
(24.7+o4,27.4+o4,f'mit der {AM}Matrice 5T{W} auf dem neuesten Stand.'),
(27.4+o4,28.5+o4,'Wir freuen uns drauf,'),(28.5+o4,30.35,'wir zeigen nachher was vom Flug draußen.'),
(13.3+o6,15.3+o6,'Jetzt sehen wir, wo die Checklisten'),(15.3+o6,18.0+o6,f'bei {AM}Hoverpoint{W} genau hilfreich sind.'),
(0.0+o7,1.4+o7,'… besser die Konturen erkennen,'),(1.4+o7,4.6+o7,f'es gibt verschiedene {AM}Farbpaletten.'),
(5.6+o7,7.4+o7,f'Jetzt sind wir gerade {AM}100 Meter{W} hoch.'),
(0.0+o8,2.4+o8,'Das ist schon echt krass.'),(2.5+o8,6.2+o8,f'Ganz ehrlich, das ist {AM}schon krass.'),
]
t=[(0,4.2,'Title',f'Ich durfte die{{\\N}}{AM}Matrice 5T{W} fliegen.'.replace('{\\N}','\\N')),
   (1.0,6.8,'Lower','Holger Glur · ProFlyCenter')]
make_ass('a.ass',s,t)
