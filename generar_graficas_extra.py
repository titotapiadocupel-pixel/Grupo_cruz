import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D  # noqa: F401
from pathlib import Path

OUT = Path('static/img/visual_lab')
OUT.mkdir(parents=True, exist_ok=True)
GRAF = Path('static/img/graficas')
GRAF.mkdir(parents=True, exist_ok=True)

def save(fig, path):
    fig.tight_layout()
    fig.savefig(path, dpi=170, bbox_inches='tight')
    plt.close(fig)

# 1. saddle surface
x = np.linspace(-3, 3, 90); y = np.linspace(-3, 3, 90)
X, Y = np.meshgrid(x, y); Z = X**2 - Y**2
fig = plt.figure(figsize=(8, 5)); ax = fig.add_subplot(111, projection='3d')
ax.plot_surface(X, Y, Z, cmap='coolwarm', alpha=0.9, linewidth=0)
ax.set_title('Superficie tipo silla: z = x² - y²')
ax.set_xlabel('x'); ax.set_ylabel('y'); ax.set_zlabel('z')
save(fig, OUT/'superficie_silla.png')

# 2. potential surface exact
Z = X**2*Y + 3*X + 2*Y**2
fig = plt.figure(figsize=(8, 5)); ax = fig.add_subplot(111, projection='3d')
ax.plot_surface(X, Y, Z, cmap='viridis', alpha=0.9, linewidth=0)
ax.contour(X, Y, Z, zdir='z', offset=np.min(Z)-6, cmap='viridis')
ax.set_title('Función potencial F(x,y)')
ax.set_xlabel('x'); ax.set_ylabel('y'); ax.set_zlabel('F')
save(fig, OUT/'superficie_potencial_exacta.png')

# 3. Gaussian heat surface
Z = np.exp(-(X**2 + Y**2))
fig = plt.figure(figsize=(8, 5)); ax = fig.add_subplot(111, projection='3d')
ax.plot_surface(X, Y, Z, cmap='plasma', linewidth=0)
ax.set_title('Distribución de temperatura: u(x,y)')
ax.set_xlabel('x'); ax.set_ylabel('y'); ax.set_zlabel('u')
save(fig, OUT/'superficie_calor_3d.png')

# 4. Direction field logistic
xv = np.linspace(0, 10, 22); yv = np.linspace(0, 12, 22)
Xv, Yv = np.meshgrid(xv, yv); r=0.7; K=10
U = np.ones_like(Xv); V = r*Yv*(1-Yv/K); L=np.sqrt(U**2+V**2); U/=L; V/=L
fig, ax=plt.subplots(figsize=(8,5)); ax.quiver(Xv,Yv,U,V,angles='xy')
for y0 in [1,3,7,11]:
    tt=np.linspace(0,10,200); yy=K/(1+(K-y0)/y0*np.exp(-r*tt)); ax.plot(tt,yy,linewidth=2)
ax.set_title("Campo de direcciones: y' = r y(1-y/K)")
ax.set_xlabel('t'); ax.set_ylabel('y'); ax.set_ylim(0,12); ax.grid(True, alpha=.25)
save(fig, OUT/'campo_logistico.png')

# 5. Euler vs exact
h=0.5; tt=np.arange(0,10+h,h); y_e=[10]
for i in range(len(tt)-1): y_e.append(y_e[-1]+h*(-0.3*y_e[-1]))
tfine=np.linspace(0,10,200); y_exact=10*np.exp(-0.3*tfine)
fig, ax=plt.subplots(figsize=(8,5)); ax.plot(tfine,y_exact,label='Solución exacta'); ax.plot(tt,y_e,'o--',label='Euler')
ax.set_title('Comparación: método de Euler vs solución exacta')
ax.set_xlabel('t'); ax.set_ylabel('y(t)'); ax.legend(); ax.grid(True,alpha=.25)
save(fig, OUT/'euler_vs_exacta.png')

# 6. phase portrait linear system
xv=np.linspace(-3,3,22); yv=np.linspace(-3,3,22); Xv,Yv=np.meshgrid(xv,yv)
U=Yv; V=-Xv-0.25*Yv; L=np.sqrt(U**2+V**2); U/=L; V/=L
fig, ax=plt.subplots(figsize=(8,5)); ax.quiver(Xv,Yv,U,V,angles='xy')
for a in np.linspace(0.5,2.5,4):
    theta=np.linspace(0,8*np.pi,600); rr=a*np.exp(-0.02*theta); ax.plot(rr*np.cos(theta), rr*np.sin(theta))
ax.set_title('Retrato de fase: sistema masa-resorte amortiguado')
ax.set_xlabel('x'); ax.set_ylabel('v'); ax.grid(True,alpha=.25); ax.set_aspect('equal')
save(fig, OUT/'retrato_fase_amortiguado.png')

# 7. solution family exponential
fig, ax=plt.subplots(figsize=(8,5)); t=np.linspace(0,10,200)
for y0 in [2,5,8,12]: ax.plot(t,y0*np.exp(-0.25*t),label=f'y0={y0}')
ax.set_title('Familia de soluciones: y = C e^{-kt}')
ax.set_xlabel('t'); ax.set_ylabel('y(t)'); ax.legend(); ax.grid(True,alpha=.25)
save(fig, OUT/'familia_decaimiento.png')

# 8. contour + gradient field
x=np.linspace(-3,3,80); y=np.linspace(-3,3,80); X,Y=np.meshgrid(x,y); F=X**2+Y**2+X*Y
Fx=2*X+Y; Fy=2*Y+X
fig, ax=plt.subplots(figsize=(8,5)); cs=ax.contour(X,Y,F,levels=14); ax.clabel(cs, fontsize=7)
ax.quiver(X[::6,::6],Y[::6,::6],Fx[::6,::6],Fy[::6,::6],alpha=.55)
ax.set_title('Curvas de nivel y campo gradiente')
ax.set_xlabel('x'); ax.set_ylabel('y'); ax.set_aspect('equal')
save(fig, OUT/'curvas_gradiente.png')

# 9. barometric formula detailed
h=np.linspace(0,12,300); P=np.exp(-0.12*h)*100
fig, ax=plt.subplots(figsize=(8,5)); ax.plot(h,P,linewidth=3); ax.fill_between(h,P,alpha=.15)
ax.set_title('Modelo barométrico: presión vs altura')
ax.set_xlabel('Altura h (km)'); ax.set_ylabel('Presión relativa (%)'); ax.grid(True,alpha=.25)
save(fig, GRAF/'grafica_presion_barometrica.png')

# 10. damped oscillator
fig, ax=plt.subplots(figsize=(8,5)); t=np.linspace(0,20,500); y=np.exp(-0.08*t)*np.cos(2.2*t)
ax.plot(t,y,linewidth=2); ax.axhline(0,linewidth=1)
ax.set_title('Oscilador amortiguado')
ax.set_xlabel('t'); ax.set_ylabel('x(t)'); ax.grid(True,alpha=.25)
save(fig, GRAF/'grafica_oscilador_amortiguado.png')

# 11. heatmap temperature 2D
x=np.linspace(-3,3,150); y=np.linspace(-3,3,150); X,Y=np.meshgrid(x,y); U=np.exp(-((X-1)**2+Y**2))*1.2 + 0.7*np.exp(-((X+1.1)**2+(Y-0.5)**2)*1.5)
fig, ax=plt.subplots(figsize=(8,5)); im=ax.imshow(U,extent=[-3,3,-3,3],origin='lower',aspect='auto'); fig.colorbar(im,ax=ax,label='temperatura')
ax.set_title('Mapa de calor 2D')
ax.set_xlabel('x'); ax.set_ylabel('y')
save(fig, GRAF/'grafica_mapa_calor.png')

# 12. exact/non-exact comparison field
x=np.linspace(-2,2,20); y=np.linspace(-2,2,20); X,Y=np.meshgrid(x,y); M=Y; N=2*X; L=np.sqrt(M**2+N**2)+1e-9
fig, ax=plt.subplots(figsize=(8,5)); ax.quiver(X,Y,M/L,N/L); ax.set_title('Campo diferencial M=y, N=2x')
ax.set_xlabel('x'); ax.set_ylabel('y'); ax.set_aspect('equal'); ax.grid(True,alpha=.25)
save(fig, GRAF/'grafica_campo_no_exacta_detallado.png')
