"""Orthographic, per-pixel depth renderer for actual wand CAD meshes."""
import math
import numpy as np
from matplotlib.colors import to_rgb

def tessellate(shape, tolerance=.12):
    vertices, faces = shape.tessellate(tolerance, .2)
    return np.array([[p.X,p.Y,p.Z] for p in vertices]), np.array(faces)

def render(ax, objects, xlim, ylim, angle=0, width=1800):
    """objects: (vertices, faces, color) triples in assembly coordinates."""
    height=max(160, int(width*(ylim[1]-ylim[0])/(xlim[1]-xlim[0])))
    image=np.zeros((height,width,3))+np.array(to_rgb('#f4efe6'))
    db=np.full((height,width),-np.inf)
    for original,faces,color in objects:
        v=original.copy();a=math.radians(angle);xx=v[:,0].copy()
        v[:,0]=xx*math.cos(a)-v[:,1]*math.sin(a)
        v[:,1]=xx*math.sin(a)+v[:,1]*math.cos(a)
        xy=np.column_stack((v[:,2]+.18*v[:,1],v[:,0]+.3*v[:,1]))
        depth=v[:,1]-.3*v[:,0]-.18*v[:,2]
        tris=v[faces];norm=np.cross(tris[:,1]-tris[:,0],tris[:,2]-tris[:,0]);vn=np.zeros_like(v)
        for col in range(3):np.add.at(vn,faces[:,col],norm)
        vn/=np.maximum(1e-10,np.linalg.norm(vn,axis=1))[:,None]
        light=.46+.54*np.maximum(0,vn[faces].mean(axis=1)@np.array([-.25,.85,.42]))
        colors=np.array(to_rgb(color))*light[:,None]
        for pts,ds,co in zip(xy[faces],depth[faces],colors):
            p=pts.copy();p[:,0]=(p[:,0]-xlim[0])/(xlim[1]-xlim[0])*(width-1)
            p[:,1]=(p[:,1]-ylim[0])/(ylim[1]-ylim[0])*(height-1)
            x0=max(0,int(np.floor(p[:,0].min())));x1=min(width-1,int(np.ceil(p[:,0].max())))
            y0=max(0,int(np.floor(p[:,1].min())));y1=min(height-1,int(np.ceil(p[:,1].max())))
            if x1<x0 or y1<y0:continue
            a,c,d=p;den=(c[1]-d[1])*(a[0]-d[0])+(d[0]-c[0])*(a[1]-d[1])
            if abs(den)<1e-9:continue
            yy,xx=np.mgrid[y0:y1+1,x0:x1+1]
            w0=((c[1]-d[1])*(xx-d[0])+(d[0]-c[0])*(yy-d[1]))/den
            w1=((d[1]-a[1])*(xx-d[0])+(a[0]-d[0])*(yy-d[1]))/den
            w2=1-w0-w1;val=w0*ds[0]+w1*ds[1]+w2*ds[2]
            sub=db[y0:y1+1,x0:x1+1]
            mask=(w0>=-1e-6)&(w1>=-1e-6)&(w2>=-1e-6)&(val>sub)
            sub[mask]=val[mask];image[y0:y1+1,x0:x1+1][mask]=co
    ax.imshow(image,origin='lower',extent=(*xlim,*ylim));ax.axis('off');ax.set_aspect('equal')
