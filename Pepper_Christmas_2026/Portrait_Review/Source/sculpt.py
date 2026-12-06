"""Create a continuous support-free solid from the relief height field."""
from math import pi
import numpy as np
import shapely as s
import manifold3d as m
from mesh_tools import planar, stroke, union


def solid_from_grid(x,y,height):
    xy = np.column_stack((x.ravel(),y.ravel()))
    vertices = np.vstack((np.column_stack((xy,height.ravel())),
                          np.column_stack((xy,np.full(len(xy),2.0)))))
    ny,nx = x.shape
    a = np.arange(nx*ny).reshape(ny,nx)[:-1,:-1].ravel()
    top = np.vstack((np.column_stack((a,a+1,a+nx+1)),
                     np.column_stack((a,a+nx+1,a+nx))))
    ring = np.concatenate((np.arange(nx-1),np.arange(nx-1,nx*ny-1,nx),
                           np.arange(nx*ny-1,nx*(ny-1),-1),np.arange(nx*(ny-1),0,-nx)))
    b = np.roll(ring,-1)
    n = len(xy)
    faces = np.vstack((top,top[:,::-1]+n,
                       np.column_stack((ring,b+n,b)),np.column_stack((ring,ring+n,b+n))))
    solid = m.Manifold(m.Mesh64(vertices.astype(np.float64),faces.astype(np.uint64)))
    if solid.status() != m.Error.NoError:
        raise ValueError(solid.status())
    return solid


class Grid:
    def __init__(self,left,bottom,right,top,spacing):
        self.x,self.y = np.meshgrid(np.linspace(left,right,round((right-left)/spacing)+1),
                                    np.linspace(bottom,top,round((top-bottom)/spacing)+1))
        self.points = s.points(self.x,self.y)

    def inside(self, form):
        return s.contains_xy(planar(form),self.x,self.y)

    def distance(self, form):
        geometry = planar(form)
        return s.distance(self.points,geometry.boundary)*s.contains_xy(geometry,self.x,self.y)

    def roll(self, form, width):
        d = self.distance(form)
        return np.sin(np.clip(d/width,0,1)*pi/2)

    def bump(self,x,y,sx,sy,rise):
        return rise*np.exp(-(((self.x-x)/sx)**2+((self.y-y)/sy)**2))

    def solid(self,height):
        return solid_from_grid(self.x,self.y,height)


def portrait_field(p):
    g = Grid(-39,-26,39,42,.24)
    x,y = g.x,g.y
    bump,roll = g.bump,g.roll

    # A single continuous Z surface distributes the crown, orbital depressions,
    # muzzle bridge, malar planes and lower mandible across the same relief.
    crown = roll(p['skull'],7)*(
        .71+bump(-.9,31.7,22,15,.76)+bump(-11.2,12.25,7.40,10.5,.48)
        +bump(11.3,11.2,7.8,10.8,.51)+bump(-3.0,-9.8,8.7,5.6,.23))
    bridge_x = -2.6+.072*(y-1)
    bridge_width = 4.1+4.35*np.exp(-((y-3.4)/13.6)**2)
    bridge = np.exp(-((x-bridge_x)/bridge_width)**2-((y-7.0)/19.2)**2)
    muzzle = (1.05*bridge+bump(-7.5,-2.9,4.7,7.0,.61)+bump(3.0,-3.45,4.4,7.3,.53))
    muzzle *= roll(p['skull'],3.2)
    skull = 2.88+crown+muzzle

    # Recessed sockets wrap around the small eyeballs. Broad malar and
    # supraorbital contours blend into the forehead and side of the muzzle.
    for cx,cy,lid,_ in p['eyes']:
        socket = bump(cx,cy-.08,5.25,4.65,.54)
        brow = bump(cx+.6,cy+3.25,5.45,2.2,.40)
        lid_lift = roll(lid,1.8)*.46
        lid_rim = .24*roll(lid-lid.offset(-.88),.39)
        skull += brow-socket+lid_lift+lid_rim

    # Rolled cartilage at the ear roots gives way to thin drooping tips.
    left_fold = stroke(2.2,(-18.8,37.64),((-23.55,34.78),(-25.4,28.8),(-26.15,21.54)),
                       ((-26.8,17.3),(-27.65,14.58),(-29.45,13.05)))
    right_fold = stroke(2.45,(19.9,37.65),((23.6,35.5),(26.2,30.2),(26.93,24.9)),
                        ((27.83,18.9),(27.15,14.34),(29.45,10.0)))
    left = 2.79+roll(p['ear_left'],4.7)*(.64+bump(-24,32.8,8.0,11.0,.70))
    right = 2.79+roll(p['ear_right'],5.2)*(.66+bump(25,32.8,9.0,12.0,.72))
    left -= .21*roll(left_fold,.94)
    right -= .24*roll(right_fold,1.02)
    ears = np.maximum(left,right)
    # Use a smooth maximum at the ear roots and breast junction.
    chest = 2.83+roll(p['chest'],4.7)*(.55+bump(.4,-13,12,10,.30))
    fuse = lambda a,b,k: np.maximum(a,b)+np.maximum(k-np.abs(a-b),0)**2/(4*k)
    face = np.where(g.inside(p['skull']),skull,2.75)
    face = fuse(face,ears,.16)
    face = fuse(face,chest,.15)

    lip = roll(p['mouth'],.44)
    face -= .17*lip
    face += .14*bump(-2.4,-12.95,6.6,1.7,1.0)
    # Broad nose leather with full ala, two pockets and a tiny midline crease.
    nose = roll(p['nose'],2.2)*(.49+bump(-2.75,-1.88,5.0,2.73,.42))
    nose -= sum(.47*roll(n,.48) for n in p['nostrils'])
    face += nose

    # Directional broad fur ridges are geometry. Their wavelength increases
    # down the muzzle and follows the spreading hair direction on the breast.
    coat_domain = p['dog']-union(p['nose'].offset(.45),p['mouth'].offset(.38),
                                  *(eye[2].offset(.40) for eye in p['eyes']))
    stream = x+.053*y*x/(1+np.abs(x)/19)+.51*np.sin(y/4.8)
    envelope = .45+.28*np.sin(.48*x+.71*y)**2+.24*np.cos(.58*x-.31*y)**2
    fur = envelope*(
        .044*np.sin(2*pi*(stream/1.13+.078*y))+
        .037*np.sin(2*pi*(stream/1.69-.12*y+.22*np.sin(x/2.8)))+
        .020*np.sin(2*pi*(.48*x-.34*y))
    )
    face += fur*roll(coat_domain,2.4)
    height = face

    # Four toe ridges per paw. The troughs fade toward the wrist.
    for cx,cy,angle,form,_,grooves in p['paws']:
        t = np.deg2rad(angle)
        u = (x-cx)*np.cos(t)+(y-cy)*np.sin(t)
        v = -(x-cx)*np.sin(t)+(y-cy)*np.cos(t)
        toes = sum(.51*np.exp(-((u-a)/1.45)**2-((v-b)/3.52)**2)
                   for a,b in [(-4.85,-2.9),(-2.53,-3.65),(.55,-4.13),(4.12,-3.48)])
        palm = 3.62+roll(form,2.45)*(.64+toes+.27*np.exp(-(u/5.5)**2-((v-1)/4.6)**2))
        palm -= .20*roll(grooves,.46)
        palm += .048*np.sin(2*pi*(.85*u+.19*v))*roll(form,1.25)
        height = np.where(g.inside(form),palm,height)

    # Set the highest point to the original 5.5 mm limit without flattening it.
    support = 2.40
    height = support+(height-support)*((5.5-support)/float(height.max()-support))
    return g.solid(height)


def bow_field(bow,knot):
    g = Grid(-34,29,34,57,.23)
    x,y = g.x,g.y
    u = np.abs(x)
    # Ribbon channels converge into the knot. Each curve follows the path of
    # the cloth, with roll-over at the rim and a hollow in the upper loop.
    t = np.clip(u/30,0,1)
    roll = g.roll(bow,2.1)
    fold_center = 47.1+14.0*t-10.9*t*t
    upper = .75*np.exp(-((y-fold_center-1.8)/2.12)**2)
    hollow = -.44*np.exp(-((y-fold_center+.4)/1.13)**2)
    lower = .40*np.exp(-((y-fold_center+2.3)/1.42)**2)
    tail_axis = 45.4-.25*u-.012*u*u
    tails = .47*np.exp(-((y-tail_axis)/1.05)**2)
    knot_fold = .88*g.roll(knot,1.8)+.12*np.sin(2.15*x-.48*y)*g.roll(knot,1.2)
    height = 2.79+roll*(.61+upper+hollow+lower+tails)+knot_fold
    return g.solid(height)


def tree_field(grove,caps,ridges,flakes,rim):
    g = Grid(-47,-40,47,21,.27)
    # Snow caps and branches use rolled profiles, with separate relief for
    # each curved branch. Keep the white plaque flat under its lettering.
    foliage = 2.65+.66*g.roll(grove,2.13)+.48*g.roll(ridges,.68)
    snow = 3.04+.91*g.roll(caps,.78)
    ornament = 3.19+1.14*g.roll(flakes,.62)
    border = 3.17+.45*g.roll(rim,.64)
    height = np.where(g.inside(caps),snow,foliage)
    height = np.where(g.inside(flakes),ornament,height)
    height = np.where(g.inside(rim),border,height)
    return g.solid(height)
