s=open('film2.js').read();z=open('z.js').read();i=s.index("window.start=async");open('film3.js','w').write(s[:i]+z+"\n"+s[i:])
