import sys; sys.argv=['x']
exec(open('/home/claude/layouts.py').read().split("def sw(m,steps)")[0])
from shapely.geometry import Polygon,Point
from shapely.ops import unary_union
import numpy as np
for st in S:
    for k,h in(('t75',75),('m120',120),('ipad',36),('bend',38),('big',0),('roots',0)):
        m=X[st,k]; b=m.bounding_box(); best=(99,0)
        for z in np.arange(b[2]+.5,b[5],.5):
            ps=m.slice(z).to_polygons(); d=min((np.hypot(*np.asarray(p).T).min() for p in ps),default=99)
            # distance from the axis to segments
            q=min((Polygon(p).exterior.distance(Point(0,0)) for p in ps),default=99)
            if q<best[0]: best=(q,z)
        print(st,k,'narrowest radius',round(best[0],2),'at',best[1])
