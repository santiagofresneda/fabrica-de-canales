# Short 3D completo (formato principal): cada número es una frase de tiempos.json y su lista son los planos de esa frase.
# Imágenes en ../img/: fondos y escenas .jpg, poses recortadas p_*.png. Guion: 93 ciclistas y el efecto del viaje de regreso.
import sys; sys.path.insert(0,'..')
from motor3d import *
formato(True); W,H=1080,1920; X=540
gr=dict(cab=(.51,.56,.07),vivo=.6); ca=dict(cab=(.51,.35,.15)); fe=dict(cab=(.51,.27,.16)); de=dict(cab=(.51,.33,.17)); co=dict(cab=(.52,.34,.2)); bf=dict(cab=(.5,.5,.01),vivo=0)
P={
0:[(1.2,con(E_('grupo',z=(1.0,1.3),c=((.5,.5),(.5,.58)),**gr),cf('93','estudiantes',X,300))),con(F_('bifurca',z=(1.1,1.3)),lambda fr,t,D: bici(fr,t,D,-.1,1.0,.68,.34)),con(E_('grupo~',z=(1.7,1.9),c=((.5,.58),(.5,.58)),**gr),tx('¿¡QUÉ!?',X,290,190,RO))],
1:[con(F_('camino',z=(1.0,1.1)),lambda fr,t,D: bici(fr,t,D,.1,.9,.68,.34))],
2:[con(F_('camino',z=(1.2,1.1)),lambda fr,t,D: bici(fr,t,D,.1,.9,.68,.34,True))],
3:[E_('feliz',z=(1.0,1.2),c=((.51,.5),(.51,.42)),**fe),con(F_('camino',z=(1.0,1.1),blur=14,osc=.3),barras('La ida','La vuelta',100,83,y=.33,eti='–17 %'),fu('Fuente: Van de Ven y otros, Psychon. Bull. Rev. (2011)'))],
4:[con(F_('camino',z=(1.2,1.3),blur=14),mu('p_senala',540,1880,1300))],
5:[con(E_('carro',z=(1.0,1.2),c=((.52,.5),(.52,.42)),**co),tx('IDA: ETERNA',X,235,130,RO)),con(E_('feliz',z=(1.25,1.0),c=((.51,.4),(.51,.5)),**fe),tx('VUELTA: ¡FIUM!',X,260,120,VE))],
6:[E_('detective',z=(1.0,1.15),c=((.51,.5),(.51,.42)),**de),con(F_('camino',z=(1.0,1.4),blur=0),tx('SOSPECHOSO: YA CONOCES EL CAMINO',X,480,118,AM))],
7:[E_('detective',z=(1.6,1.75),c=((.51,.35),(.51,.34)),**de)],
8:[con(E_('detective',z=(1.8,1.8),c=((.51,.34),(.51,.34)),sac=1,**de),tx('¡NO!',X,280,300,RO))],
9:[E_('grupo',z=(1.4,1.2),c=((.4,.58),(.5,.55)),**gr),con(E_('bifurca',z=(1.0,1.2),**bf),tx('OTRA RUTA',X,280,140))],
10:[con(F_('bifurca',z=(1.4,1.6),c=((.65,.6),(.7,.6)),fx=('polvo',)),lambda fr,t,D: bici(fr,t,D,-.1,.8,.76,.3))],
11:[E_('cansado',z=(1.0,1.3),c=((.51,.5),(.51,.4)),sac=.4,**ca)],
12:[con(E_('feliz',z=(1.5,1.3),c=((.51,.32),(.51,.36)),sac=.5,**fe),tx('¡MÁS CORTA!',X,250,140,VE))],
13:[con(E_('detective',z=(1.05,1.15),**de),tx('INOCENTE',X,250,160,VE))],
14:[E_('pantalla',z=(1.0,1.15),c=((.35,.5),(.4,.45)),cab=(.29,.43,.14)),E_('pantalla',z=(1.5,1.9),c=((.62,.36),(.62,.36)),vivo=0)],
15:[con(E_('pantalla',z=(1.25,1.4),c=((.32,.45),(.32,.44)),cab=(.29,.43,.14)),tx('«SE VA A HACER LARGO»',X,290,110,CY)),E_('carro',z=(1.5,1.7),c=((.52,.36),(.52,.34)),**co)],
16:[con(F_('camino',z=(1.1,1.2),blur=14,osc=.3),barras('La ida','La vuelta',100,100,y=.33,eti='='))],
17:[con(E_('detective',z=(1.3,1.6),c=((.51,.38),(.51,.34)),sac=.7,**de),tx('¡CULPABLE!',X,240,150,RO))],
18:[con(E_('cumbre',z=(1.0,1.15),c=((.5,.5),(.5,.42)),cab=(.5,.33,.16)),tx('TU OPTIMISMO',X,280,125))],
19:[con(F_('camino',z=(1.0,1.2)),lambda fr,t,D: bici(fr,t,D,.0,.8,.68,.34),tx('«LLEGO RAPIDÍSIMO»',X,290,108,VE)),con(E_('cansado',z=(1.2,1.5),c=((.51,.42),(.51,.36)),**ca),tx('NO LLEGO',X,250,150,RO))],
20:[con(E_('carro',z=(1.2,1.3),c=((.52,.42),(.52,.4)),**co),tx('«OTRA VEZ LARGO…»',X,235,108,BL)),con(E_('feliz',z=(1.0,1.3),c=((.51,.5),(.51,.38)),**fe),tx('¡YA LLEGUÉ!',X,260,135,VE))],
21:[con(E_('bifurca',z=(1.0,1.15),**bf),tx('MISMO CAMINO',X,280,125,BL))],
22:[con(E_('cumbre',z=(1.35,1.2),c=((.5,.36),(.5,.4)),cab=(.5,.33,.16)),tx('DISTINTA EXPECTATIVA',X,270,115))],
23:[con(E_('detective',z=(1.0,1.1),**de),tx('CASO CERRADO',X,240,130)),E_('grupo',z=(1.25,1.0),c=((.5,.56),(.5,.5)),**gr)]}
if __name__=='__main__': Video(True,P,.73,92,13,.25).main()
