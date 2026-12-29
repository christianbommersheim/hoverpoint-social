import json
HP='Hower-Peunt'
# id: (Start, Stimme, Untertitel, gesprochen)
R={
'a':[(.4,'a1','A','Ein Funkloch.'),(2.6,'a2','A','Ein Hochhaus.'),(4.9,'a3','A','Und eine Drohne, die nur nach Hause will.'),(9.3,'a4','A','Lande langsam.',),
(13.0,'a5','D','Nur noch eine kleine Runde um den Block!'),(18.6,'a6','D','Signal weg? Kein Problem, ich finde allein heim!'),
(23.2,'a7','A','Automatische Rückkehr. Er steigt auf seine Rückkehrhöhe: 30 Meter.','Automatische Rückkehr. Er steigt auf seine Rückkehrhöhe: dreißig Meter.'),(28.9,'a8','A','Dann fliegt er geradeaus. Und im Dunkeln erkennen viele Drohnen keine Hindernisse.'),
(35.6,'a9','A','Das Hochhaus: 45 Meter.','Das Hochhaus: fünfundvierzig Meter.'),(38.6,'a10','X','Moment mal! Das war doch vorhin noch nicht da!'),(42.6,'a11','X','Bremsen! Wo sind hier die Bremsen?'),
(47.3,'a12','A','Stopp! Das geht auch ohne Explosion.'),(51.3,'a13','A','Vor dem Start das höchste Hindernis suchen. Dann Reserve drauf.'),(56.4,'a14','A','45 plus 20: 65 Meter.','Fünfundvierzig plus zwanzig: fünfundsechzig Meter.'),
(60.6,'a15','D','Oh! Von hier oben sieht das ja ganz friedlich aus!'),(64.4,'a16','A','Und immer unter 120 Metern bleiben.','Und immer unter hundertzwanzig Metern bleiben.'),(68.0,'a17','D','Gelandet. Ohne einen Kratzer.'),
(72.6,'a18','A','Im Probeflug von Hoverpoint übst du den Funkverlust. Ganz ohne Trümmer.','Im Probeflug von '+HP+' übst du den Funkverlust. Ganz ohne Trümmer.'),(79.4,'a19','A','Und welche Rückkehrhöhe hast du eingestellt?')],
'b':[(.4,'b1','F','Winterpause. Alle sind verreist.'),(3.4,'b2','F','Nur einen haben sie vergessen.'),(6.8,'b3','X','Hallo? Ist da jemand? Niemand?'),(9.9,'b4','D','Sturmfrei!'),(11.4,'b5','F','Allein im Hangar.'),
(15.2,'b6','D','Fernsehen bis Mitternacht! Und keiner schickt mich ans Ladegerät!'),(22.2,'b7','X','Psst! Wer schleicht denn da herum?'),
(25.6,'b8','V','Ich bin Hundert Prozent. Ich lasse Akkus altern!'),(30.0,'b9','L','Und ich bin Null Prozent. Ich mache sie ganz kaputt.'),(35.6,'b10','D','Aber nicht in meinem Hangar!'),
(38.0,'b11','D','Erst die Lichterkette. Dann das Ladegerät. Und jetzt: ganz leise sein.'),(45.0,'b12','V','Hier ist es ja stockdunkel.'),(48.2,'b13','V','He! Meine ganze Ladung!'),
(53.6,'b14','L','Tja. Mir passiert so etwas nicht.'),(57.6,'b15','K','Huch! Das kitzelt ja!'),(61.6,'b16','D','50 Prozent! So bleibt ihr lange fit.','Fünfzig Prozent! So bleibt ihr lange fit.'),
(65.8,'b17','F','Für eine lange Pause lagerst du Akkus bei etwa 40 bis 60 Prozent.','Für eine lange Pause lagerst du Akkus bei etwa vierzig bis sechzig Prozent.'),(70.8,'b18','F','Trocken, frostfrei, und ab und zu nachsehen.'),
(74.6,'b19','F','Im Hangar von Hoverpoint siehst du, welcher Akku zu voll herumliegt.','Im Hangar von '+HP+' siehst du, welcher Akku zu voll herumliegt.'),(80.0,'b20','D','Und? Bei wie viel Prozent liegt dein Akku gerade?')],
'c':[(1.2,'c1','S','Meine Damen und Herren: Der neunzigste Start!'),(6.2,'c2','D','Guten Abend, Sir Kopter! Es ist angerichtet.'),(11.2,'c3','D','Dieselbe Checkliste wie beim letzten Start?'),(14.6,'c4','G','Dieselbe Checkliste wie bei jedem Start.'),
(19.6,'c5','D','Erster Gang: der Akku. Voll und fest eingerastet.'),(25.2,'c6','X','Huch! Zieht es hier?'),(29.2,'c7','D','Zweiter Gang: die Propeller. Ohne Kerben, ohne Risse.'),(35.8,'c8','X','Schon wieder!'),
(39.0,'c9','D','Dritter Gang: der Luftraum. Alle Zonen geprüft.'),(45.0,'c10','X','Wer macht denn da immer das Fenster auf?'),(50.2,'c11','D','Und zum Nachtisch: das Wetter.'),(54.6,'c12','D','Festhalten! Jetzt kommt es!'),(58.6,'c13','X','Nanu? Gar kein Wind?'),
(65.6,'c14','G','Böen bis sechzig. Stand auf der Karte.'),(69.6,'c15','D','Nächstes Mal serviere ich das Wetter zuerst.'),
(73.4,'c16','S','Die Checkliste für vor dem Flug gibt es in Hoverpoint. Kostenlos!','Die Checkliste für vor dem Flug gibt es in '+HP+'. Kostenlos!'),(79.6,'c17','D','Und welchen Punkt überspringst du immer?')],
'd':[(.5,'d1','D','Der Sonnenuntergang ist serviert!'),(3.4,'d2','G','Vorzüglich. Und die Speicherkarte?'),(7.2,'d3','X','Oh! Die steckt … im Laptop. Zu Hause.','Oh! Die steckt, im Läpptopp. Zu Hause.'),
(12.4,'d4','K','Hallo? Sie haben mich vergessen! Schon wieder!'),(17.0,'d5','V','Keiner da? Dann los!'),(19.6,'d6','L','Schau mal, eine Karte. Ganz allein.'),
(24.0,'d7','A','Lande langsam. Allein. Zum neunzigsten Start.'),(30.0,'d8','A','Noch zehn Minuten bis Sonnenuntergang.'),(33.4,'d9','A','Eine Karte. Eine Chance.'),(37.0,'d10','D','Halte durch, kleine Karte! Ich komme!'),
(43.4,'d11','K','Hilfe! Einbrecher!'),(46.0,'d12','D','Guten Abend, die Herren. Es ist angerichtet!'),(50.6,'d13','V','Wer hat das Fenster aufgemacht?'),(54.0,'d14','K','Mein Held!'),
(56.6,'d15','A','Noch drei Minuten.'),(62.0,'d16','X','So! Alle lächeln! Drei, zwei … oh. Sonne weg.','So! Alle lächeln! Drei, zwei, oh! Sonne weg.'),(68.0,'d17','D','Dieselbe Karte vergessen wie letztes Mal?'),(71.2,'d18','G','Dieselbe Karte wie jedes Mal.'),
(75.4,'d19','F','Pack eine Ersatzkarte ein. Und setz sie auf deine Checkliste.'),(80.6,'d20','D','Na, wem ist das auch schon passiert?')]}
json.dump({x[1]:list(x[2:]) for r in R.values() for x in r},open('lines.json','w'),ensure_ascii=False)
json.dump({k:[[x[0],x[1],x[2],x[3]] for x in r] for k,r in R.items()},open('script.json','w'),ensure_ascii=False)
