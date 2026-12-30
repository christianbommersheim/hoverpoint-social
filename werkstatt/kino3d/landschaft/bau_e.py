W='/home/claude/w/v4/';s=open(W+'film.js').read();s=s.replace('window.start=async',open(W+'wort.js').read()+open(W+'e.js').read()+'window.start=async',1);open(W+'film_e.js','w').write(s)
open(W+'index_e.html','w').write(open(W+'index.html').read().replace('film.js','film_e.js'));open(W+'go_e.py','w').write(open(W+'go.py').read().replace('index.html','index_e.html'))
