import cv2,sys,numpy as np
i=[cv2.imread(f) for f in sys.argv[2:]];h=max(x.shape[0] for x in i);cv2.imwrite(sys.argv[1],np.hstack([cv2.copyMakeBorder(x,0,h-x.shape[0],0,6,cv2.BORDER_CONSTANT) for x in i]))
