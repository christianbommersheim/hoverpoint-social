# Fahrt durch das Objektiv, Zahlen wie in linse.py (ohne Blender)
A1=45/24;SENS=15.;SW=1.25;FOV=62.
def weg(t):
    u=min(1.06,max(0,t/A1));return -3.3+(SENS+3.3)*(.62*u+.38*u*u*u*(u*(u*6-15)+10)) if u<1 else SENS+(u-1)*20
