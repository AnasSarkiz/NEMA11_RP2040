"""Linear-elastic check of the lid: 20 N pushing up on the USB blocks (cable pulled or levered), with and without the M2 screw. PA12 nylon."""
import gmsh,numpy as np,sys,time
from enclosure import *
from skfem import *; from skfem.models.elasticity import linear_elasticity,lame_parameters
from skfem.helpers import sym_grad,trace
import pypardiso
E,nu=1700.,.39; P=20.
cq.exporters.export(lid,'lid.step')
gmsh.initialize(); gmsh.option.setNumber('General.Terminal',0); gmsh.model.occ.importShapes('lid.step'); gmsh.model.occ.synchronize()
gmsh.option.setNumber('Mesh.MeshSizeMax',float(sys.argv[1])); gmsh.option.setNumber('Mesh.MeshSizeMin',.25); gmsh.option.setNumber('Mesh.MeshSizeFromCurvature',10); gmsh.option.setNumber('Mesh.Algorithm3D',10); gmsh.model.mesh.generate(3); gmsh.model.mesh.optimize('Netgen')
t,c,_=gmsh.model.mesh.getNodes(); X=c.reshape(-1,3); ix={k:i for i,k in enumerate(t)}; _,en=gmsh.model.mesh.getElementsByType(4); T=np.array([ix[k] for k in en]).reshape(-1,4); u,T=np.unique(T,return_inverse=True); m=MeshTet(X[u].T,T.reshape(-1,4).T); gmsh.finalize()
ib=Basis(m,ElementVector(ElementTetP2())); print('nodes',ib.N//3,'tets',m.nelements)
K=linear_elasticity(*lame_parameters(E,nu)).assemble(ib)
fm=m.p[:,m.facets].mean(1); bf=m.boundary_facets(); B=fm[:,bf]; n=np.cross((m.p[:,m.facets[1,bf]]-m.p[:,m.facets[0,bf]]).T,(m.p[:,m.facets[2,bf]]-m.p[:,m.facets[0,bf]]).T); nz=abs(n[:,2])/np.linalg.norm(n,axis=1)
sel=lambda q:bf[q]
usbf=sel((nz>.99)&(abs(B[2]-(UT-RIB))<.02)&(B[1]>6)); rear=sel((nz>.99)&(abs(B[2]-STEP)<.02)&(B[1]<-8.7)); head=sel((nz>.99)&(abs(B[2]-HS)<.02)&(np.hypot(B[0]-XS,B[1]-YS)<1.95))
tab=sel((nz>.99)&(abs(B[2]-4.37)<.02)&(abs(B[0])>12.6)&(B[1]>6.8)&(B[1]<8))
fb=FacetBasis(m,ElementVector(ElementTetP2()),facets=usbf); A=float(Functional(lambda w:1+0*w.x[0]).assemble(fb)); 
f=LinearForm(lambda v,w:P/A*v.value[2]).assemble(fb); print('areas: usb ribs %.2f'%A,'facets rear/tab/head',len(rear),len(tab),len(head))
def solve(case):
  D=[ib.get_dofs(rear).all()]
  D.append(ib.get_dofs(tab).all(['u^3']))
  if case=='screw': D.append(ib.get_dofs(head).all())
  if case=='screw only': D[1]=ib.get_dofs(head).all()
  D=np.unique(np.concatenate(D)); I=np.setdiff1d(np.arange(ib.N),D); x=np.zeros(ib.N); x[I]=pypardiso.spsolve(K[I][:,I].tocsr(),f[I]); 
  lam,mu=lame_parameters(E,nu); w=ib.interpolate(x); e=sym_grad(w); s=2*mu*e.value if hasattr(e,'value') else 2*mu*e; tr=trace(e)
  s=np.array(s); 
  for i in range(3): s[i,i]+=lam*tr
  vm=np.sqrt(.5*((s[0,0]-s[1,1])**2+(s[1,1]-s[2,2])**2+(s[2,2]-s[0,0])**2+6*(s[0,1]**2+s[1,2]**2+s[0,2]**2))).mean(1)
  R=K@x-f; rz=lambda q:float(R[ib.get_dofs(q).all(['u^3'])].sum()); uz=x[ib.nodal_dofs[2]]; edge=(m.p[1]>12)&(m.p[2]>12); ce=m.p[:,m.t].mean(1)
  top=np.argsort(vm)[-3:]; vol=np.sort(vm)[::-1]
  print(f'{case:11s} USB edge rises {uz[edge].max():.4f} mm, USB blocks {uz[(m.p[1]>6.6)&(abs(m.p[2]-(UT-RIB))<.02)].max():.4f} mm | stress max {vm.max():.1f} MPa, 99.9% {np.percentile(vm,99.9):.1f} | load on tabs {-rz(tab):.1f} N, screw {-rz(head):.1f} N, rear {-rz(rear):.1f} N | worst at',np.round(ce[:,vm.argmax()],1).tolist())
  return x,vm
out={}
for c in('tabs only','screw','screw only'): out[c]=solve(c)
np.savez('fea.npz',p=m.p,t=m.t,**{'u_'+k.replace(' ','_'):v[0][ib.nodal_dofs] for k,v in out.items()},**{'s_'+k.replace(' ','_'):v[1] for k,v in out.items()})
