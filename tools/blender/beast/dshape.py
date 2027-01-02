import numpy as np
from lib import ss
# the change of shape the deer's head went through on Dec 30 (deerfix.py)
LK=.62;UP=.165;SCL=.93;b0=np.array([0,.93,.24]);b1=np.array([0,1.1457,.494]);dn=(b1-b0);dl=np.linalg.norm(dn);dn/=dl
def headshape(P):
    x,y,z=P.T;a=((P-b0)@dn)/dl;w=ss(.05,1.0,a)*(y>.80);hd=ss(.9,1.15,a)*(y>.88);Q=b1+(P-b1)*(1-.12*hd[:,None]);Q=Q+w[:,None]*np.array([0,.125,-.015]);Q[:,1]=np.where(y<LK,y*(1+UP/LK),Q[:,1]+UP);return Q*SCL
