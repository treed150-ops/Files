from views import *
from build import p,mesh
def base(h):return plain(h)+pair(catch(True),h-eng)
cap=(shell(W,12,lidfit)^block(250,250,4))+skin(W,(2.4,-wall),(4,-wall))+skin(W,(3.2,0),(9,0))+pair(rail(True))
