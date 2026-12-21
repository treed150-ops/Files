import vtk as v
from PIL import Image,ImageDraw,ImageFont
ren=v.vtkRenderer();win=v.vtkRenderWindow();win.SetOffScreenRendering(1);win.AddRenderer(ren)
ren.SetBackground(.96,.946,.913)
ren.AutomaticLightCreationOff()
for pos,power in [((-30,-80,45),.87),((40,25,75),.41),((10,-25,-70),.85)]:
 l=v.vtkLight();l.SetPosition(*pos);l.SetIntensity(power);ren.AddLight(l)
def render(name,parts,pos,scale,z,h=1600):
 win.SetSize(1800,h);ren.RemoveAllViewProps()
 for part in parts.split():
  read=v.vtkSTLReader();read.SetFileName('/tmp/'+part+'.stl')
  norm=v.vtkPolyDataNormals();norm.SetInputConnection(read.GetOutputPort());norm.SetFeatureAngle(20 if part in ["body","lid"] else 55)
  ma=v.vtkPolyDataMapper();ma.SetInputConnection(norm.GetOutputPort())
  ac=v.vtkActor();ac.SetMapper(ma);pr=ac.GetProperty();pr.SetInterpolationToPhong();pr.SetAmbient(.26);pr.SetDiffuse(.74)
  pr.SetColor(*({'ring':(.14,.56,.56),'pin':(.57,.29,.13)}.get(part,(.84,.59,.35))))
  if part=="lid" and name=="Top":
   import numpy as np
   from vtk.util.numpy_support import vtk_to_numpy,numpy_to_vtk
   norm.Update();data=norm.GetOutput();x,y,zz=vtk_to_numpy(data.GetPoints().GetData()).T
   color=np.clip((zz-8.724)/.24,0,1)*.19+.81;color[zz<7]=.34
   data.GetPointData().SetScalars(numpy_to_vtk((color[:,None]*[214,150,89]).astype("uint8"),deep=True))
   ma.SetInputData(data)
  if name in ["Section","Underside"]:pr.SetInterpolationToFlat()
  ren.AddActor(ac)
 c=ren.GetActiveCamera();c.SetPosition(*pos);c.SetFocalPoint(0,0,z);c.SetViewUp(0,1,0) if pos[1]==0 else c.SetViewUp(0,0,1)
 c.ParallelProjectionOn();c.SetParallelScale(scale);ren.ResetCameraClippingRange();win.Render()
 w=v.vtkWindowToImageFilter();w.SetInput(win);w.Update()
 out=v.vtkPNGWriter();out.SetFileName(name+'.png');out.SetInputConnection(w.GetOutputPort());out.Write()
render('Top','lid',(0,0,150),43,5)
render('Underside','lid',(50,-120,-125),41,4)
render('Assembly','lid knob',(45,-135,95),40,6)
render('Section','body pin ring',(0,-150,12),17,12,720)
