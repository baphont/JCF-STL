"""Orthographic, see-through mesh projections with screen-space inspection marks."""
import math
import numpy as np
from PIL import Image, ImageDraw
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QColor, QImage, QPainter
from PySide6.QtWidgets import QWidget

VIEWS = {
    'XZ': ((1,0,0), (0,0,-1)),
    'XY': ((1,0,0), (0,-1,0)),
    'YZ': ((0,1,0), (0,0,-1))
}
RED = '#e33643'
AMBER = '#e3661c'


def marks_for(data, key):
    """Return the indices of the endpoints to mark, one group per finding."""
    values = data[key]
    if key in ('boundary','nonmanifold'):
        return values
    if key == 'junctions':
        return values[:, None]
    return data['faces'][values]


class Projection(QWidget):
    def __init__(self, plane):
        super().__init__()
        self.setMinimumSize(150,160)
        self.plane = plane
        self.mesh = None
        self.image = None
        self.wire = True
        self.setCursor(Qt.OpenHandCursor)
        self.timer = QTimer(self, singleShot=True, interval=80)
        self.timer.timeout.connect(self.refresh)
        self.reset()

    def reset(self):
        self.highlight = None
        self.focus = None
        self.zoom = 1.0
        self.yaw, self.pitch = -0.42, 0.45
        self.pan = np.zeros(2)
        self.refresh()

    def set_data(self, mesh, keys):
        self.mesh = mesh
        self.keys = keys
        self.focus = None
        self.reset()

    def axes(self):
        if self.plane in VIEWS:
            return np.asarray(VIEWS[self.plane], float)
        u, v = self.yaw, self.pitch
        return np.array([[math.cos(u), math.sin(u), 0],
                         [-math.sin(u)*math.sin(v), math.cos(u)*math.sin(v), -math.cos(v)]])

    def resizeEvent(self, event):
        self.timer.start()

    def refresh(self, quick=False):
        self.image = None
        if self.mesh is None or not self.isVisible():
            self.update()
            return
        w, h = self.width(), self.height()
        mesh = self.mesh
        vertices = mesh['vertices']
        axes = self.axes()
        xy = vertices @ axes.T
        center = (xy.max(0)+xy.min(0)) / 2
        span = np.maximum(np.ptp(xy,axis=0),1e-12)
        scale = min((w-44)/span[0],(h-54)/span[1])
        if self.focus is not None:
            idx = self.focus
            center = xy[idx].mean(0)
            self.focus = None
            self.zoom = min(35., max(2.5, min(w,h)*.5/max(np.ptp(xy[idx],axis=0).max()*scale,1)))
            self.pan = ((xy.max(0)+xy.min(0))/2 - center)*scale*self.zoom
            center = (xy.max(0)+xy.min(0))/2
        factor = 1 if quick else 2
        px = (xy-center)*(scale*self.zoom) + [w/2,h/2] + self.pan
        px = np.clip(px*factor,-200000,200000).astype(np.int32)
        canvas = Image.new('RGB',(w*factor,h*factor),'#f5f7f8')
        draw = ImageDraw.Draw(canvas)
        f = mesh['faces']
        edges = mesh['edges']
        if quick:
            edges = edges[::max(1,len(edges)//12000)]
        else:
            face_xy = px[f]
            # All projected triangles form the silhouette, including internal cutouts.
            for row in face_xy.reshape(-1,6).tolist():
                draw.polygon(row,fill='#d3e2e8')
        if self.wire or quick:
            color = '#aec5ce' if not quick else '#9dbac6'
            for row in px[edges].reshape(-1,4).tolist():
                draw.line(row,fill=color,width=1)
        else:
            # Silhouette edges and hard creases in the clean view.
            if 'crease' not in mesh:
                tris = vertices[f]
                normals = np.cross(tris[:,1]-tris[:,0],tris[:,2]-tris[:,0])
                normals /= np.maximum(np.linalg.norm(normals,axis=1)[:,None],1e-18)
                pairs = np.sort(np.column_stack((f.ravel(),np.roll(f,-1,axis=1).ravel())),axis=1)
                _,inverse = np.unique(pairs,axis=0,return_inverse=True)
                mesh['crease'] = normals, inverse.ravel()
            normals,inverse = mesh['crease']
            sides = np.repeat(normals @ np.cross(*axes),3)
            dot_min = np.full(len(edges),2.)
            dot_max = np.full(len(edges),-2.)
            np.minimum.at(dot_min,inverse,sides)
            np.maximum.at(dot_max,inverse,sides)
            show = ((dot_min<=0)&(dot_max>=0)&(dot_max-dot_min>1e-8))|(dot_max-dot_min>.32)
            for row in px[edges[show]].reshape(-1,4).tolist():
                draw.line(row,fill='#7796a4',width=factor)
        for key in self.keys:
            groups = marks_for(mesh,key)
            color = AMBER if key in ('thin','reversed') else RED
            for points in px[groups].reshape(len(groups),groups.shape[1]*2).tolist():
                if len(points)==2:
                    a,b=points
                    draw.ellipse((a-4*factor,b-4*factor,a+4*factor,b+4*factor),fill=color)
                else:
                    draw.line(points+points[:2],fill=color,width=2*factor,joint='curve')
                    if abs(points[0]-points[2])+abs(points[1]-points[3])<factor:
                        a,b=points[:2]
                        draw.ellipse((a-2*factor,b-2*factor,a+2*factor,b+2*factor),fill=color)
        if self.highlight is not None:
            selected = px[self.highlight]
            x,y = selected.mean(axis=0).astype(int)
            radius = 13*factor
            draw.ellipse((x-radius,y-radius,x+radius,y+radius),outline='#7325b9',width=2*factor)
            if len(selected)>1:
                draw.line(selected.tolist()[0]+selected.tolist()[1],fill='#7325b9',width=2*factor)
        if factor>1:
            canvas = canvas.resize((w,h),Image.Resampling.LANCZOS)
        self.image = QImage(canvas.tobytes(),w,h,w*3,QImage.Format_RGB888).copy()
        self.update()

    def showEvent(self,event):
        self.timer.start(1)

    def paintEvent(self,event):
        p=QPainter(self)
        p.fillRect(self.rect(),QColor('#f5f7f8'))
        if self.image:
            p.drawImage(self.rect(),self.image)
        p.end()

    def wheelEvent(self,event):
        old = self.zoom
        self.zoom = max(.25,min(100,old*1.18**(event.angleDelta().y()/120)))
        pos = event.position()
        offset = np.array([pos.x()-self.width()/2,pos.y()-self.height()/2])
        self.pan = offset + (self.pan-offset)*self.zoom/old
        self.refresh(True)
        self.timer.start(100)

    def mouseDoubleClickEvent(self,event):
        self.reset()

    def mousePressEvent(self,event):
        self.last = event.position()
        self.setCursor(Qt.ClosedHandCursor)

    def mouseMoveEvent(self,event):
        if not event.buttons() or not hasattr(self,'last'):
            return
        delta = event.position()-self.last
        self.last = event.position()
        if self.plane=='3D' and event.buttons() & Qt.LeftButton:
            self.yaw -= delta.x()*.009
            self.pitch += delta.y()*.009
        else:
            self.pan += [delta.x(),delta.y()]
        self.refresh(True)

    def mouseReleaseEvent(self,event):
        self.setCursor(Qt.OpenHandCursor)
        self.refresh()
